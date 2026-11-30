# Day 6 · Workflows, Planning and LangGraph (Agentic AI Workshop)

Level 3 of the **Satish V Mix Photo Studio & Xerox** assistant. Instead of one agent doing everything, a **workflow** first sorts every customer message into one of five intents (order, FAQ, wedding enquiry, complaint, other) and sends it down the right path. The whole path can be drawn as a graph.

Built with **LangChain**, **LangGraph**, **Groq** (`openai/gpt-oss-20b`), **ChromaDB**, **Pydantic** and **gspread**.

> Builds on Day 4 (tools, Pydantic, Google Sheets) and Day 5 (memory and RAG). The tools and the knowledge base are reused. The notebook is self-contained, so it repeats the earlier setup.

---

## The Idea: Workflow Outside, Agents Inside

| | Workflow | Agent |
|---|---|---|
| Who decides the path? | You, in code | The model, at run time |
| Predictable? | Yes: same input, same steps | Less so |
| Good for | Known processes | Open questions |
| **At the studio** | Every message is sorted first | Inside a path, the agent picks its tools |

**Rule of thumb:** a step that must never be skipped (like sending wedding enquiries to the owner) belongs in the fixed path, not in the model's choices.

| Studio task | Workflow, agent or both? |
|---|---|
| Wedding enquiry: always give the owner's contact, never a price | **Workflow** (fixed reply) |
| "Total for 40 colour xerox, 2 laminations and 16 passport photos?" | **Agent** (several tools, order depends on results) |
| Message arrives, sort it, handle it, reply | **Both** |

## Workflow Graph

```mermaid
graph TD
    START([Customer message]) --> classify[classify]
    classify -->|order| order[order agent]
    classify -->|faq| faq[faq agent]
    classify -->|wedding| wedding[fixed wedding reply]
    classify -->|complaint| complaint[fixed complaint reply]
    classify -->|other| other[fixed greeting reply]
    order --> END([Reply])
    faq --> END
    wedding --> END
    complaint --> END
    other --> END
```

- **6 nodes** and **1 conditional edge** that splits five ways
- `wedding`, `complaint` and `other` are plain nodes with fixed replies, so **not every path needs an agent**

## Two Focused Agents

Each agent gets only the tools its job needs and a short prompt. Fewer choices means fewer mistakes.

| Agent | Tools | Job |
|-------|-------|-----|
| **FAQ agent** | `search_studio_info`, `get_price`, `is_open` | Answers questions about prices, timings and policies. It cannot save orders |
| **Order agent** | `get_price`, `log_order` | Collects name, service and quantity, then saves the order. It cannot search policies |

## Intents

| Intent | Meaning | Handled by |
|--------|---------|------------|
| `order` | Wants to buy or book a service now | Order agent |
| `faq` | Asks about prices, timings, services or rules | FAQ agent |
| `wedding` | Wedding, event, album, photography or video enquiry | Fixed reply with the owner's contact and the 2-day booking rule |
| `complaint` | Unhappy about quality, a charge or service | Fixed reply asking the customer to contact the owner |
| `other` | Greetings or anything unrelated | Fixed friendly greeting |

The classifier is one small LLM call using structured output (a Pydantic `Intent` model with a `Literal` of the five values). The model makes one small decision, and the code controls the path.

## Notebook Walkthrough

| Section | Purpose |
|---------|---------|
| **Cell 1 · Setup** | Installs packages, loads the Groq key from Colab secrets, signs in to Google, opens or creates the Orders sheet |
| **Cell 2 · Tools** | `get_price`, `is_open`, `log_order`, `search_studio_info` and the ChromaDB knowledge base from `business_facts.txt` |
| **Cell 3 · Two focused agents** | `faq_agent` and `order_agent` with separate prompts and tool sets |
| **Part 1 · Workflows vs agents** | When to use a fixed workflow and when to use an agent |
| **Part 2 · Planning techniques** | Chain-of-Thought vs Plan-and-Execute on the same multi-part request |
| **Part 3 · Router in plain Python** | `Intent` classifier plus `if/elif/else` routing |
| **Part 4 · LangGraph state** | `StudioState` with `message`, `intent` and `reply` keys |
| **Part 5 · Nodes and edges** | A tiny two-step graph (classify, then answer) |
| **Part 6 · Conditional edges** | The full five-way studio router |
| **Part 7 · See the graph** | Draws the graph and streams which node ran at each step |
| **Part 8 · Test the router** | 12 routing tests plus 2 hard cases |
| **Part 9 · Your workflow** | Own messages for every branch |
| **Before Day 7** | Table of steps where the owner must approve |

## Planning Techniques Compared

| Technique | How it works | Notes |
|-----------|--------------|-------|
| **Chain-of-Thought** | "Think step by step" in one reply | No tools, so it may guess prices |
| **ReAct** | Think, use a tool, observe, repeat | This is what `create_agent` does inside |
| **Plan-and-Execute** | Write a numbered plan first, carry it out, then check | Good for multi-part requests |

Test request used for the comparison:

> "I need 40 colour xerox pages, 2 A4 laminations and 16 passport photos. What is the total, and are you open on Saturday?"

Correct total: 40 x Rs 10 = 400, 2 x Rs 40 = 80, 16 photos = 2 sets x Rs 100 = 200, so **Rs 680**.

## Routing Tests

| Message | Expected intent |
|---------|-----------------|
| Are you open on Sunday? | faq |
| How much for colour xerox? | faq |
| Do you make PVC cards? | faq |
| I'm Ravi, 16 passport photos please | order |
| need 20 colour xerox copies | order |
| naaku 16 passport photos kavali (Telugu-English mix) | order |
| How much for a wedding photo shoot? | wedding |
| Can you shoot my sister's engagement? | wedding |
| my passport photos came out blurry | complaint |
| you charged me Rs 10 for black and white | complaint |
| Good morning! | other |
| hi | other |

Hard cases (no single right answer, just read the intent):

- "I want to know if you can do 2 laminations by evening"
- "can I get my photo done for a visa and also a wedding album quote?"

If a message is routed wrongly, improve the `Field(description=...)` of the `Intent` model or add a few-shot example, then re-run and test again.

> **Add your results here:** after running the notebook, paste your routing accuracy (for example `12/12 (100%)`) and the streamed output for each branch.

## Setup and Usage

1. Get a free API key from [Groq Console](https://console.groq.com/).
2. Open `Day6_SatishVMix_LangGraph_Workflow.ipynb` in Google Colab.
3. Add the key as a Colab secret named `GROQ_API_KEY` and enable notebook access.
4. Run the setup cell and sign in with Google when asked.
5. Optional: upload your own `business_facts.txt` before running Cell 2. Otherwise a 15-fact starter file is created.
6. Run the cells from top to bottom.
7. Replace the sample owner phone number in Cell 3 with the real one.

Example:

```python
for step in graph.stream({"message": "How much for a wedding photo shoot?"}, stream_mode="updates"):
    print(step)
# {'classify': {'intent': 'wedding'}}
# {'wedding': {'reply': 'For wedding and video enquiries, please contact the owner: ...'}}
```

`stream_mode="updates"` shows which node ran and what it changed. If a message goes down the wrong path, the first streamed line (the intent) shows why.

## Notes on the Test Messages

The test messages are chosen so **no order is saved to your sheet**. For example, "I want 2 PVC cards" has no name, so the order agent asks for it instead of calling `log_order`.

## Limitations and Next Steps

- This graph has **no conversation memory yet**: each message is handled on its own
- `draw_mermaid_png()` needs internet access. If it fails, the notebook prints the diagram as text that can be pasted into [mermaid.live](https://mermaid.live)
- Keep the `Literal` values in `Intent` and the mapping in `add_conditional_edges` in sync, because every label the classifier can return needs an entry
- **Day 7:** add a checkpointer so the graph remembers each customer, and add **owner approval** steps (for example discounts and wedding bookings)
- **Day 8:** loops between agents

## Concepts Covered

- Workflows vs agents, and combining them
- Chain-of-Thought, ReAct and Plan-and-Execute
- Intent classification with structured output
- LangGraph state (`TypedDict`), nodes, edges and `START` / `END`
- Conditional edges for routing
- Drawing and streaming a graph for debugging
- Focused agents with limited tool sets
- Testing a router with expected labels and an accuracy score

## Tech Stack

- Python 3, Google Colab
- LangChain and LangGraph (`StateGraph`, `create_agent`)
- Groq API, model `openai/gpt-oss-20b`
- ChromaDB (in-memory)
- Pydantic
- gspread and Google Sheets

## Project Structure

```
Day6/
├── Day6_SatishVMix_LangGraph_Workflow.ipynb   # Main notebook
├── business_facts.txt                         # Knowledge file used for RAG
└── README.md
```
