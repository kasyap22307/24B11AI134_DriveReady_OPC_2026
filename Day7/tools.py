"""tools.py: the model, the studio's prices and saving approved orders."""
import csv
import math
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()                                   # reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

# service -> price in rupees (per page / per item). Edit prices here.
PRICES = {
    "xerox black & white": 2,        # per page
    "xerox colour": 10,              # per page
    "printing": 5,                   # per page, from pen drive / WhatsApp
    "lamination a4": 40,
    "lamination aadhaar": 30,
    "lamination above a4": 60,
    "big aadhaar card": 100,
    "pvc card": 100,
}
PASSPORT_SET_PRICE = 100                # 8 photos, ready in 15 minutes


def compute_total(service: str, qty: int) -> int:
    """Exact price. Passport photos round UP to sets of 8. Returns -1 if not on the menu."""
    key = service.lower().strip()
    if key == "passport photos":
        return math.ceil(qty / 8) * PASSPORT_SET_PRICE
    if key in PRICES:
        return PRICES[key] * qty
    return -1


FIELDS = ["time", "name", "service", "qty", "urgent", "total"]


def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Append one APPROVED order to the orders file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    is_new = not os.path.exists(path)
    row = {"time": datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d %b %Y %H:%M"), **order}
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(row)
