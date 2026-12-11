# Plan: Stage 3 - search_test.py - ChromaDB Semantic Search Script

## Overview
Build a Python 3.12 script that runs semantic search over a ChromaDB vector database with metadata filtering for role-based security trimming and document freshness.

## Blocks

### 1. Imports and Config
- **Libraries:** `os`, `dotenv` (`load_dotenv`), `openai` (`OpenAI`), `chromadb`
- **Function/Block:** Module-level configuration
  - Call `load_dotenv(override=True)`
  - Environment variables: `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`
  - Outputs:
    - `client`: Initialized `OpenAI` client with `base_url=f"{endpoint}/openai/v1/"` and `api_key` from env
    - `EMBEDDING_MODEL`: String from `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`
    - `DB_PATH`: Constant `"vector_db"`
    - `COLLECTION`: Constant `"jaybee_kb"`

### 2. Inputs and Data
- **Block:** Test case definition (inside `if __name__ == "__main__"`)
- **Data Structure:** List of tuples `(question, role, current_only)`
- **Values:**
  ```python
  ("The customer's laptop screen has gone completely black", "team_member", True)
  ("What's our profit on the Lumen X14?", "team_member", True)
  ("What's our profit on the Lumen X14?", "store_manager", True)
  ("Can a customer return something they no longer want?", "team_member", True)
  ("Can a customer return something they no longer want?", "team_member", False)
  ("What time does the staff Christmas party start?", "team_member", True)
  ```

### 3. Core Logic

#### Function: `embed(text)`
- **Input:** `text` (string)
- **Output:** List of floats (1536-dim vector)
- **Library:** `openai` (via global `client`)
- **Logic:** Calls `client.embeddings.create(model=EMBEDDING_MODEL, input=[text], dimensions=1536)` and returns `data[0].embedding`

#### Function: `build_where(role, current_only)`
- **Inputs:** `role` (string), `current_only` (bool)
- **Output:** Dict or None
- **Logic:**
  - Initialize empty list `conditions`
  - If `role == "team_member"`: append `{"audience": "all_staff"}`
  - If `current_only`: append `{"status": "current"}`
  - Return `None` if empty, single dict if len==1, `{"$and": conditions}` if len>=2

#### Function: `search(question, role="team_member", top=4, current_only=True)`
- **Inputs:** `question` (str), `role` (str), `top` (int), `current_only` (bool)
- **Output:** List of dicts `{title, content, source, audience, status, distance}`
- **Libraries:** `chromadb`, `openai` (via `embed()`)
- **Logic:**
  1. Get embedding via `embed(question)`
  2. Connect to ChromaDB: `chromadb.PersistentClient(path=DB_PATH).get_collection(COLLECTION)`
  3. Build filter: `build_where(role, current_only)`
  4. Query collection with `query_embeddings`, `n_results=top`, `where=filter`, `include=["documents", "metadatas", "distances"]`
  5. Zip results into list of dicts, sorted by distance

### 4. Model or Tool Calls
- **Azure OpenAI:** `client.embeddings.create(model=..., input=[...], dimensions=1536)`
- **ChromaDB:** `collection.query(query_embeddings=[...], n_results=..., where=..., include=[...])`

### 5. Output Handling
- **Block:** Main execution loop (inside `if __name__ == "__main__"`)
- **Format:**
  ```text
  Q: <question> [role=<role>, current_only=<True/False>]
   <distance:.3f> | <title> | <status>
   <distance:.3f> | <title> | <status>
   <distance:.3f> | <title> | <status>
  ```
- **Logic:** Iterate test cases → call `search()` → print header → print top 3 results (or fewer if less returned)

## Constraints
- Keep `embed()`, `build_where()`, and `search()` importable by other scripts
- Run demo only under `if __name__ == "__main__"`
- Drop: CLI args, retries, async, classes, type hints, logging frameworks
- Authentication: API key read from `.env`, never hardcoded