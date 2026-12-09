# Stage 3: search_test.py

Slides: "Step 2: Retrieval" and "Similar concepts sit together in the vector space". The question becomes a vector; ChromaDB returns the closest chunks with a distance (smaller = closer meaning).

### Prompt

Copy everything in the box into Copilot Chat (start a new chat):

```text
I am building a Python 3.12 script, search_test.py, that runs semantic search over my ChromaDB vector database, applies metadata filters for the user's role and document freshness, and prints the closest chunks with their distances.

STAGE 1: PLAN (do not write any code yet)
List the blocks this script needs. For each block give the function names, their inputs and outputs, and the libraries used.

Blocks:
1. Imports and config
Load libraries and pull settings from a .env file with load_dotenv(override=True) so secrets stay out of the code.
Env var names: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_EMBEDDING_DEPLOYMENT
Libraries/services: os, python-dotenv, openai (OpenAI client), chromadb
Authentication: API key read from .env (AZURE_OPENAI_API_KEY), never typed into the code. OpenAI client: base_url = AZURE_OPENAI_ENDPOINT + "/openai/v1/", api_key = os.getenv("AZURE_OPENAI_API_KEY").
Constants: DB_PATH = "vector_db", COLLECTION = "jaybee_kb"

2. Inputs and data
Input source: a hardcoded list of test cases (question, role, current_only)
Input format:
("The customer's laptop screen has gone completely black", "team_member", True)
("What's our profit on the Lumen X14?", "team_member", True)
("What's our profit on the Lumen X14?", "store_manager", True)
("Can a customer return something they no longer want?", "team_member", True)
("Can a customer return something they no longer want?", "team_member", False)
("What time does the staff Christmas party start?", "team_member", True)

3. Core logic
What makes this project: the retrieval step of a RAG system with security trimming and freshness.
Rules or behaviour:
- embed(text) returns one embedding vector (dimensions=1536).
- build_where(role, current_only): collect conditions in a list: role "team_member" adds {"audience": "all_staff"}; role "store_manager" adds nothing; current_only adds {"status": "current"}. Return None if the list is empty, the single dict if it has one item, and {"$and": list} if it has two (ChromaDB rejects $and with fewer than two conditions).
- search(question, role="team_member", top=4, current_only=True) returns a list of dicts with title, content, source, audience, status and distance, closest first.

4. Model or tool calls
Calls needed: client.embeddings.create(model=embedding deployment, input=[text], dimensions=1536); chromadb.PersistentClient(path=DB_PATH).get_collection(COLLECTION).query(query_embeddings=[vector], n_results=top, where=build_where(...), include=["documents", "metadatas", "distances"])
Provider and model: Azure OpenAI embedding deployment with API key authentication; ChromaDB locally

5. Output handling
Output type: print to stdout
Format details: for each test case print "Q: <question> [role=<role>, current_only=<True/False>]", then the top 3 results as " <distance rounded to 3> | <title> | <status>".

STAGE 2: CODE (only after I approve the plan)
Write the whole script following the plan, with these constraints:
- Keep: embed(), build_where() and search() importable by other scripts; run the demo only under if __name__ == "__main__"
- Drop: CLI args, retries, async, classes, type hints, logging frameworks
- Output: code only, no explanation
```

### Before you approve the plan, check

- [ ] The filter is passed into collection.query(where=...), not applied in Python afterwards

- [ ] build_where returns None, a single dict, or {"$and": [...]} depending on the number of conditions

- [ ] It uses query_embeddings (our Azure vectors), not query_texts

### Run

```powershell
python search_test.py
```

### What to notice

- "Screen has gone completely black" finds the Lumen X14 product guide by meaning: the guide says "black screen with no backlight".

- "Profit" as team member: the pricing guide never appears. As store manager: it does. Security happens in the database query.

- "No longer want" with current_only=False: the superseded 2023 policy can appear. With True it can't.

- Christmas party: every distance is noticeably higher, because nothing in the database is about it. Compare the numbers with the first question. Discuss: could we use a distance threshold to say "I don't know"? (That's a stretch task.)
