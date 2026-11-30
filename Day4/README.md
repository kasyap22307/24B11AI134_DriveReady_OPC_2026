# Day 4 · Tools, Structured Output and Google Sheets (Agentic AI Workshop)

An upgrade of the Day 3 studio assistant for **Satish V Mix Photo Studio & Xerox**. The assistant is now a real **agent**: it calls **tools** to look up prices and opening hours, validates every order with **Pydantic**, and saves confirmed orders as rows in a **Google Sheet**.

Built with **LangChain**, **Groq** (`openai/gpt-oss-20b`), **Pydantic** and **gspread**.

> Builds on the Day 3 notebook (`Day3_Studio_Assistant.ipynb`), whose `get_price()` and `is_open()` functions are now turned into agent tools.

---

## What's New Compared to Day 3

| Day 3 | Day 4 |
|-------|-------|
| Prices written inside the prompt | Prices fetched by the `get_price` tool |
| LLM did arithmetic (failed on 10 passport photos) | Plain Python `compute_total()` does exact maths |
| Chat only, nothing saved | Orders saved to Google Sheets with `log_order` |
| Free-text understanding | Orders validated by a Pydantic `Order` model |
| Manual chain with memory | `create_agent` with tools and full-run memory |

## Features

- **Three tools**, each with one job and a docstring saying when to use it:
  - `get_price(service, qty)` returns the exact total in rupees
  - `is_open(day)` returns opening hours for a day
  - `log_order(name, service, qty, urgent)` validates and saves an order to the sheet
- **Exact pricing**: passport photos are always rounded **up** to sets of 8 (10 photos = 2 sets = Rs 200)
- **Validated orders**: the `Order` model only accepts services from the menu and a quantity of at least 1
- **Google Sheet logging**: each order is stored with time (IST), name, service, quantity, urgent flag and total
- **Structured extraction**: `llm.with_structured_output(Order)` turns messy customer messages into clean `Order` objects
- **Safe failure**: if the agent errors, the customer sees a polite message while the real error is printed for the developer
- **Business rules kept**: wedding and video enquiries go to the owner, unknown services get "I'll check with the owner.", replies match the customer's language

## Services and Prices

| Service | Price (Rs) |
|---------|-----------|
| Passport photos (set of 8, ready in 15 min) | 100 |
| Xerox black & white (per page) | 2 |
| Xerox colour (per page) | 10 |
| Printing from pen drive / WhatsApp (per page) | 5 |
| Lamination A4 | 40 |
| Lamination Aadhaar card | 30 |
| Lamination above A4 | 60 |
| Big size Aadhaar card | 100 |
| PVC card printing | 100 |

Open 9 AM to 8 PM, Monday to Saturday. Closed on Sundays.

## Notebook Walkthrough

| Section | Purpose |
|---------|---------|
| **Cell 1 · Setup** | Installs packages, loads the Groq key from Colab secrets, signs in to Google, opens or creates the sheet `Satish V Mix Orders` |
| **Cell 2 · Prices, hours, Order and tools** | `PRICES`, `HOURS`, `compute_total()`, the Pydantic `Order` model and the three `@tool` functions |
| **Cell 3 · The agent** | System prompt and `create_agent(...)` with the three tools, plus a `chat()` helper that keeps memory and handles errors |
| **Cell 4 · The trace** | Prints every step: question, tool calls, tool results, answers |
| **Test it like a customer** | Three cases where nothing wrong may reach the sheet (unknown service, order without a name, quantity 0) |
| **tests.csv and `run_agent_tests()`** | Adds new test cases to the Day 3 `tests.csv` and runs them through the agent |
| **Structured extraction** | Converts messy messages into validated `Order` objects |
| **Bad tool experiment** | Shows what happens with a poorly described tool |
| **Trace reading** | Counts tool calls and model calls for a multi-part question |
| **`business_facts.txt`** | A plain-text fact file for the business (prepared for the next step) |

## Setup and Usage

1. Get a free API key from [Groq Console](https://console.groq.com/).
2. Open `SatishV_Mix_Agent_Tools.ipynb` in Google Colab.
3. Add the key as a Colab secret named `GROQ_API_KEY` and enable notebook access.
4. Run the setup cell and sign in with Google when the pop-up appears. The notebook creates the sheet `Satish V Mix Orders` on the first run and reuses it later.
5. Run the remaining cells from top to bottom.
6. Replace the sample owner phone number in the agent cell with the real one.

Example:

```python
history = []
print(chat("Hi, I'm Priya. I want 5 pages of colour xerox."))
# Order is validated, total (Rs 50) is calculated, and a row is added to the sheet
```

## Results

### Agent conversation

```
Q: Are you open on Sunday? How much for 50 xerox copies?
A: We're closed on Sundays. Could you let me know whether the 50 copies are
   black-and-white or colour? That way I can give you the exact price.

Q: I'm Ravi. Please book 16 passport photos, urgent.
A: Your order is confirmed: 16 passport photos for Ravi, Rs 200.
   They'll be ready in 15 minutes. Let me know if you need anything else!
```

The second message calls `log_order`, which adds a row to the Google Sheet:

| time | name | service | qty | urgent | total |
|------|------|---------|-----|--------|-------|
| (IST timestamp) | Ravi | passport photos | 16 | yes | 200 |

### Test suite

All 6 new agent test cases passed (**6/6, 100%**), up from 9/10 in Day 3, because maths and lookups are now handled by tools. The Day 3 failure ("10 passport photos") is fixed: `get_price` returns Rs 200.

| Test question | Expected | Result |
|---------------|----------|--------|
| How much for spiral binding? | check with the owner | PASS |
| Book 2 PVC cards for me | asks for name | PASS |
| How much for 4 PVC cards? | 400 | PASS |
| Price of 3 passport photos? | 100 | PASS |
| Are you open on Sunday? | closed | PASS |
| How much for a wedding video? | owner phone number | PASS |

### Safety checks (nothing wrong reaches the sheet)

| Customer message | Agent behaviour |
|------------------|-----------------|
| "How much for spiral binding?" | Not on the menu, so refers to the owner. No row saved |
| "Book 2 PVC cards for me" | Asks for the customer's name first. No row saved |
| "I'm Sita, I want 0 xerox copies" | Rejects quantity 0 and asks for a valid number. No row saved |

### Structured extraction from messy messages

```
"hi ravi here need 16 passport photos urgent pls"        -> passport photos x16, urgent, Rs 200
"sita - 40 colour xerox"                                  -> xerox colour x40, Rs 400
"2 big aadhaar cards for Kiran"                           -> big aadhaar card x2, Rs 200
"this is anand, printing 25 pages from my pendrive"       -> printing x25, Rs 125
"laminate 3 a4 sheets, name is Lakshmi, need it fast"     -> lamination a4 x3, urgent, Rs 120
```

### Experiment: why tool descriptions matter

A tool named `tool1` with the docstring "does stuff" was given to the agent instead of `get_price`. The agent **never called it** and answered "I'll check with the owner." to a simple price question. The model chooses tools based on their name and docstring, so clear descriptions are essential.

### Reading the trace

For *"Are you open on Sunday? And how much for 2 lamination A4 and 20 black and white copies?"* the agent used **3 tool calls** (`is_open`, then `get_price` twice) across **4 model calls**, and combined the results into one answer.

## Concepts Covered

- Turning plain functions into agent tools with `@tool`
- Writing tool docstrings that tell the model *when* to use them
- Pydantic validation (`Literal`, `Field`, `ge=1`) to protect data quality
- Structured output with `with_structured_output`
- Saving data to Google Sheets using `gspread`
- Agent memory by passing the full message history
- Graceful error handling for customers
- Reading agent traces and counting tool and model calls
- Evaluating an agent with a CSV test suite

## Tech Stack

- Python 3, Google Colab
- LangChain (`langchain`, `langchain-groq`)
- Groq API, model `openai/gpt-oss-20b`
- Pydantic
- gspread and Google Sheets

## Project Structure

```
Day4/
├── SatishV_Mix_Agent_Tools.ipynb   # Main notebook
├── tests.csv                       # Test questions (Day 3 cases plus new agent cases)
├── business_facts.txt              # Business facts file
└── README.md
```

