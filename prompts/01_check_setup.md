# Stage 1: check_setup.py

Slide: "Project set-up". Proves your API key, both models and ChromaDB work before you build anything.

### Prompt

Copy everything in the box into Copilot Chat (start a new chat):

```text
I am building a Python 3.12 script, check_setup.py, that checks my environment is ready for a RAG lab by checking my API key is set, testing the embedding model and the chat model on Azure OpenAI, and testing that ChromaDB can create a local vector database.

STAGE 1: PLAN (do not write any code yet)
List the blocks this script needs. For each block give the function names, their inputs and outputs, and the libraries used.

Blocks:
1. Imports and config
Load libraries and pull settings from a .env file with load_dotenv(override=True) so secrets stay out of the code.
Env var names: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_CHAT_DEPLOYMENT, AZURE_OPENAI_EMBEDDING_DEPLOYMENT
Libraries/services: os, python-dotenv, openai (OpenAI client), chromadb
Authentication: API key read from .env (AZURE_OPENAI_API_KEY), never typed into the code. OpenAI client: base_url = AZURE_OPENAI_ENDPOINT + "/openai/v1/", api_key = os.getenv("AZURE_OPENAI_API_KEY").

2. Inputs and data
Input source: hardcoded strings
Input format: one phrase to embed ("faulty laptop screen") and one chat prompt ("Say hello to the JayBee HiFi team in 5 words.")

3. Core logic
What makes this project: a setup checker that runs 4 checks in order: (1) check that AZURE_OPENAI_API_KEY is set in .env, (2) create one embedding, (3) get one chat reply, (4) create a temporary ChromaDB collection in a folder called vector_db, add one item, count it, then delete the collection.
Rules or behaviour: each check is its own function. If a check fails, print a plain-English hint AND the real error message, then stop. Hints: missing key -> "add AZURE_OPENAI_API_KEY to your .env file"; 401 -> "check AZURE_OPENAI_API_KEY in .env (no quotes or spaces)"; 404 or DeploymentNotFound -> "check the exact deployment names and endpoint in .env"; 400 content filter -> "choose a chat deployment with the Default content filter".

4. Model or tool calls
Calls needed: os.getenv("AZURE_OPENAI_API_KEY") (check it is not empty); client.embeddings.create(model=embedding deployment, input=[phrase], dimensions=1536); client.chat.completions.create(model=chat deployment, messages=[...]); chromadb.PersistentClient(path="vector_db"), get_or_create_collection(name="setup_check", embedding_function=None), add(ids=[...], documents=[...], embeddings=[...]), count(), delete_collection("setup_check")
Provider and model: Azure OpenAI on Azure AI Foundry with API key authentication; ChromaDB running locally

5. Output handling
Output type: print to stdout
Format details: one line per check, "✅ <check>: <detail>" (key OK, vector length, the chat reply, items stored) or "❌ <check>: <hint>" followed by " Error: <the real exception text>". End with "All checks passed" if all 4 pass.

STAGE 2: CODE (only after I approve the plan)
Write the whole script following the plan, with these constraints:
- Keep: the 4 check functions, hints plus real errors, a main() called under if __name__ == "__main__"
- Drop: CLI args, streaming, retries, classes, type hints, logging frameworks
- Output: code only, no explanation
```

### Before you approve the plan, check

- [ ] The API key comes from .env with os.getenv (it is never typed into the code), and base_url ends in /openai/v1/

- [ ] ChromaDB uses PersistentClient(path="vector_db") and embedding_function=None (we always supply our own vectors)

- [ ] A failed check prints the real error

### Run and expected output

```powershell
python check_setup.py
```

```text
✅ key: OK
✅ embedding: vector length 1536
✅ chat: Hello JayBee HiFi team, welcome!
✅ chromadb: 1 item stored and cleaned up
All checks passed
```

A new folder vector_db appears: that's your vector database on disk.
