# Plan: Stage 4 - `rag_answer.py`

## Block 1: Imports and Config

| Item | Detail |
|---|---|
| **Libraries** | `os`, `re`, `python-dotenv` (`load_dotenv`), `openai` (`OpenAI`, `BadRequestError`) |
| **Local import** | `search` from `search_test.py` (same directory) |
| **Config loading** | `load_dotenv(override=True)` called at module level before client init |
| **Env vars read** | `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_CHAT_DEPLOYMENT` |
| **Client init** | `OpenAI(base_url=os.getenv("AZURE_OPENAI_ENDPOINT") + "/openai/v1/", api_key=os.getenv("AZURE_OPENAI_API_KEY"))` stored in a module-level `client` variable |
| **Constants** | `SYSTEM_PROMPT` (exact multi-line string per spec), `CHAT_DEPLOYMENT = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT")` |

---

## Block 2: Inputs and Data

| Item | Detail |
|---|---|
| **Location** | Inside `if __name__ == "__main__":` guard only |
| **Variable** | `demo_questions` — a list of `(question: str, role: str)` tuples |
| **Contents** | The four hardcoded pairs specified in the requirements |
| **No function needed** | Data is iterated directly in the main block |

---

## Block 3: Core Logic

### Function: `build_sources(results)`

| Aspect | Detail |
|---|---|
| **Input** | `results` — list of dicts returned by `search()`, each containing at minimum `title`, `source`, `status`, and `content` keys |
| **Output** | A single formatted string where each chunk is numbered `[n] title \| source \| status` followed by its content on the next line, with a blank line separating chunks |
| **Libraries used** | None (pure string formatting) |

### Function: `answer(question, role="team_member", current_only=True)`

| Aspect | Detail |
|---|---|
| **Inputs** | `question: str`, `role: str` (default `"team_member"`), `current_only: bool` (default `True`) |
| **Step 1** | Call `search(question, role=role, current_only=current_only)` → `results` |
| **Step 2** | Call `build_sources(results)` → `sources_text` |
| **Step 3** | Build user message: `"Question: <question>\n\nSources:\n<sources_text>"` |
| **Step 4** | Call `client.chat.completions.create(model=CHAT_DEPLOYMENT, messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_message}])` |
| **Step 5** | Extract answer text from `response.choices[0].message.content` |
| **Step 6** | Use `re.findall(r'\[(\d+)\]', answer_text)` to find all cited source numbers; map them back to the corresponding titles from `results` (deduplicated, preserving order) |
| **Step 7** | Return `{"answer": answer_text, "sources": [cited_titles], "tokens": response.usage.total_tokens}` |
| **Error handling** | Catch `openai.BadRequestError`: return `{"answer": "This question was blocked by the content safety filter. Please rephrase or ask the store manager.", "sources": [], "tokens": 0}` |
| **Libraries used** | `re`, `openai` (`BadRequestError`), local `search`, module-level `client` and `CHAT_DEPLOYMENT` |

---

## Block 4: Model / Tool Calls

| Item | Detail |
|---|---|
| **Single call site** | Inside `answer()` only |
| **API** | `client.chat.completions.create()` |
| **Parameters** | `model=CHAT_DEPLOYMENT`, `messages=[system, user]` — no temperature, no streaming, no max_tokens override |
| **Auth** | API key via client constructor (from `.env`) |
| **Error path** | `openai.BadRequestError` caught in `answer()`, returns safe fallback dict |

---

## Block 5: Output Handling

| Item | Detail |
|---|---|
| **Location** | Inside `if __name__ == "__main__":` guard |
| **Loop** | Iterate over `demo_questions`, unpacking `(question, role)` |
| **Per-item output** | Print `"=" * 60`, then `"Role: <role>"`, then `"Q: <question>"`, then a blank line, then the answer text, then `"Sources:"` with each cited title on its own line, then `"Tokens: <n>"` |
| **Function called** | `answer(question, role=role)` |
| **Libraries used** | None (built-in `print`) |

---

## Summary of All Functions

| Function | Inputs | Outputs | Called By |
|---|---|---|---|
| `build_sources(results)` | List of chunk dicts | Formatted sources string | `answer()` |
| `answer(question, role, current_only)` | Question string, role string, current_only bool | Dict with `answer`, `sources`, `tokens` | Main block (and importable by other scripts) |

## Libraries Summary

| Library | Purpose |
|---|---|
| `os` | Read environment variables |
| `re` | Extract citation numbers from answer text |
| `python-dotenv` | Load `.env` file with `override=True` |
| `openai` | Azure OpenAI chat completions client and `BadRequestError` |
| `search_test.search` | Retrieve relevant chunks from ChromaDB |