# Plan: `check_setup.py` — RAG Lab Environment Checker

**Stage:** 1 (Plan only — no code yet)
**Python:** 3.12
**Purpose:** Verify the environment is ready for a RAG lab by running 4 checks in order:
1. API key set in `.env`
2. Embedding model works on Azure OpenAI
3. Chat model works on Azure OpenAI
4. ChromaDB can create a local vector database

---

## 1. Imports and Config

| Function / Statement | Inputs | Outputs | Libraries |
| :--- | :--- | :--- | :--- |
| `load_dotenv(override=True)` | None (reads `.env` in cwd) | Populates `os.environ` | `dotenv` |
| Module-level constants | `os.getenv("AZURE_OPENAI_ENDPOINT")`, etc. | `ENDPOINT`, `API_KEY`, `CHAT_DEPLOYMENT`, `EMBEDDING_DEPLOYMENT` | `os` |
| OpenAI client instantiation | `base_url=f"{ENDPOINT}/openai/v1/"`, `api_key=API_KEY` | `client` (OpenAI instance) | `openai` |

**Env var names:**
- `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_CHAT_DEPLOYMENT`
- `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`

**Authentication:** API key read from `.env` (`AZURE_OPENAI_API_KEY`), never typed into the code.
**Client setup:** `base_url = AZURE_OPENAI_ENDPOINT + "/openai/v1/"`, `api_key = os.getenv("AZURE_OPENAI_API_KEY")`.

---

## 2. Inputs and Data

| Variable | Value | Usage |
| :--- | :--- | :--- |
| `TEST_PHRASE` | `"faulty laptop screen"` | Input for embedding check |
| `TEST_PROMPT` | `"Say hello to the JayBee HiFi team in 5 words."` | User message for chat check |

**Input source:** hardcoded strings.

---

## 3. Core Logic

Each check is its own function. If a check fails, print a plain-English hint **and** the real error message, then stop (exit non-zero).

| Function | Inputs | Outputs | Behavior & Hints |
| :--- | :--- | :--- | :--- |
| `check_api_key()` | None | Prints ✅ or ❌ + exits | Checks `API_KEY` is truthy. Hint: `"add AZURE_OPENAI_API_KEY to your .env file"` |
| `check_embedding(client, deployment, phrase)` | OpenAI client, deployment name, test phrase | Prints ✅ with vector length or ❌ + exits | Calls `client.embeddings.create`. Hints: 401 → key format; 404/DeploymentNotFound → names/endpoint |
| `check_chat(client, deployment, prompt)` | OpenAI client, deployment name, test prompt | Prints ✅ with reply text or ❌ + exits | Calls `client.chat.completions.create`. Hints: 401 → key format; 404 → names/endpoint; 400 content filter → use Default filter |
| `check_chromadb(embedding_vector)` | List[float] from embedding check | Prints ✅ with count or ❌ + exits | Creates `PersistentClient(path="vector_db")`, adds 1 doc, counts, deletes collection. No external API hints needed. |

**Hint catalog:**
- Missing key → `add AZURE_OPENAI_API_KEY to your .env file`
- 401 → `check AZURE_OPENAI_API_KEY in .env (no quotes or spaces)`
- 404 or DeploymentNotFound → `check the exact deployment names and endpoint in .env`
- 400 content filter → `choose a chat deployment with the Default content filter`

---

## 4. Model / Tool Calls

| Call Site | Exact Call | Purpose |
| :--- | :--- | :--- |
| `check_embedding` | `client.embeddings.create(model=deployment, input=[phrase], dimensions=1536)` | Verify embedding deployment works |
| `check_chat` | `client.chat.completions.create(model=deployment, messages=[{"role":"user","content":prompt}])` | Verify chat deployment works |
| `check_chromadb` | `chromadb.PersistentClient(path="vector_db")` → `get_or_create_collection(name="setup_check", embedding_function=None)` → `add(ids=["test"], documents=["test"], embeddings=[vec])` → `count()` → `delete_collection("setup_check")` | Verify local vector store read/write/delete |

**Provider / model:** Azure OpenAI on Azure AI Foundry with API key authentication; ChromaDB running locally.

---

## 5. Output Handling

**Output type:** print to stdout.

| Check | Success Format | Failure Format |
| :--- | :--- | :--- |
| API Key | `✅ API key: set` | `❌ API key: add AZURE_OPENAI_API_KEY to your .env file` |
| Embedding | `✅ Embedding: <length>-dimensional vector created` | `❌ Embedding: <hint>` + newline + `   Error: <exception>` |
| Chat | `✅ Chat: <reply text>` | `❌ Chat: <hint>` + newline + `   Error: <exception>` |
| ChromaDB | `✅ ChromaDB: 1 item stored and retrieved` | `❌ ChromaDB: <error detail>` + newline + `   Error: <exception>` |
| Final | `All checks passed` (only if all 4 succeed) | Script exits on first failure |

---

## Execution Flow

```mermaid
flowchart TD
    A[main] --> B[check_api_key]
    B -- fail --> X[exit]
    B -- pass --> C[check_embedding]
    C -- fail --> X
    C -- pass --> D[check_chat]
    D -- fail --> X
    D -- pass --> E[check_chromadb]
    E -- fail --> X
    E -- pass --> F["print 'All checks passed'"]