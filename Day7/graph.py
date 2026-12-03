"""graph.py: state, nodes and the owner-approval step.

Sales (draft the order) -> owner_approval (interrupt) -> operations (save) or decline.
"""
from typing import Literal

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from tools import compute_total, llm, save_order


class Order(BaseModel):
    """An order taken from a customer's message at Satish V Mix Photo Studio & Xerox."""
    name: str = Field(description="Customer's first name")
    service: Literal["passport photos", "xerox black & white", "xerox colour", "printing",
                     "lamination a4", "lamination aadhaar", "lamination above a4",
                     "big aadhaar card", "pvc card"] = Field(description="Service from the menu")
    qty: int = Field(description="Photos, pages or items wanted", ge=1)
    urgent: bool = Field(description="True only if the customer said it is urgent")


class StudioState(TypedDict, total=False):     # total=False: keys are filled in later
    message: str      # from the customer
    order: dict       # written by Sales: name, service, qty, urgent, total  (the hand-off)
    approved: bool    # written by the owner-approval step
    reply: str        # written by Operations (or the decline step)


extractor = llm.with_structured_output(Order)


def sales(state: StudioState) -> dict:
    """Sales & Support: turn the message into a CHECKED draft order with the total."""
    order = extractor.invoke(state["message"])          # Pydantic rejects a bad service or qty < 1
    data = order.model_dump()
    data["total"] = compute_total(order.service, order.qty)
    return {"order": data}


def owner_approval(state: StudioState) -> dict:
    """Pause and ask the owner. Nothing is saved or sent in this node (it re-runs on resume)."""
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y")}


def operations(state: StudioState) -> dict:
    """Operations: save ONLY after a yes."""
    o = state["order"]
    save_order(o)
    return {"reply": f"Confirmed, {o['name']}! {o['qty']} x {o['service']}, Rs {o['total']}."}


def decline(state: StudioState) -> dict:
    return {"reply": "Sorry, we can't confirm this order right now. The owner will contact you shortly."}


def after_approval(state: StudioState) -> str:
    return "operations" if state["approved"] else "decline"


builder = StateGraph(StudioState)
builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)
builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")
builder.add_conditional_edges("owner_approval", after_approval,
                              {"operations": "operations", "decline": "decline"})
builder.add_edge("operations", END)
builder.add_edge("decline", END)
graph = builder.compile(checkpointer=InMemorySaver())
