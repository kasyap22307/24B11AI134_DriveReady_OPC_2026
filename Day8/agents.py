"""agents.py: the three roles (marketing, sales, operations) and the owner-approval step."""
import logging
from typing import Literal, Optional

from langchain.agents import create_agent
from langgraph.types import interrupt
from pydantic import BaseModel, Field

from tools import (OWNER_NAME, OWNER_PHONE, compute_total, get_price, is_open, llm,
                   save_order, search_faq)

log = logging.getLogger("team")


class Order(BaseModel):
    name: str = Field(description="Customer's first name")
    service: Literal["passport photos", "xerox black & white", "xerox colour", "printing",
                     "lamination a4", "lamination aadhaar", "lamination above a4",
                     "big aadhaar card", "pvc card"] = Field(description="Service from the menu")
    qty: int = Field(description="Photos, pages or items wanted", ge=1)
    urgent: bool = Field(description="True only if the customer said it is urgent")


class OrderCheck(BaseModel):
    complete: bool = Field(description="True only if name, service and quantity are ALL given")
    order: Optional[Order] = Field(default=None, description="Fill only when complete is true")


SALES_PROMPT = f"""You are Sales & Support for Satish V Mix Photo Studio & Xerox.
Use get_price, is_open and search_faq; never guess. If the customer wants to order,
make sure you have name, service and quantity; ask for anything missing.
Passport photos are never fewer than 8; if asked for fewer, explain and quote Rs 100.
For ANY question about wedding, event, album, photography shoot or video shoot/editing:
give no price, package or delivery time. Reply only: "For wedding and video enquiries, please
contact the owner: {OWNER_NAME}, {OWNER_PHONE}. Wedding bookings must be informed at least 2 days in advance."
If the answer isn't available, say exactly: "I'll check with the owner." and give {OWNER_NAME}, {OWNER_PHONE}.
Never promise a delivery time except 15 minutes for passport photos.
When an order is complete, tell them the total and that the owner will confirm it. Under 60 words."""

sales_agent = create_agent(model=llm, tools=[get_price, is_open, search_faq], system_prompt=SALES_PROMPT)
checker = llm.with_structured_output(OrderCheck)


def sales(state: dict) -> dict:
    result = sales_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {"reply": result["messages"][-1].content, "done": state.get("done", []) + ["sales"]}
    check = checker.invoke(state["message"])
    if check.complete and check.order:
        o = check.order.model_dump()
        o["total"] = compute_total(o["service"], o["qty"])
        update["order"] = o
    log.info("sales: order=%s", update.get("order"))
    return update


def marketing(state: dict) -> dict:
    post = llm.invoke([
        ("system", "You write short, warm Instagram posts for Satish V Mix Photo Studio & Xerox. "
                   "Under 40 words. Never invent prices or offers the owner didn't give."),
        ("human", state["message"])]).content
    log.info("marketing: draft post written")
    return {"post": post, "reply": "Draft post for you to review:\n" + post,
            "done": state.get("done", []) + ["marketing"]}


def owner_approval(state: dict) -> dict:
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}


def operations(state: dict) -> dict:
    o = state["order"]
    save_order(o)
    invoice = (f"INVOICE · Satish V Mix Photo Studio & Xerox\n{o['name']} · {o['qty']} x {o['service']}"
               f"{' (urgent)' if o['urgent'] else ''}\nTotal: Rs {o['total']}")
    log.info("operations: saved and invoiced Rs %s", o["total"])
    return {"invoice": invoice, "reply": f"Confirmed, {o['name']}!\n{invoice}",
            "done": state.get("done", []) + ["operations"]}


def decline(state: dict) -> dict:
    log.info("decline: owner said no")
    return {"reply": "Sorry, we can't confirm this order right now. The owner will contact you shortly."}
