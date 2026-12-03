"""app.py: run it from the terminal with  python app.py"""
import uuid

from langgraph.types import Command

from graph import graph

print("Satish V Mix Photo Studio & Xerox: order desk. Type 'quit' to stop.")
while True:
    msg = input("\nCustomer (or 'quit'): ").strip()
    if msg.lower() == "quit":
        break
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}      # one thread per order
    try:
        result = graph.invoke({"message": msg}, config)              # runs until the interrupt
        if "__interrupt__" in result:
            o = result["__interrupt__"][0].value["order"]
            print(f"OWNER, approve? {o['name']} · {o['qty']} x {o['service']} · "
                  f"urgent={o['urgent']} · Rs {o['total']}")
            answer = input("yes / no: ")
            result = graph.invoke(Command(resume=answer), config)    # same config = same thread
        print("Bot:", result["reply"])
    except Exception as e:
        print("Bot: Sorry, I couldn't read that order. Please send your name, the service and the quantity.")
        print("   (error:", e, ")")
