# Plan: Stage 2 - ingest.py

## Problem Statement
Create `ingest.py` that loads 8 markdown documents from `./data`, splits them into chunks, generates embeddings via Azure OpenAI, and stores everything in a local ChromaDB vector database.

## Approach
A single Python script following the exact specification from the bootcamp prompt. No classes, no CLI args, no type hints, no logging frameworks — just functions and straightforward procedural code matching the style already established in `check_setup.py`.

## Key Decisions
- Use env var names from `.env` (not `.env.example`): `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`
- Match `check_setup.py` pattern: `OpenAI(base_url=ENDPOINT + "/openai/v1/", api_key=API_KEY)`
- `embedding_function=None` so ChromaDB doesn't download its own model
- Cosine distance via `configuration={"hnsw": {"space": "cosine"}}`
- Single embedding call with all chunk texts and `dimensions=1536`
- Delete-then-create collection pattern for safe re-runs
- `chunk_text` splits on blank lines (paragraphs), accumulates up to `max_chars=800`

## Files to Create
- `/home/valgoodlandia/Documents/ai-bootcamp/ai-jaybee-store-assistant/ingest.py`

## Todos

### 1. Write ingest.py
Create the complete script with these blocks:
- **Imports & config**: `os`, `pathlib.Path`, `dotenv.load_dotenv`, `openai.OpenAI`, `chromadb`; load env vars; set `DB_PATH = "vector_db"`, `COLLECTION = "jaybee_kb"`
- **METADATA dict**: hardcoded at top with all 8 entries containing `source`, `audience`, `status`
- **chunk_text function**: split on `\n\n`, accumulate paragraphs until next would exceed `max_chars`, yield chunks
- **Main logic**:
  1. Load 8 `.md` files from `./data`, print "Loaded 8 documents"
  2. Chunk each file, build parallel lists of ids, documents, metadatas
  3. Print "Created N chunks"
  4. Print one line per chunk: id, audience, status, first 60 chars of text
  5. Call Azure OpenAI embeddings API (single call, all texts, dimensions=1536)
  6. Delete collection if exists (try/except), create with cosine distance
  7. Add to ChromaDB collection
  8. Print final summary line

### 2. Verify script runs
Execute `python ingest.py` from the project directory using the `.venv` and confirm expected output (~10-13 chunks, correct metadata values).