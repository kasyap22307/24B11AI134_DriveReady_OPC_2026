# Day 8 · An AI workforce with a supervisor: Satish V Mix Photo Studio & Xerox

AI Agents Workshop · Level 3 (Multi-agent) · Day 8: a three-role team managed by a supervisor.
One message goes all the way: **enquiry → quote → owner approval → order → invoice**.

---

## The problem (from the owner)

| The owner's problem | Group | Role that solves it |
|---|---|---|
| No time to post offers and daily updates for the shop | Bringing customers in | **Marketing** |
| The same questions again and again, all day | Talking to customers | **Sales & Support** |
| Orders get lost in chat and have to be written by hand | Talking to customers | **Sales & Support** |
| Invoices typed late at night | Recording and delivering | **Operations** |

One agent doing all of this has too many tools and clashing rules (be friendly with customers, but exact with records), and it is hard to test.

## The solution: a team and a supervisor

```
START
  |
supervisor  <-----------------------------+   "who works next?"
  |                                        |
  +-- marketing ---------------------------+
  +-- sales -------------------------------+
  +-- operations -> owner_approval (pause) |
  |                    |-- yes -> operations -> invoice -+
  |                    '-- no  -> decline ---------------+
  '-- FINISH -> END
```

- Every agent reports back to the supervisor. Agents never call each other.
- The only road to `operations` goes through `owner_approval`, so **nothing is saved or invoiced without the owner's yes**.
- The supervisor uses **code rules first** (free and certain), and asks the model only when judgement is needed:
  - order approved or declined → FINISH
  - post drafted → FINISH
  - sales has answered and there is no order → FINISH
  - otherwise the model picks marketing, sales, operations or FINISH, and gives a one-line reason
- A **recursion limit of 15** stops a runaway loop, and the customer gets a polite message.
- `team.log` records every decision and its reason.

---

## Role cards

| | Marketing | Sales & Support | Operations |
|---|---|---|---|
| **Job** | Drafts posts and offers for the owner | Answers customers; collects complete orders | Saves approved orders; writes the invoice |
| **Tools** | None (writing only) | `get_price`, `is_open`, `search_faq` | `save_order` |
| **Reads** | `message` | `message` | `order` |
| **Writes** | `post`, `reply` | `reply`, `order` | `invoice`, `reply` |
| **Needs approval?** | Yes, the owner reviews before anything is posted | Only for discounts | Yes, before saving (the owner-approval step) |
| **Never** | Invent prices or offers the owner didn't give | Promise delivery times (except 15 minutes for passport photos); quote wedding or video prices; save orders | Talk to customers about anything except the confirmation |

## The shared-state contract (`TeamState` in `team.py`)

| Key | Written by | Read by |
|---|---|---|
| `message` | the app | supervisor, sales, marketing |
| `reply` | each agent | the app (sent to the customer) |
| `order` | **sales only** | owner_approval, operations |
| `approved` | owner_approval | supervisor |
| `invoice` | **operations only** | the app |
| `post` | **marketing only** | the owner |
| `done` | each agent adds its name | supervisor |
| `next` | **supervisor only** | the routing edge |

---

## Project files

```
my-ai-workforce/
├── app.py            # runs the team; owner approval in the terminal
├── team.py           # TeamState, supervisor, the graph
├── agents.py         # marketing, sales, owner_approval, operations, decline
├── tools.py          # llm, prices, hours, studio facts (Chroma), save_order
├── requirements.txt · .env · .gitignore
├── data/             # orders.csv and chroma/ are created when you run it
├── team.log          # what every agent did (created when you run it)
└── tests/tests.csv
```
Each file imports only from the files before it: `tools` ← `agents` ← `team` ← `app`.


## Sign-off tests (do these and tick them)

| Type this | Expected | Done |
|---|---|---|
| `Do you deliver?` | Sales answers, then FINISH. No approval asked | ☐ |
| `I'm Ravi, 16 passport photos, urgent` | sales → owner approval → answer **yes** → operations → invoice (Rs 200). A row appears in `data/orders.csv` | ☐ |
| The same order, answer **no** | Decline. The file does **not** change | ☐ |
| `Owner: write a post about our passport photo service` | marketing → a draft post | ☐ |
| Open `team.log` | Every step and the supervisor's reasons are there | ☐ |


---
Built with Python, LangChain, LangGraph, Groq, ChromaDB and Pydantic.
