# Stage 1 Plan: JayBee HiFi Store Assistant (`app.py`)

## 1. Imports and Config

| Item | Detail |
| :--- | :--- |
| **Libraries** | `streamlit` (as `st`), `time`, `pathlib.Path`, `rag_answer.answer` |
| **Constants** | `TEAL`, `TEAL_DARK`, `GOLD`, `INK`, `MUTED`, `LINE`, `TINT`, `PAPER` (all `str` hex codes) |
| **Page Setup** | `st.set_page_config(page_title="JayBee Store Assistant", page_icon="assets/logo.svg", layout="wide", initial_sidebar_state="expanded")` — must be first Streamlit call |
| **Env Vars** | None directly; delegated to `rag_answer.py` |

## 2. Inputs and Data

| Item | Detail |
| :--- | :--- |
| **TILES** | `list[tuple[str, str, str]]` — 4 entries: `("FAULTS", "Faulty laptop", "A customer's Lumen X14...")`, `("RETURNS", "Change of mind", "Can a customer return...")`, `("PRICING", "Price match", "Can I price match...")`, `("MANAGERS", "Margins", "What is our margin...")` |
| **Chat Input** | `st.chat_input("Ask about returns, faults, warranties or price match...")` → `str \| None` |
| **Role Selector** | `st.sidebar.radio("Signed in as", ["Team member", "Store manager"])` → mapped to `"team_member"` or `"store_manager"` |
| **Policy Toggle** | `st.sidebar.toggle("Current policies only", value=True)` → `bool` (`current_only`) |
| **Pending Question** | `st.session_state.pending` — set by tile click, popped before processing |

## 3. Core Logic

| Function / Block | Inputs | Outputs | Notes |
| :--- | :--- | :--- | :--- |
| `logo_svg()` | None | `str` (raw SVG markup) | Reads `assets/logo.svg` via `Path.read_text()` |
| `add_style()` | None | None | Single `st.markdown("<style>...</style>", unsafe_allow_html=True)` covering: main area, sidebar, `.jb-header`, `.jb-badge`, `.jb-strip`, `.jb-welcome`, tiles, chat messages, `.jb-tag`, `.jb-meta`, chat input |
| `header(role_label)` | `role_label: str` ("Team member" or "Store manager") | None | Renders `.jb-header` band (inline logo + wordmark + role badge) and `.jb-strip` via `st.markdown(unsafe_allow_html=True)` |
| `pretty_title(file_name)` | `file_name: str` (e.g. `"jaybee_returns_policy_2026.md"`) | `str` (e.g. `"JayBee HiFi Returns Policy 2026"`) | Strips extension, replaces underscores, title-cases |
| **Empty State** | None | None | `.jb-welcome` heading + sub-line; 4 tiles in `st.columns(4, gap="small")`; each button sets `st.session_state.pending` and calls `st.rerun()` |
| **Question Resolution** | Chat input value OR `st.session_state.pending` | `str` (the question to answer) | Pending takes priority and is popped |
| **Answer Flow** | `question`, `role`, `current_only` | None | Appends user msg to history; `st.spinner("Searching JayBee HiFi documents...")`; times `answer()` with `time.perf_counter()`; appends assistant msg with `sources`, `asked_as`, `seconds`, `tokens`; calls `st.rerun()` |
| **Sidebar** | None | None | Logo, brand text, divider, SETTINGS (role radio + toggle), divider, THIS SESSION (two `st.metric` tiles: Questions count + Tokens sum), New conversation button, disclaimer caption |
| **Session State** | `st.session_state.messages` | `list[dict]` | Each dict: `{role, content, sources, asked_as, seconds, tokens}` |

## 4. Model or Tool Calls

| Item | Detail |
| :--- | :--- |
| **Direct Calls** | None |
| **Delegated** | `answer(question, role=..., current_only=...)` from `rag_answer.py` handles all Azure OpenAI and ChromaDB interactions |
| **Return Shape** | Expected: object/dict with `.text` (str), `.sources` (list), `.tokens` (int) — exact shape confirmed at Stage 2 |

## 5. Output Handling

| Element | Rendering |
| :--- | :--- |
| **User Message** | `st.chat_message("user", avatar=":material/person:")` with markdown content |
| **Assistant Message** | `st.chat_message("assistant", avatar=":material/support_agent:")` containing: answer as markdown; `st.info(...)` if "can't find" present; `st.warning(...)` if content-filter blocked; "SOURCES" label (13px weight 800 MUTED); row of `.jb-tag` pills (`[n] <pretty_title>`); `.jb-meta` line (`<role> · <seconds>s · <tokens> tokens`) |
| **Metrics** | Sidebar `st.metric("Questions", count)` and `st.metric("Tokens", total)` updated from session history |

## Assumptions

- `answer()` returns an object with attributes or keys `text`, `sources` (list of filenames/strings), and `tokens` (int). If it returns a different shape, adapt at Stage 2.
- No type hints, classes, or external CSS/web fonts as specified.
- The `.streamlit/config.toml` and `assets/logo.svg` already exist and are correctly configured.
