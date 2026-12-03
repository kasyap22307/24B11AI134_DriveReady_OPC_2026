# Day 7 · Owner approval for Satish V Mix Photo Studio & Xerox

AI Agents Workshop · Level 3 (Multi-agent) · Day 7: VS Code, hand-offs and owner approval

An order desk where an AI prepares the order and **the owner decides**. Nothing is saved or confirmed until the owner says yes.

---

## The problem

When a customer sends an order by message, three things can go wrong:

| Problem | Why it hurts |
|---|---|
| The order is saved straight away | The owner never saw it. A wrong total, a wrong service or a job the shop can't do ends up on the list |
| Details are wrong or missing | A service the shop doesn't offer, or a quantity of 0, gets through |
| One agent does everything (chat, prices, saving) | The rules clash: be friendly with customers, but be strict with records. A bug in one part breaks another |

## The solution

Split the work into two roles, pass a **checked order** between them, and put the owner in the middle.

```
START
  |
sales            Sales & Support: reads the message, makes a CHECKED draft order with the total
  |
owner_approval   the graph PAUSES here and shows the owner the order  (interrupt)
  |
  +-- yes --> operations   Operations: saves the order to data/orders.csv, confirms to the customer
  '-- no  --> decline      polite reply, nothing saved
  |
END
```

The rule "no save without the owner's yes" is built into the **shape of the graph**: the only road to `operations` goes through `owner_approval`. A model can ignore a prompt rule, but it cannot take an edge that doesn't exist.

---

## The two roles

| Role | One-sentence job |
|---|---|
| **Sales & Support** | Talks to the customer and turns the message into a checked draft order (name, service, quantity, urgent, total) |
| **Operations** | Saves an approved order and confirms it to the customer |
| **Owner (Satish)** | Sits between them and approves or declines every order |

## The hand-off: the `Order` model

Sales and Operations never talk to each other. Sales writes the `order` key into the shared state, and Operations reads it. The order is checked with Pydantic before it crosses over:

| Field | Rule |
|---|---|
| `name` | Customer's first name |
| `service` | Only a service on the menu: passport photos, xerox black & white, xerox colour, printing, lamination a4, lamination aadhaar, lamination above a4, big aadhaar card, pvc card |
| `qty` | A whole number of at least 1 |
| `urgent` | True only if the customer said it is urgent |
| `total` | Added by the code (not the model). Passport photos round up to sets of 8: 3 photos = Rs 100, 16 photos = Rs 200 |

A bad order (for example "3 donuts") fails this check and is stopped **before the owner is even asked**.

---

## Project files

| File | Purpose |
|---|---|
| `tools.py` | The model, the studio's prices, `compute_total()` and `save_order()` |
| `graph.py` | The state, the `Order` model, the four nodes and the approval step |
| `app.py` | Run it from the terminal. You act as the owner |
| `test_approval.py` | Automatic check of the yes path, the no path and a bad service |
| `tests/tests.csv` | Test questions from Day 3 |
| `data/orders.csv` | Approved orders (created when the first order is approved) |
| `requirements.txt` | The libraries the project needs |
| `.env` | Your secret key (never uploaded to GitHub) |
| `.gitignore` | Keeps `.env`, `.venv/` and other private files out of Git |

---

## Setup (once)

```
python -m venv .venv
.venv\Scripts\activate            # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # Windows   (Mac/Linux: cp .env.example .env)
```

Open `.env` and replace the placeholder with your real key:
```
GROQ_API_KEY=your_groq_key
```
`.env` must sit in the main project folder, next to `app.py`. When the virtual environment is on, the terminal line starts with `(.venv)`.

## Run

```
python app.py
```

Test it like the owner:

| Type this | Expected result |
|---|---|
| `I'm Ravi, 16 passport photos, urgent` | The owner is asked: Ravi · 16 x passport photos · urgent=True · Rs 200. Answer **yes**: confirmed, and a row appears in `data/orders.csv` |
| `I'm Sita, 20 colour xerox` | Answer **no**: polite decline, and `data/orders.csv` does **not** change |
| `3 donuts please` | Stopped by the Pydantic check before the owner is asked |

Or run all three automatically:
```
python test_approval.py
```

---

## Concepts used today

| Idea | In this project |
|---|---|
| Colab to VS Code | A real folder with `.venv`, `.env` and `.gitignore` instead of one notebook |
| When to split an agent | A human must check between talking to the customer and saving |
| Hand-off through the state | Sales writes `order`; Operations reads it |
| Checkpoints | `InMemorySaver` saves the state after every step, under a `thread_id` |
| Human in the loop | The owner approves anything that is saved or confirmed |
| `interrupt()` and resume | `owner_approval` pauses; `Command(resume="yes")` with the same `thread_id` continues |

---

## Limits today and what comes next

| Limit today | Next step |
|---|---|
| Sales is a simple extraction step: a message with a missing name or quantity gets an error reply | Day 8: Sales becomes a full agent that asks for missing details |
| Orders are saved to a CSV file | Day 9: Google Sheets |
| The owner approves in the terminal | Day 9: Telegram buttons |
| Pending approvals are lost if the program stops | A saver that uses a database |

### Before Day 8: one line for each of three roles

| Role | Draft one-line job (edit with the owner) |
|---|---|
| Marketing (brings customers in) | Drafts offer posts for the studio's services for the owner to approve |
| Sales & Support (talks to customers) | Answers questions and prepares checked orders |
| Operations (records and delivers) | Saves approved orders and confirms them to the customer |

---

Built with Python, LangChain, LangGraph, Groq and Pydantic.
