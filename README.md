# Satish V Mix Photo Studio & Xerox: AI Assistant

An AI assistant for a photo studio and xerox shop. It answers customer questions, takes orders, and **never saves an order until the owner approves it**.

---

## The problem

Satish V Mix is a busy shop with one owner. Every day the same things happen:

| Problem | Why it hurts |
|---|---|
| Customers ask the same questions all day: prices, timings, what is available | The owner stops work to answer, and a customer waits or walks away |
| Passport photos are only given in sets of 8 (a 4x6 paper prints 8 photos) | Customers ask for 3 or 5, and the price gets confused |
| Wedding, event and video enquiries need the owner's own quote | A wrong price or promise given by someone else damages the booking |
| Orders are taken by message and written by hand | Names, services or quantities get missed or written wrongly |
| Unhappy customers need a personal reply | A careless answer makes it worse |
| Questions come outside opening hours (9 AM to 8 PM, closed Sundays) | Nobody answers, and the customer goes elsewhere |

A plain chatbot is not enough. It might invent a price, promise a delivery time, or save a wrong order. The shop needs an assistant that is helpful **and** stays inside the owner's rules.

---

## The solution

The assistant is a **workflow of small agents**. Each message is first sorted, then sent to the one part of the system that should handle it.

```
customer message
      |
   classify  ->  order | question | wedding | complaint | other
      |
      +-- question --> FAQ agent: prices, hours and facts -> answer
      +-- wedding ---> fixed reply: owner's contact + 2-day booking rule
      +-- complaint -> fixed reply: owner's contact
      +-- other -----> fixed greeting
      +-- order -----> Sales: checked draft order with the total
                          |
                          v
                     Owner approval (the workflow pauses)
                          |-- yes -> Operations: save the order, confirm to the customer
                          '-- no  -> polite decline
```

### What each part solves

| Part | Problem it solves | How |
|---|---|---|
| **Router (classify)** | One bot trying to do everything makes mistakes | Sorts each message into five types, so each gets the right handling |
| **FAQ agent** | Repeated questions take the owner's time | Looks up exact prices (`get_price`), opening hours (`is_open`) and studio facts (`search_studio_info`) instead of guessing |
| **Price function** | Wrong totals | Passport photos always round up to sets of 8 (3 photos = Rs 100, 10 photos = Rs 200); other totals are calculated exactly, not by the model |
| **Knowledge search (RAG)** | The bot inventing policies | Answers only from `business_facts.txt`; if the answer is not there it says "I'll check with the owner." |
| **Memory** | Customers having to repeat themselves | Remembers each customer's conversation (one thread per customer) |
| **Wedding and video path** | Wrong quotes from a bot | No price, package or delivery time is ever given. The customer gets the owner's contact and the 2-day booking rule |
| **Complaint path** | Careless replies to unhappy customers | A polite fixed reply that sends the customer to the owner |
| **Sales (checked order)** | Missing or wrong details | Every order is checked: name, a service from the real menu, quantity of at least 1. Anything else is stopped and the customer is asked for details |
| **Owner approval** | Orders saved without the owner knowing | The workflow pauses and shows the owner the order. Only a **yes** saves it |
| **Operations** | Orders written by hand | Saves each approved order (time, name, service, quantity, urgent, total) to `data/orders.csv` |

### Why a workflow and not one big agent

Some rules must **never** be skipped, such as sending wedding enquiries to the owner and asking approval before saving. A model can ignore an instruction in a prompt, but it cannot follow a path that does not exist. So the rules are built into the workflow, and the agents work inside it.

---

## Example conversations

| Customer says | Assistant does |
|---|---|
| "Are you open on Sunday?" | Says the studio is closed on Sundays |
| "How much for 50 black and white copies?" | Rs 100 |
| "Can I get 3 passport photos?" | Explains sets of 8 and quotes Rs 100 |
| "Can I just walk in for passport photos?" | Yes, walk-ins are welcome (found in the studio facts) |
| "How much for a wedding photo shoot?" | No price; gives the owner's contact and the 2-day rule |
| "Do you do spiral binding?" | "I'll check with the owner." (not in the facts, so it does not invent) |
| "I'm Ravi, 16 passport photos, urgent" | Shows the owner the order (Rs 200); after **yes**, saves it and confirms |
| "3 donuts please" | Stopped before the owner is asked; lists the real services |

---

## Project files

| File | Purpose |
|---|---|
| `app.py` | Run the assistant in the terminal. You act as the owner who approves orders |
| `graph.py` | The workflow: router, FAQ agent, order approval |
| `tools.py` | Model, prices, tools, knowledge search, saving orders |
| `business_facts.txt` | The studio's facts the assistant searches. Add true facts here |
| `tests/tests.csv` | Test questions with the word each answer must include |
| `test_flow.py` | Runs the tests and checks the yes, no and bad-order paths |
| `data/orders.csv` | Approved orders (created when the first order is approved) |
| `.env` | Secret keys (never uploaded to GitHub) |

---

## Setup

```
python -m venv .venv
.venv\Scripts\activate            # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # Windows   (Mac/Linux: cp .env.example .env)
```

Open `.env` and fill in:
```
GROQ_API_KEY=your_groq_key
OWNER_NAME=Satish
OWNER_PHONE=the_real_owner_phone
```

## Run

```
python app.py          # chat with the assistant
python test_flow.py    # automatic tests
```

In `app.py`, type `/graph` to print the workflow diagram (paste it into https://mermaid.live), and `quit` to stop.

---

## Current limits and next steps

| Limit today | Planned fix |
|---|---|
| Orders are saved to a CSV file on the computer | Save to Google Sheets |
| Memory is lost when the program stops | Use a database for memory |
| The owner approves in the terminal | Send approval requests to the owner's phone (Telegram buttons) |
| Customers use the terminal | Connect a Telegram bot so customers can chat on their phones |
| The router can misread an unusual message | Keep adding test messages and improving the intent descriptions |

---

## Built with

Python, LangChain, LangGraph (workflow, memory and owner approval), Groq (language model), ChromaDB (knowledge search), Pydantic (order checking).
