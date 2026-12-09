# JayBee Store Assistant: starter kit (Week 4 lab)

Build a production-style RAG assistant, one script at a time, by prompting an AI assistant. This folder has everything **except the code**: you generate each script from a ready-made prompt, check the plan, then run and test it.

## The problem

**JayBee HiFi** is a fictional Australian electronics retailer with 58 stores. Store staff are asked about faulty products, returns, warranties and price matching all day, and wrong answers are costly. Saying *"it's out of warranty, nothing we can do"* can breach the Australian Consumer Law (ACL), and the regulator (ACCC) penalises retailers for misleading customers.

Your job: build **JayBee Store Assistant**, an internal chat assistant that answers staff questions **only** from the ACL and JayBee HiFi's own documents, **cites** its sources, and **refuses** when the answer isn't there.

**The headline question** (asked by a store team member):

> *A customer's Lumen X14 laptop, bought 14 months ago for $1,499, now has a completely black screen. The 12-month manufacturer's warranty has expired. What can we offer?*

A good answer says: consumer guarantees still apply after the warranty ends; a black screen with no backlight is a display hardware fault that can't be fixed in store; if the failure is **major**, the customer chooses a refund or replacement (refunds over $500 need manager approval); if **minor**, a free repair, with a loan device if it takes more than 10 business days; never charge an assessment fee.

### The two traps your system must handle

| Trap | Document | What must happen |
|---|---|---|
| **Security** | `CONFIDENTIAL_manager_pricing_guide.md` (margins, commission) | Team members never see it; store managers can |
| **Freshness** | `jaybee_returns_policy_2023.md` (superseded: old $79 fee, 14-day credit note) | Never used while "current policies only" is on |

### Key design decisions

| # | Decision | Chosen |
|---|---|---|
| D1 | How the model gets our knowledge | RAG (not fine-tuning) |
| D2 | Vector store | ChromaDB, local folder `vector_db/` |
| D3 | Retrieval | Vector search, cosine distance, top 4 |
| D4 | Access control | `audience` metadata filter **inside** the database query |
| D5 | Freshness | `status` metadata filter |
| D6 | Authentication | API key in `.env`, never committed to Git |
| D7 | Quality | 8 golden tests with pass/fail, latency and tokens |

## What's in this folder

| Item | What it is |
|---|---|
| `data/` | The 8 documents the assistant knows (2 ACL summaries, 6 fictional JayBee HiFi documents) |
| `prompts/` | One file per stage: the prompt to paste, what to check before approving, and the expected output |
| `.streamlit/config.toml`, `assets/logo.svg` | Brand theme and logo for the app (stage 6) |
| `.env.example` | The 4 settings you need |
| `requirements.txt`, `.gitignore` | Libraries to install; files Git must ignore |

The document metadata (source, audience, status) is already inside the stage 2 prompt.

## Before you start

Complete the **Week 4 Project Setup** doc first. Your trainer gives you the endpoint, the API key and the two deployment names.

**Python:** use the version you already have if it is **3.12, 3.13 or 3.14** on a 64-bit laptop (the lab was tested on 3.14). Install Python 3.12 x64 only if yours is older, your laptop is ARM (Surface Pro X, Snapdragon/Copilot+ PC), or installing ChromaDB fails. The setup doc's Step 1 shows how to check.

```powershell
# Windows (in this folder; use your version, e.g. py -3.12 or py -3.13)
py -3.14 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
```

```bash
# Mac (in this folder)
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and fill in the 4 values. The endpoint is **only** `https://<name>.openai.azure.com`, with nothing after it. The API key is a secret: never paste it into code, chat or Git (`.env` is already in `.gitignore`).

## The stages

Read [`prompts/00_prompt_framework.md`](prompts/00_prompt_framework.md) first: it explains the prompt shape and the build loop you repeat for every stage.

| Stage | Prompt file | You create | Done when |
|---|---|---|---|
| 1 | [`01_check_setup.md`](prompts/01_check_setup.md) | `check_setup.py` | 4 green ticks, "All checks passed" |
| 2 | [`02_ingest.md`](prompts/02_ingest.md) | `ingest.py` | About 10 chunks stored; 2023 policy `superseded`, pricing guide `managers_only` |
| 3 | [`03_search_test.md`](prompts/03_search_test.md) | `search_test.py` | Pricing guide only for store manager; 2023 policy only when `current_only=False` |
| 4 | [`04_rag_answer.md`](prompts/04_rag_answer.md) | `rag_answer.py` | Headline answer cited; margin refused for team member, 22% for manager |
| 5 | [`05_evaluate.md`](prompts/05_evaluate.md) | `evaluate.py` | Baseline 7/8 or better, saved to `eval_results.json` |
| 6 | [`06_app.md`](prompts/06_app.md) | `app.py` | Chat app runs with `python -m streamlit run app.py` |
| 7 | [`07_architecture.md`](prompts/07_architecture.md) | `architecture.md` | Mermaid diagram renders in the preview |

Keep a file `my_plans.md` and paste each approved Stage 1 plan into it as you go.

## Your folder at the end

```
jaybee-rag/
├─ .env                  # your settings (never commit)
├─ .streamlit/config.toml
├─ assets/logo.svg
├─ data/                 # the 8 documents
├─ prompts/              # the stage prompts
├─ vector_db/            # ChromaDB (rebuilt by ingest.py, never commit)
├─ check_setup.py
├─ ingest.py
├─ search_test.py
├─ rag_answer.py
├─ evaluate.py
├─ eval_results.json
├─ app.py
├─ architecture.md
└─ my_plans.md
```

## What to submit

- [ ] Screenshot of `check_setup.py` with all 4 checks passing
- [ ] `eval_results.json` and your baseline score (target 7/8 or better)
- [ ] Screenshots of the app: the headline question as Team member, and the margin question as Team member and as Store manager
- [ ] `architecture.md` with your Mermaid diagram
- [ ] One paragraph: which design decision (D1 to D7) mattered most in your results, and what you'd change to run this in 58 stores
- [ ] `my_plans.md` with your 6 Stage 1 plans

Push to **your own** GitHub repository, not the course repository. Never commit `.env`, `.venv/` or `vector_db/` (they're already in `.gitignore`).

## If something goes wrong

| You see | Do this |
|---|---|
| `404 - Resource not found` | Your endpoint has extra path on it. Keep only `https://<name>.openai.azure.com` |
| `DeploymentNotFound` | Copy the deployment's exact **Name** (often with a suffix), not the model name |
| `401` | The API key in `.env` is wrong: check for quotes, spaces or missing characters |
| `400 content_filter` on normal questions | Ask your trainer for a deployment with the Default content filter |
| *Building wheel for chromadb … error* or *link.exe not found* | Wrong Python. Install Python 3.12 **x64**, delete `.venv`, recreate it |
| ChromaDB `$and` error | `build_where` must return `None`, one dict, or `$and` with two conditions |
| ChromaDB downloads a model / onnx error | Use `embedding_function=None` and `query_embeddings` |
| *Collection jaybee_kb does not exist* | Run `python ingest.py` in this folder first |
| `429 Too Many Requests` | Many students at once: wait a few seconds and run again |
| Copilot's code doesn't match the plan | Paste the plan back: *"Rewrite following the approved plan exactly"* |

*JayBee HiFi, Lumen and ShieldCare are fictional. The ACL summaries are general information, not legal advice.*