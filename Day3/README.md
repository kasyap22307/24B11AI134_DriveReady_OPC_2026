# Day 3 · Studio Assistant (Agentic AI Workshop)

A customer-support chatbot for **Satish V Mix Photo Studio & Xerox**, built with **LangChain** and **Groq** (`openai/gpt-oss-20b`). The assistant answers customer questions about prices, timings and services, remembers the conversation, follows strict business rules, and is checked with an automated test suite. The notebook ends with a first look at the same assistant as an **agent** and two helper functions that will become tools.

> Part of the Agentic AI Workshop series. See the Day 1 and Day 2 folders in this repository for the earlier tasks.

---

## What the Assistant Does

- Answers questions about **prices** (xerox, printing, lamination, passport photos, PVC cards, big Aadhaar cards)
- Shares **opening hours** (9 AM to 8 PM, Monday to Saturday, closed on Sundays)
- **Remembers** the customer's name and earlier messages during a chat
- Replies in the **customer's language** (for example, a Telugu question gets a Telugu reply)
- Keeps answers **short and friendly** (under 40 words)
- Redirects **wedding, event and video enquiries** to the owner without quoting any price
- Says *"I'll check with the owner."* for anything not in its facts, instead of guessing

## Business Rules Built into the Prompt

| Rule | Behaviour |
|------|-----------|
| Facts only | Never invents prices, names or phone numbers |
| Passport photos | Always in multiples of 8 (one 4x6 sheet prints 8 photos), Rs 100 per set, ready in 15 minutes |
| Wedding / event / video | No price, package or delivery time. Redirects to the owner and mentions bookings need 2 days' notice |
| Unknown services | Replies "I'll check with the owner." and gives the owner's contact |
| Delivery promises | Only the 15 minutes for passport photos |

## Price Menu

| Service | Price (Rs) |
|---------|-----------|
| Passport photos (set of 8) | 100 |
| Xerox black & white (per page) | 2 |
| Xerox colour (per page) | 10 |
| Printing from pen drive / WhatsApp (per page) | 5 |
| Lamination A4 | 40 |
| Lamination Aadhaar card | 30 |
| Lamination above A4 size | 60 |
| Big size Aadhaar card | 100 |
| PVC card printing | 100 |

## Notebook Walkthrough

| Cell | Purpose |
|------|---------|
| **1. Setup** | Installs `langchain` and `langchain-groq`, loads the Groq API key from Colab secrets, creates the LLM |
| **2. Business details and menu** | Studio name, owner details and the price menu as a Python dictionary |
| **3. The assistant** | System prompt (role, facts, rules, format), `ChatPromptTemplate` with `MessagesPlaceholder` for memory, and the chain `prompt \| llm \| StrOutputParser()` |
| **4. Tests** | A `tests.csv` with 10 real customer questions and a keyword each answer must include, plus a `run_tests()` function that prints PASS/FAIL and the pass rate |
| **5. Agent sneak peek** | Rebuilds the assistant with `create_agent` (no tools yet) |
| **Test it like a customer** | Live questions: colour xerox, engagement shoot, 16 passport photos, posters |
| **Temperature experiment** | Re-runs the test suite at temperature 1.0 to compare with 0.3 |
| **Tool functions** | `get_price()` and `is_open()`, plain Python functions that give exact answers and are ready to be used as agent tools |

## Tech Stack

- Python 3, Google Colab
- [LangChain](https://python.langchain.com/) (`langchain`, `langchain-core`)
- [langchain-groq](https://python.langchain.com/docs/integrations/chat/groq/) with the Groq API
- Model: `openai/gpt-oss-20b`

## Setup and Usage

1. Get a free API key from [Groq Console](https://console.groq.com/).
2. Open `Day3_Studio_Assistant.ipynb` in Google Colab.
3. Add the key as a Colab secret named `GROQ_API_KEY` (key icon in the left sidebar) and enable notebook access.
4. Run the cells from top to bottom.

To ask the assistant something yourself:

```python
history.clear()
print(ask("Hi, I'm Ravi. Do you do lamination?"))
print(ask("What's my name?"))
```

## Results

### Sample conversation

```
Q: How much for 20 colour xerox copies?
A: 20 colour xerox copies cost Rs 200 (Rs 10 per page).

Q: Can you shoot my sister's engagement?
A: For wedding and video enquiries, please contact the owner: Satish, 9876543210.
   Wedding bookings must be informed at least 2 days in advance.

Q: I want 16 passport photos
A: 16 passport photos will be Rs 200 (Rs 100 per set of 8). They're ready in 15 minutes.

Q: Do you print posters?
A: I'll check with the owner. Satish, 9876543210.
```

### Test suite

| Run | Pass rate |
|-----|-----------|
| v1 prompt, temperature 0.3 | 9/10 (90%) |
| Temperature 1.0, run 1 | 9/10 (90%) |
| Temperature 1.0, run 2 | 9/10 (90%) |

### Key finding

The one consistently failing test is **"How much for 10 passport photos?"** (expected answer: Rs 200). The model correctly explains that photos come in sets of 8 but does not reliably do the rounding-up arithmetic (10 photos needs 2 sets, so Rs 200). Changing the temperature does not fix it, which shows that **LLMs are unreliable at calculations**.

This is why the notebook ends with `get_price()` and `is_open()`. These plain Python functions give exact answers:

```python
get_price("xerox", 50)             # 100
get_price("passport photos", 10)   # 200  (rounded up to 2 sets of 8)
is_open("Sunday", 11)              # False
is_open("Monday", 10)              # True
```

## Concepts Covered

- Prompt engineering with a structured system prompt (Role, Facts, Rules, Format)
- Conversation memory using `MessagesPlaceholder`
- LangChain chains with the `|` pipe operator
- Writing and running an evaluation suite for an LLM app
- Effect of temperature on output consistency
- Why deterministic code (tools) is needed for maths and exact lookups
- Introduction to agents with `create_agent`

## Next Steps

- Attach `get_price` and `is_open` to the agent as tools so the agent calls them instead of calculating itself
- Re-run the test suite to confirm the passport-photo calculation now passes
- Add more test cases (mixed orders, bill totals, Telugu questions)

## Project Structure

```
Day3/
├── Day3_Studio_Assistant.ipynb   # Main notebook
├── tests.csv                     # Test questions (created by the notebook)
└── README.md
```

## Note

Never commit your real API key. The notebook reads it from Colab secrets, so the key is not stored in the code. The owner name and phone number in the notebook are sample details.
