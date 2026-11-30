# Day 5 · Memory and RAG: An Agent That Remembers and Looks Things Up (Agentic AI Workshop)

The final upgrade of the single agent for **Satish V Mix Photo Studio & Xerox**. The agent now:

- **Remembers** each customer's conversation, with one separate thread per customer
- **Searches** the studio's facts using **RAG** (Retrieval-Augmented Generation) with **ChromaDB**, instead of carrying every fact in the prompt

Built with **LangChain**, **LangGraph**, **Groq** (`openai/gpt-oss-20b`), **ChromaDB**, **Pydantic** and **gspread**.

> Builds on Day 3 (prompt and tests) and Day 4 (tools, Pydantic validation, Google Sheets logging). The Day 4 tools are reused here unchanged.

---

## What's New Compared to Day 4

| Day 4 | Day 5 |
|-------|-------|
| Full message history passed manually on every call | `InMemorySaver` checkpointer stores history per `thread_id` |
| One shared conversation | One thread per customer, with no mixing of customers |
| Facts written inside the prompt | Facts stored in ChromaDB and fetched by the `search_studio_info` tool |
| 3 tools | 4 tools: `get_price`, `is_open`, `log_order`, `search_studio_info` |

## The Three Kinds of Memory

| Kind | What it holds | Studio example | Built today? |
|------|---------------|----------------|--------------|
| **Conversation** (short-term) | Messages in this chat | "Ravi asked for 16 passport photos a minute ago" | Yes, using threads |
| **Customer** (long-term) | Facts saved across chats | "Ravi always wants urgent copies" | Idea only (could live in the sheet later) |
| **Knowledge** | The business's documents | "Passport photos come in sets of 8" | Yes, using RAG |

## Which Part Handles Which Message?

| Customer message | Handled by |
|------------------|------------|
| "How much for 30 colour copies?" | Tool: `get_price` |
| "Are you open on Sunday?" | Tool: `is_open` |
| "Can I walk in for passport photos?" | Knowledge: `search_studio_info` (RAG) |
| "I'm Ravi, 16 passport photos, urgent" | Tool: `log_order` (after asking for anything missing) |
| "What did I just order?" | Thread memory |

## Features

- **Thread-based memory**: `chat(thread_id, text)` sends only the new message, and the checkpointer restores the earlier ones
- **Customer isolation**: Ravi's thread knows his name; Sravani's thread does not
- **RAG as a tool**: the agent decides when a question is about a policy or fact, retrieves the 3 closest facts, and answers only from them
- **Semantic search**: finds the right fact even when the question shares almost no words with it
- **Safe fallback**: anything not in the facts gets *"I'll check with the owner."* plus the owner's contact
- **Business rules kept**: passport photos in sets of 8, wedding and video enquiries redirected to the owner, replies in the customer's language, orders validated before saving

## Notebook Walkthrough

| Section | Purpose |
|---------|---------|
| **Part 1 · Three kinds of memory** | The idea: conversation, customer and knowledge memory |
| **Cell 1 · Setup** | Installs packages, loads the Groq key from Colab secrets, signs in to Google, opens or creates the Orders sheet |
| **Cell 2 · Day 4 tools** | `PRICES`, `HOURS`, `compute_total()`, the `Order` model, `get_price`, `is_open`, `log_order` |
| **Part 2 · Knowledge file** | Loads `business_facts.txt` (one fact per line) or creates a 15-fact starter file |
| **Part 3 · Why not put everything in the prompt?** | Token comparison: all facts in every call vs only the relevant ones |
| **Part 4 · Embeddings and ChromaDB** | Stores each fact as a chunk and runs semantic search |
| **Part 5 · Chunking** | A `chunk()` function with size and overlap, and how chunk size changes the number of pieces |
| **Part 6 · RAG as a tool** | `search_studio_info`: retrieve, augment, generate |
| **Part 7 · Agent with memory** | `create_agent` with `InMemorySaver` and a `chat(thread_id, text)` helper |
| **Test it like a customer** | Policy questions in different words, unknown topics, follow-ups, thread switching |
| **Part 8 · Tests** | Adds Day 5 questions to `tests.csv` and runs each in a fresh thread |
| **Part 9 · Sign-off** | Summary table, a "break it" test with uncovered topics, and the final pass rate |

## Setup and Usage

1. Get a free API key from [Groq Console](https://console.groq.com/).
2. Open `Day5_SatishVMix_Memory_RAG.ipynb` in Google Colab.
3. Add the key as a Colab secret named `GROQ_API_KEY` and enable notebook access.
4. Run the setup cell and sign in with Google when asked.
5. Optional: upload your own `business_facts.txt` (one true fact per line) before running Part 2. Otherwise the starter file is created.
6. Run the remaining cells from top to bottom.
7. Replace the sample owner phone number in the agent cell with the real one.

Example:

```python
print(chat("ravi", "Hi, I'm Ravi. Can I walk in for passport photos?"))
print(chat("ravi", "OK. I need 16 of them, urgent. How much will that be?"))   # remembers: passport photos
print(chat("sravani", "What's my name?"))                                       # does NOT know Ravi
```

## Results

### Semantic search (ChromaDB)

Smaller distance means closer meaning.

| Question | Best match | Distance |
|----------|------------|----------|
| Can I come without an appointment for photos? | Walk-ins are welcome for passport photos. | 1.14 |
| How long do I wait for passport pictures? | Passport photos come in sets of 8 for Rs 100, ready in 15 minutes. | 0.67 |
| I want to book a wedding shoot | Wedding, event, album, photography and video enquiries: contact the owner Satish. | 0.88 |

### Why RAG? Token cost

| Approach | Tokens per call |
|----------|-----------------|
| All 15 facts in every prompt | about 197 |
| Only 3 relevant facts | about 48 |
| 300 facts in every prompt (projected) | about 3,940 vs about 48 with RAG |

### Two customers at the same time

```
Ravi:    Hi Ravi! Yes, walk-ins are welcome for passport photos. We give them in sets of 8 for Rs 100, ready in 15 minutes.
Sravani: Color xerox is Rs 10 per page.
Ravi:    Your order: 16 passport photos (urgent) - Rs 200. We'll have them ready in 15 minutes.
Ravi:    You're Ravi!
Sravani: I don't have that info. Could you let me know your name?
```

Ravi's follow-up ("16 of them") worked because the thread remembered passport photos. Sravani's thread knew nothing about Ravi.

### Test suite

| Test question | Expected | Result |
|---------------|----------|--------|
| Can I just walk in for passport photos? | walk | PASS |
| Why do passport photos come in 8? | 8 | PASS |
| How early must I inform you about a wedding booking? | 2 days | PASS |
| Do you sell mobile covers? | check with the owner | PASS |
| Who should I contact about a video shoot? | Satish | PASS |

**5/5 passed (100%)** in both runs, against the workshop target of at least 80%.

### Break-it test: topics not in the facts

| Question | Agent reply |
|----------|-------------|
| Do you give a student discount? | I'll check with the owner. Satish, 9876543210. |
| Can you scan documents and email them to me? | I'll check with the owner. Satish, 9876543210 |
| Do you sell stationery? | I'll check with the owner. Satish, 9876543210 |

The agent did not invent answers for services outside its knowledge.

## Known Limitation

When asked *"Does a PVC card print take long?"*, the agent added "it's usually quick" even though the facts file has no delivery time for PVC cards. The system prompt forbids promising delivery times, so this is a soft slip. Possible fixes:

- Add a real PVC turnaround fact to `business_facts.txt`
- Add a stricter rule to the prompt, such as "Never describe how long anything takes unless a fact states it"
- Add this question to `tests.csv` with a `must_include` of `check with the owner`

Also, memory uses `InMemorySaver`, so all threads are lost when the Colab runtime restarts. A persistent checkpointer (for example SQLite or Postgres) would be the next step for a real deployment.

## Concepts Covered

- Conversation, customer and knowledge memory
- Checkpointers and `thread_id` for per-customer memory
- Embeddings and semantic search with ChromaDB
- Chunking (size and overlap)
- RAG as an agent tool: retrieve, augment, generate
- Token cost reasoning: why not put everything in the prompt
- Writing tool docstrings that route questions to the right tool
- Testing a complete agent with a CSV test suite

## Final Single-Agent Architecture

| Part | What was built | Day |
|------|----------------|-----|
| Brain | `ChatGroq`, low temperature | 3 |
| Instructions | System prompt: Role, Facts, Rules, Format | 2 to 3 |
| Tools | `get_price`, `is_open`, `log_order`, `search_studio_info` | 4 to 5 |
| Memory | Checkpointer with `thread_id` per customer | 5 |
| Knowledge | ChromaDB of the studio's facts (RAG) | 5 |
| Checks | Pydantic inside `log_order`; `tests.csv` with a pass rate | 3 to 4 |

## Tech Stack

- Python 3, Google Colab
- LangChain and LangGraph (`create_agent`, `InMemorySaver`)
- Groq API, model `openai/gpt-oss-20b`
- ChromaDB (in-memory, default embedding model `all-MiniLM-L6-v2`)
- Pydantic
- gspread and Google Sheets

## Project Structure

```
Day5/
├── Day5_SatishVMix_Memory_RAG.ipynb   # Main notebook
├── business_facts.txt                 # Knowledge file used for RAG (one fact per line)
├── tests.csv                          # Test questions with expected keywords
└── README.md
```