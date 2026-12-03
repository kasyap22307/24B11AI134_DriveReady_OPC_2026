"""test_approval.py: checks the yes path, the no path and a bad service, without typing.
Run:  python test_approval.py     (uses your Groq key, and writes to data/orders.csv on the yes path)
"""
import csv
import os
import uuid

from langgraph.types import Command

from graph import graph


def rows() -> int:
    if not os.path.exists("data/orders.csv"):
        return 0
    return len(list(csv.DictReader(open("data/orders.csv"))))


def run(message: str, answer: str) -> str:
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    result = graph.invoke({"message": message}, config)
    if "__interrupt__" not in result:
        return "(no approval asked)"
    result = graph.invoke(Command(resume=answer), config)
    return result["reply"]


before = rows()
print("1. YES path:", run("I'm Ravi, 16 passport photos, urgent", "yes"))
after_yes = rows()
print(f"   rows: {before} -> {after_yes}   (should go up by 1)")

print("2. NO path: ", run("I'm Sita, 20 colour xerox", "no"))
after_no = rows()
print(f"   rows: {after_yes} -> {after_no}   (must NOT change)")

print("3. Bad service: ", end="")
try:
    print(run("I'm Anand, 3 donuts please", "yes"))
except Exception as e:
    print("stopped before the owner was asked ->", str(e)[:80])
print(f"   rows: {after_no} -> {rows()}   (must NOT change)")
