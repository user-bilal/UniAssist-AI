"""UniAssist AI - Streamlit frontend. All answers come from n8n."""
import os
import uuid
from html import escape
import streamlit as st
from dotenv import load_dotenv
from client import BackendError, ask

load_dotenv()
st.set_page_config(page_title="UniAssist AI", page_icon=":material/school:", layout="wide",
                   initial_sidebar_state="auto")

def setting(name: str) -> str:
    try:
        return st.secrets[name]
    except (KeyError, FileNotFoundError):
        return os.getenv(name, "")

# (key, question, material icon, icon colour, icon background)
CARDS = [
    ("programs", "What programs does the university offer?", "school", "#2f5fd0", "#e3ebfd"),
    ("admission", "What are the admission requirements?", "task", "#1d78c9", "#e0f1fd"),
    ("scholar", "Tell me about scholarships.", "workspace_premium", "#d89409", "#fdf1d3"),
    ("semester", "Explain the semester system.", "calendar_clock", "#d5453b", "#fde5e3"),
    ("attendance", "What are the attendance policies?", "assignment_turned_in", "#16925a", "#dcf5e8"),
    ("facilities", "What facilities are available?", "apartment", "#8a46c9", "#f1e4fc"),
]
NAV = [
    ("nav_programs", "Explore Programs", "school", "What programs does the university offer?"),
    ("nav_fees", "Admissions & Fees", "description", "What are the admission requirements and fees?"),
    ("nav_campus", "Campus Facilities", "business_center", "What facilities are available?"),
    ("nav_policy", "Policies & Guidelines", "book", "What are the academic policies?"),
]

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html,body,.stApp,.stApp p,.stApp button,.stApp textarea{font-family:Inter,system-ui,sans-serif}
.stApp{background:#f8f9fb;color:#1b2333}
header[data-testid="stHeader"]{background:#fbfcfd;border-bottom:1px solid #e6e8ee}
#MainMenu~div [data-testid="stDecoration"],footer{display:none}
.topbar{position:fixed;top:0;height:3.75rem;display:flex;align-items:center;z-index:999991;
 gap:.45rem;font-size:14px;color:#596173;pointer-events:none;margin-left:-2rem}
.topbar b{font-size:16px;color:#111a2e}
[data-testid="stMainBlockContainer"]{max-width:864px;padding:5.4rem 2rem 8rem}

[data-testid="stSidebar"]{background:#0f1a30;min-width:250px;max-width:250px}
[data-testid="stSidebar"] *{color:#e7ebf5}
.brand{display:flex;gap:.7rem;align-items:center;padding-bottom:1rem;border-bottom:1px solid #26324c}
.brand b{display:block;font-size:18px}
.brand span{font-size:11px;padding:2px 8px;border-radius:99px;background:#1d2942;border:1px solid #34415e}
[data-testid="stSidebar"] .stButton button{justify-content:flex-start;background:transparent;
 border:1px solid transparent;border-radius:8px;min-height:2.4rem;transition:background .15s}
[data-testid="stSidebar"] .stButton button>div{justify-content:flex-start}
[data-testid="stSidebar"] .stButton button:hover,.st-key-new_chat button{background:#1f2a44!important}
[data-testid="stSidebar"] [data-testid="stExpander"] details{border:0;background:transparent}
[data-testid="stSidebar"] summary{background:transparent!important}
.hist{border-left:1px solid #34415e;padding-left:1rem;font-size:13px}
.hist div{color:#9aa5bd;padding:.25rem 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.status{display:flex;justify-content:space-between;align-items:center;font-size:14px;
 border-top:1px solid #26324c;padding-top:1rem;margin-top:3rem}
.status i{width:9px;height:9px;border-radius:50%;box-shadow:0 0 8px currentColor}
.st-key-clear button{background:#1a2540!important;border-color:#3a4766!important}
.st-key-clear button,.st-key-clear button>div{justify-content:center!important}
.demo{font-size:11.5px;line-height:1.5;border:1px solid #6b5720;background:#2a2617;
 border-radius:8px;padding:.6rem .75rem}
[data-testid="stSidebar"] .demo{color:#f3cf6b}

.hero{text-align:center;padding:2.7rem 1rem;border-radius:14px;margin-bottom:1.2rem;
 box-shadow:0 8px 22px rgba(20,30,70,.18);
 background:radial-gradient(circle at 12% 95%,#59407d 0,transparent 42%),
 linear-gradient(110deg,#242d60,#17255a 50%,#1d3478)}
.hero h1{color:#fff;font-size:42px;font-weight:700;margin:0;padding:0;line-height:1.2}
.hero p{color:#cfd7f2;margin:.6rem 0 0;font-size:16px}
.spark{width:34px;height:34px;fill:#b79cff;vertical-align:middle;animation:glow 2.4s ease-in-out infinite}
@keyframes glow{50%{opacity:.55;transform:scale(.88)}}
@media(prefers-reduced-motion:reduce){.spark{animation:none}}
.welcome{font-size:16px;margin:.4rem 0}

[class*="st-key-card_"] button{justify-content:flex-start;text-align:left;background:#fff;
 border:1px solid #e3e6ed;border-radius:12px;min-height:4.3rem;padding:.7rem 1rem;
 box-shadow:0 2px 6px rgba(20,30,60,.06);transition:border-color .15s,box-shadow .15s}
[class*="st-key-card_"] button:hover{border-color:#8ea8ee;color:#1b2333;
 box-shadow:0 6px 16px rgba(35,70,160,.13)}
[class*="st-key-card_"] button>div{width:100%;justify-content:flex-start;gap:.75rem}
[class*="st-key-card_"] button>div::after{content:"›";margin-left:auto;font-size:22px;color:#737b8c}
[class*="st-key-card_"] button :has([data-testid="stMarkdownContainer"]){display:flex;
 align-items:center;justify-content:flex-start;gap:.75rem;width:100%;height:auto;overflow:visible}
[class*="st-key-card_"] button span:has(>[data-testid="stIconMaterial"]:only-child){flex:0 0 40px!important;
 width:40px!important;height:40px!important;margin:0!important;overflow:visible}
[class*="st-key-card_"] [data-testid="stMarkdownContainer"]{display:block!important;flex:1 1 auto;
 min-width:0;width:auto!important}
[class*="st-key-card_"] [data-testid="stMarkdownContainer"] p{display:block;color:#1b2333;
 font-size:15px;line-height:1.4;white-space:normal;text-align:left;margin:0}
[class*="st-key-card_"] [data-testid="stIconMaterial"]{box-sizing:border-box;flex:0 0 40px!important;
 width:40px!important;min-width:40px!important;height:40px!important;margin:0!important;padding:0!important;
 font-size:23px!important;line-height:40px!important;text-align:center;overflow:hidden;
 display:flex;align-items:center;justify-content:center;border-radius:10px}

[data-testid="stChatMessage"]{background:#fff;border:1px solid #e3e6ed;border-radius:12px;padding:1rem}
[data-testid="stBottom"]>div{background:#f8f9fb}
[data-testid="stBottomBlockContainer"]{max-width:864px;padding:0 2rem 2.4rem}
[data-testid="stChatInput"]>div{background:#fff;border:1px solid #dfe3ea;border-radius:14px;
 box-shadow:0 5px 18px rgba(20,30,60,.09);padding:.35rem}
[data-testid="stChatInput"] div{background-color:transparent;border-color:transparent}
[data-testid="stChatInput"] textarea{color:#1b2333;caret-color:#1b2333}
[data-testid="stChatInputSubmitButton"]{background:#2f63d8!important;color:#fff!important;border-radius:8px}
[data-testid="stBottomBlockContainer"]::after{content:"Powered by UniAssist AI • Answers come from the university knowledge base.";
 position:absolute;left:0;right:0;bottom:.7rem;text-align:center;font-size:11px;color:#737b8c}
@media(max-width:640px){
 .topbar{display:none}
 [data-testid="stMainBlockContainer"]{padding:4.5rem 1rem 8rem}
 [data-testid="stBottomBlockContainer"]{padding:0 1rem 2.4rem}
 .hero{padding:1.7rem .8rem}.hero h1{font-size:30px}.hero p{font-size:14px}
}
"""
CSS += "".join(
    f'.st-key-card_{k} [data-testid="stIconMaterial"]{{color:{c};background:{bg}}}'
    for k, _, _, c, bg in CARDS)
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

state = st.session_state
state.setdefault("sid", str(uuid.uuid4()))
state.setdefault("messages", [])
state.setdefault("status", "Not checked yet")

def clear_chat() -> None:
    state.messages, state.sid = [], str(uuid.uuid4())

picked = None
with st.sidebar:
    st.markdown('<div class="brand"><svg width="36" height="40" viewBox="0 0 36 40" fill="none" '
                'stroke="#6f8cff" stroke-width="2"><path d="M18 2l15 5v13c0 9-7 15-15 18C10 35 3 29 3 20V7z"/>'
                '<path d="M8 17l10-5 10 5-10 5zM12 20v6q6 4 12 0v-6"/></svg>'
                '<div><b>UniAssist AI</b><span>University Assistant</span></div></div>',
                unsafe_allow_html=True)
    st.button("New Chat", key="new_chat", icon=":material/chat_bubble:",
              on_click=clear_chat, use_container_width=True)
    history_box = st.empty()
    for key, label, icon, q in NAV:
        if st.button(label, key=key, icon=f":material/{icon}:", use_container_width=True):
            picked = q
    status_box = st.empty()
    st.button("Clear conversation", key="clear", icon=":material/delete:",
              on_click=clear_chat, use_container_width=True)
    st.markdown('<div class="demo"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#f3cf6b" stroke-width="2" style="vertical-align:-2px;margin-right:5px"><circle cx="12" cy="12" r="10"/><path d="M12 11v6M12 7v1"/></svg>Demonstration data. Not officially verified by '
                'Superior University.</div>', unsafe_allow_html=True)

st.markdown('<div class="topbar"><b>UniAssist AI</b> Superior University Assistant</div>'
            '<div class="hero"><h1>UniAssist AI <svg class="spark" viewBox="0 0 24 24" aria-hidden="true"><path d="M10 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 2l1 3 3 1-3 1-1 3-1-3-3-1 3-1z"/></svg></h1><p>Your Smart University Information '
            'Assistant • How can I help you today?</p></div>'
            '<div class="welcome">Welcome. Choose a question or type your own.</div>',
            unsafe_allow_html=True)

def show(m: dict) -> None:
    icon = "person" if m["role"] == "user" else "school"
    with st.chat_message(m["role"], avatar=f":material/{icon}:"):
        st.markdown(m["content"])
        if m.get("sources"):
            st.caption("Sources: " + ", ".join(s["filename"] for s in m["sources"]))

cols = st.columns(2)
for i, (key, q, icon, _, _) in enumerate(CARDS):
    if cols[i % 2].button(q, key=f"card_{key}", icon=f":material/{icon}:", use_container_width=True):
        picked = q

for m in state.messages:
    show(m)
typed = st.chat_input("Ask about admissions, programs, fees, policies, facilities...", max_chars=1000)
question = (typed or picked or "").strip()
if question:
    user = {"role": "user", "content": question}
    show(user)
    history = [{"role": m["role"], "content": m["content"]} for m in state.messages]
    try:
        with st.spinner("Searching the knowledge base..."):
            data = ask(setting("N8N_CHAT_WEBHOOK_URL"), setting("N8N_WEBHOOK_SECRET"),
                       state.sid, question, history)
        reply = {"role": "assistant", "content": data["answer"], "sources": data.get("sources", [])}
        show(reply)
        state.messages += [user, reply]
        state.status = "Connected"
    except BackendError as e:
        state.status = "Last request failed"
        st.error(str(e))

with history_box.container():
    with st.expander("Chat History", icon=":material/history:"):
        asked = [m["content"] for m in state.messages if m["role"] == "user"]
        items = "".join(f"<div>{escape(q)}</div>" for q in reversed(asked[-5:]))
        st.markdown(f'<div class="hist">{items or "<div>No questions yet</div>"}</div>',
                    unsafe_allow_html=True)
colour = {"Connected": "#2fd27a", "Last request failed": "#ff6b6b"}.get(state.status, "#8d96ab")
status_box.markdown(f'<div class="status">Backend: {state.status}'
                    f'<i style="background:{colour};color:{colour}"></i></div>', unsafe_allow_html=True)
