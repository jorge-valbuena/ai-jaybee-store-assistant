# Stage 2: ingest.py

Slide: "Step 1: Embedding": split files into pieces, turn each piece into numbers, save them in a vector database. Builds decisions D2, D4 and D5.

### Prompt

Copy everything in the box into Copilot Chat (start a new chat):

```text
I am building a Python 3.12 script, ingest.py, that loads 8 markdown documents with metadata, splits them into chunks, turns each chunk into an embedding with Azure OpenAI, and stores the chunks, embeddings and metadata in a local ChromaDB vector database.

STAGE 1: PLAN (do not write any code yet)
List the blocks this script needs. For each block give the function names, their inputs and outputs, and the libraries used.

Blocks:
1. Imports and config
Load libraries and pull settings from a .env file with load_dotenv(override=True) so secrets stay out of the code.
Env var names: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_EMBEDDING_DEPLOYMENT
Libraries/services: os, pathlib, python-dotenv, openai (OpenAI client), chromadb
Authentication: API key read from .env (AZURE_OPENAI_API_KEY), never typed into the code. OpenAI client: base_url = AZURE_OPENAI_ENDPOINT + "/openai/v1/", api_key = os.getenv("AZURE_OPENAI_API_KEY").
Constants: DB_PATH = "vector_db", COLLECTION = "jaybee_kb"

2. Inputs and data
Input source: the 8 .md files in the ./data folder, plus a METADATA dictionary hardcoded at the top of the script
Input format: METADATA = {file name: {"source": ..., "audience": ..., "status": ...}} with these 8 entries:
acl_consumer_guarantees.md: ACCC (summary), all_staff, current
acl_warranties.md: ACCC (summary), all_staff, current
jaybee_returns_policy_2026.md: JayBee HiFi, all_staff, current
jaybee_returns_policy_2023.md: JayBee HiFi, all_staff, superseded
jaybee_faulty_goods_procedure.md: JayBee HiFi, all_staff, current
jaybee_price_match_policy.md: JayBee HiFi, all_staff, current
product_guide_lumen_x14.md: JayBee HiFi, all_staff, current
CONFIDENTIAL_manager_pricing_guide.md: JayBee HiFi, managers_only, current

3. Core logic
What makes this project: the ingestion half of a RAG system using a vector database.
Rules or behaviour:
- chunk_text(text, max_chars=800): split the text on blank lines into paragraphs; keep adding paragraphs to the current chunk until the next one would make it longer than max_chars, then start a new chunk.
- Each chunk gets: an id (file name with "." replaced by "_", then "-" and the chunk number), the chunk text, and metadata {"title": file name, "source": ..., "audience": ..., "status": ...}.
- Delete the collection first if it already exists (catch the error if it doesn't), so the script can be re-run safely.
- Create the collection with cosine distance: get_or_create_collection(name=COLLECTION, embedding_function=None, configuration={"hnsw": {"space": "cosine"}}).

4. Model or tool calls
Calls needed: client.embeddings.create(model=embedding deployment, input=[all chunk texts], dimensions=1536) in one call; chromadb.PersistentClient(path=DB_PATH); client.delete_collection(COLLECTION); get_or_create_collection(...); collection.add(ids=[...], documents=[...], embeddings=[...], metadatas=[...]); collection.count()
Provider and model: Azure OpenAI embedding deployment (text-embedding-3-large) with API key authentication; ChromaDB running locally

5. Output handling
Output type: print to stdout
Format details: "Loaded 8 documents", "Created N chunks", one line per chunk with id, audience, status and the first 60 characters of text, then "Stored N chunks in ChromaDB collection jaybee_kb (folder: vector_db)".

STAGE 2: CODE (only after I approve the plan)
Write the whole script following the plan, with these constraints:
- Keep: METADATA at the top, the chunk_text function, delete-then-create of the collection, embedding_function=None
- Drop: CLI args, retries, async, batching, classes, type hints, logging frameworks
- Output: code only, no explanation
```

### Before you approve the plan, check

- [ ] Metadata includes audience and status for every chunk (security and freshness depend on it)

- [ ] embedding_function=None: we always pass our own Azure OpenAI vectors (otherwise ChromaDB tries to download its own model)

- [ ] Cosine distance: configuration={"hnsw": {"space": "cosine"}}

- [ ] The embedding call uses dimensions=1536

### Run and expected output

```powershell
python ingest.py
```

About 10 to 13 chunks; the 2023 policy shows status=superseded and the pricing guide shows audience=managers_only. The vector_db folder now holds your vector database.

Try it (slide: chunking): set max_chars to 200, re-run and compare the chunk count. Set it back to 800 and re-run.
