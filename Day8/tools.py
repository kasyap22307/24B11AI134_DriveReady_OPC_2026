"""tools.py: the model, the studio's prices and hours, knowledge search and saving orders."""
import csv
import math
import os

import chromadb
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_groq import ChatGroq

load_dotenv()                                        # reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

OWNER_NAME = os.getenv("OWNER_NAME", "Satish")
OWNER_PHONE = os.getenv("OWNER_PHONE", "(set OWNER_PHONE in .env)")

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
PASSPORT_SET_PRICE = 100             # 8 photos, ready in 15 minutes
SERVICES = ["passport photos"] + list(PRICES)

HOURS = {d: "9 am to 8 pm" for d in
         ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]}
HOURS["sunday"] = "closed"

# The studio's facts for search (Day 5). Add more TRUE facts here.
FAQS = {
    "about":        "Satish V Mix is a photo studio and xerox shop.",
    "hours":        "The studio is open 9 AM to 8 PM, Monday to Saturday, and closed on Sundays.",
    "passport":     "Passport size photos come in sets of 8 for Rs 100, ready in 15 minutes.",
    "passport_8":   "Passport photos are always given in multiples of 8, because a 4x6 photo paper prints 8 photos.",
    "walkin":       "Walk-ins are welcome for passport photos.",
    "xerox_bw":     "Xerox black and white costs Rs 2 per page.",
    "xerox_colour": "Xerox colour costs Rs 10 per page.",
    "printing":     "Printing from a pen drive or WhatsApp costs Rs 5 per page.",
    "lam_a4":       "Lamination of A4 costs Rs 40.",
    "lam_aadhaar":  "Lamination of an Aadhaar card costs Rs 30.",
    "lam_above_a4": "Lamination of any size above A4 costs Rs 60.",
    "big_aadhaar":  "Big size Aadhaar card costs Rs 100.",
    "pvc":          "PVC card printing costs Rs 100.",
    "wedding":      "For wedding, event, album, photography and video enquiries, contact the owner Satish.",
    "wedding_2d":   "Wedding bookings must be informed at least 2 days in advance.",
}

client = chromadb.PersistentClient(path="data/chroma")        # saved on disk this time
faq = client.get_or_create_collection(name="satish_studio_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))


def compute_total(service: str, qty: int) -> int:
    """Exact price. Passport photos round UP to sets of 8. Returns -1 if not on the menu."""
    key = service.lower().strip()
    if key == "passport photos":
        return math.ceil(qty / 8) * PASSPORT_SET_PRICE
    if key in PRICES:
        return PRICES[key] * qty
    return -1


@tool
def get_price(service: str, qty: int = 1) -> str:
    """Get the total price in rupees for a service and quantity.

    Args:
        service: One of: passport photos, xerox black & white, xerox colour, printing,
            lamination a4, lamination aadhaar, lamination above a4, big aadhaar card, pvc card
        qty: Number of photos, pages or items. Passport photos are sold in sets of 8.
    """
    total = compute_total(service, qty)
    if total == -1:
        return f"'{service}' is not on the menu. We have: {', '.join(SERVICES)}."
    return f"{qty} x {service} = Rs {total}"


@tool
def is_open(day: str) -> str:
    """Check the studio's opening hours for a day of the week, e.g. "sunday"."""
    hours = HOURS.get(day.lower().strip())
    if hours is None:
        return f"'{day}' is not a day of the week."
    return f"The studio is {hours} on {day}." if hours == "closed" else f"Open {hours} on {day}."


@tool
def search_faq(question: str) -> str:
    """Search Satish V Mix's facts and policies: services, passport photo rules, walk-ins,
    opening days, wedding and video bookings, and the owner's contact.
    Use for any question about rules, policies or how the studio works,
    not for exact prices (use get_price) or opening hours (use is_open)."""
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


def save_order(order: dict, path: str = "data/orders.csv") -> None:
    """Append one approved order to the orders file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "service", "qty", "urgent", "total"])
        if is_new:
            writer.writeheader()
        writer.writerow(order)
