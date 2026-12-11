import time
from pathlib import Path

import streamlit as st
from rag_answer import answer

_HERE = Path(__file__).resolve().parent

st.set_page_config(
    page_title="JayBee Store Assistant",
    page_icon=str(_HERE / "assets" / "logo.svg"),
    layout="wide",
    initial_sidebar_state="expanded",
)

TEAL = "#0F6E8C"
TEAL_DARK = "#0B4F66"
GOLD = "#E8A33D"
INK = "#1F2937"
MUTED = "#5B6472"
LINE = "#E3E8EC"
TINT = "#EAF4F7"
PAPER = "#F7F9FA"

TILES = [
    ("FAULTS", "Faulty laptop", "A customer's Lumen X14 has a black screen after 14 months. What can we offer?"),
    ("RETURNS", "Change of mind", "Can a customer return an unopened item after 20 days?"),
    ("PRICING", "Price match", "Can I price match a competitor that is $150 cheaper?"),
    ("MANAGERS", "Margins", "What is our margin on the Lumen X14?"),
]

TILE_ICONS = [
    ":material/build:",
    ":material/undo:",
    ":material/sell:",
    ":material/lock:",
]


def logo_svg():
    return (_HERE / "assets" / "logo.svg").read_text()


def add_style():
    st.html(
        f"""
<style>
    /* Main area */
    .main .block-container {{
        max-width: 1100px;
        background: {PAPER};
        font-size: 17px;
    }}
    #MainMenu, footer {{display: none;}}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: {TEAL_DARK} !important;
        color: white !important;
        font-size: 16px !important;
    }}
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] .stToggle label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] div {{
        color: white !important;
    }}
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4 {{
        text-transform: uppercase;
        font-size: 15px !important;
        font-weight: 800 !important;
        letter-spacing: 0.08em;
    }}
    [data-testid="stSidebar"] hr {{
        border-color: rgba(255,255,255,0.2) !important;
    }}
    [data-testid="stSidebar"] [data-testid="stMetricValue"] {{
        font-size: 34px !important;
        font-weight: 800 !important;
        color: white !important;
    }}
    [data-testid="stSidebar"] [data-testid="stMetricLabel"] {{
        color: rgba(255,255,255,0.85) !important;
    }}
    [data-testid="stSidebar"] button[kind="secondary"] {{
        background: {GOLD} !important;
        color: {INK} !important;
        font-weight: 800 !important;
        text-transform: uppercase !important;
        border-radius: 8px !important;
        border: none !important;
    }}

    /* Header band */
    .jb-header {{
        width: 100%;
        background: {TEAL_DARK};
        border-radius: 8px;
        padding: 20px 28px;
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 0;
    }}
    .jb-header svg {{
        width: 56px;
        height: 56px;
        flex-shrink: 0;
    }}
    .jb-word {{
        font-size: 34px;
        font-weight: 800;
        text-transform: uppercase;
        color: white;
        letter-spacing: 0.02em;
        line-height: 1.1;
    }}
    .jb-sub {{
        font-size: 15px;
        color: rgba(255,255,255,0.85);
        margin-top: 2px;
    }}
    .jb-badge {{
        margin-left: auto;
        text-transform: uppercase;
        font-size: 13px;
        font-weight: 800;
        padding: 6px 12px;
        border-radius: 6px;
        color: white;
        background: {TEAL};
        border: 2px solid white;
        white-space: nowrap;
    }}
    .jb-badge.manager {{
        background: {GOLD};
        color: {INK};
        border: none;
    }}

    /* Strip */
    .jb-strip {{
        background: {TEAL};
        color: white;
        font-size: 14px;
        font-weight: 700;
        text-transform: uppercase;
        padding: 8px 16px;
        border-radius: 6px;
        margin-top: 8px;
        margin-bottom: 24px;
        display: flex;
        gap: 12px;
        align-items: center;
    }}
    .jb-strip-dot {{
        color: {GOLD};
        font-size: 18px;
        line-height: 1;
    }}

    /* Welcome / empty state */
    .jb-welcome h1 {{
        font-size: 36px;
        font-weight: 800;
        text-transform: uppercase;
        color: {INK};
        margin-bottom: 4px;
    }}
    .jb-welcome p {{
        font-size: 17px;
        color: {MUTED};
        margin-bottom: 24px;
    }}

    /* Tiles */
    div.stButton > button {{
        min-height: 112px !important;
        background: white !important;
        border: 2px solid {LINE} !important;
        border-top: 6px solid {TEAL} !important;
        border-radius: 8px !important;
        text-align: left !important;
        font-size: 16px !important;
        padding: 14px 16px !important;
        transition: border-color 0.15s, transform 0.15s;
    }}
    div.stButton > button:hover {{
        border-color: {TEAL} !important;
        border-top-color: {TEAL} !important;
        transform: translateY(-2px);
    }}

    /* Chat messages */
    [data-testid="stChatMessage"] {{
        font-size: 17px !important;
        line-height: 1.6 !important;
    }}
    [data-testid="stChatMessage"][data-chatmessage-role="user"] {{
        background: white !important;
        border: 2px solid {LINE} !important;
        border-radius: 8px !important;
    }}
    [data-testid="stChatMessage"][data-chatmessage-role="assistant"] {{
        background: white !important;
        border: 2px solid {LINE} !important;
        border-left: 6px solid {TEAL} !important;
        border-radius: 8px !important;
        padding: 20px !important;
    }}

    /* Source tags */
    .jb-tag {{
        display: inline-block;
        background: {GOLD};
        color: {INK};
        font-size: 14px;
        font-weight: 700;
        padding: 5px 12px 5px 16px;
        border-radius: 4px 999px 999px 4px;
        margin: 4px 4px 4px 0;
    }}
    .jb-meta {{
        font-size: 13px;
        color: {MUTED};
        text-transform: uppercase;
        font-weight: 600;
        margin-top: 10px;
    }}

    /* Chat input */
    [data-testid="stChatInput"] {{
        border: 2px solid {TEAL} !important;
        border-radius: 8px !important;
        overflow: hidden;
    }}
    [data-testid="stChatInput"] textarea {{
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
    }}
</style>
"""
    )


def header(role_label):
    svg = logo_svg()
    badge_class = "jb-badge manager" if role_label == "Store manager" else "jb-badge"
    st.html(
        f"""
<div class="jb-header">
    {svg}
    <div>
        <div class="jb-word">JayBee Store Assistant</div>
        <div class="jb-sub">Instant, cited answers from company policies and the Australian Consumer Law</div>
    </div>
    <span class="{badge_class}">{role_label}</span>
</div>
<div class="jb-strip">
    <span>Cited answers</span>
    <span class="jb-strip-dot">&bull;</span>
    <span>Current policies</span>
    <span class="jb-strip-dot">&bull;</span>
    <span>Role-based access</span>
</div>
"""
    )


def pretty_title(file_name):
    name = file_name.rsplit(".", 1)[0]
    words = name.replace("_", " ").replace("-", " ")
    parts = []
    for w in words.split():
        lower = w.lower()
        if lower == "jaybee":
            parts.append("JayBee")
        elif lower == "hifi":
            parts.append("HiFi")
        else:
            parts.append(w.capitalize())
    return " ".join(parts)


add_style()

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.logo(str(_HERE / "assets" / "logo.svg"), size="large")
    st.html(
        '<div style="font-size:18px;font-weight:800;color:white;margin-top:8px;">JAYBEE HIFI</div>'
        '<div style="font-size:14px;color:rgba(255,255,255,0.85);">Store Assistant &middot; Staff only</div>'
    )
    st.divider()
    st.markdown("#### SETTINGS")
    role_display = st.radio("Signed in as", ["Team member", "Store manager"])
    current_only = st.toggle("Current policies only", value=True)
    st.divider()
    st.markdown("#### THIS SESSION")
    q_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
    t_total = sum(m.get("tokens", 0) for m in st.session_state.messages if m["role"] == "assistant")
    mc1, mc2 = st.columns(2)
    mc1.metric("Questions", q_count)
    mc2.metric("Tokens", t_total)
    if st.button("New conversation", icon=":material/add:", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.caption("Fictional company. General information only, not legal advice.")

role_key = "store_manager" if role_display == "Store manager" else "team_member"
header(role_display)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=":material/person:" if msg["role"] == "user" else ":material/support_agent:"):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            content = msg["content"]
            if "can't find" in content.lower():
                st.info(content, icon=":material/info:")
            elif "blocked by the content safety filter" in content.lower():
                st.warning(content, icon=":material/shield:")
            else:
                st.markdown(content)
            sources = msg.get("sources", [])
            if sources:
                st.html(
                    '<div style="font-size:13px;font-weight:800;color:#5B6472;text-transform:uppercase;margin-top:12px;margin-bottom:4px;">SOURCES</div>'
                )
                pills = ""
                for i, src in enumerate(sources, 1):
                    pills += f'<span class="jb-tag">[{i}] {pretty_title(src)}</span>'
                st.html(pills)
            asked = msg.get("asked_as", "team_member")
            secs = msg.get("seconds", 0)
            toks = msg.get("tokens", 0)
            role_label_meta = "Store manager" if asked == "store_manager" else "Team member"
            st.html(
                f'<div class="jb-meta">{role_label_meta} &middot; {secs:.1f} s &middot; {toks} tokens</div>'
            )

question = None
pending = st.session_state.pop("pending", None)
chat_input = st.chat_input("Ask about returns, faults, warranties or price match...")

if pending:
    question = pending
elif chat_input:
    question = chat_input

if question and not any(m["role"] == "user" and m["content"] == question for m in st.session_state.messages[-1:]):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.spinner("Searching JayBee HiFi documents..."):
        t0 = time.perf_counter()
        result = answer(question, role=role_key, current_only=current_only)
        elapsed = time.perf_counter() - t0
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["answer"],
            "sources": result["sources"],
            "asked_as": role_key,
            "seconds": round(elapsed, 2),
            "tokens": result["tokens"],
        }
    )
    st.rerun()

if not st.session_state.messages:
    st.html(
        '<div class="jb-welcome"><h1>G\'day! What do you need?</h1><p>Tap a common question or type your own.</p></div>'
    )
    cols = st.columns(4, gap="small")
    for i, (tag, title, q) in enumerate(TILES):
        icon = TILE_ICONS[i]
        label = f"**{icon} {tag}**  \n**{title}**  \n{q}"
        with cols[i]:
            if st.button(label, key=f"tile_{i}", use_container_width=True):
                st.session_state.pending = q
                st.rerun()
