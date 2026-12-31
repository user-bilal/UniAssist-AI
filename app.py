"""UniAssist AI - Streamlit frontend. All answers come from n8n."""
import os
import uuid
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

import streamlit as st
from dotenv import load_dotenv

from client import BackendError, ask

load_dotenv()
st.set_page_config(page_title="UniAssist AI", page_icon=":material/school:", layout="wide",
                   initial_sidebar_state="auto")

# (key, title, description, question, icon)
CARDS = [
    ("admission", "Admissions", "Eligibility and requirements", "What are the admission requirements?", "how_to_reg"),
    ("programs", "Academic programs", "Departments and degrees", "What programs does the university offer?", "school"),
    ("fees", "Fee structure", "Tuition and payments", "What is the fee structure?", "payments"),
    ("scholar", "Scholarships", "Criteria and support", "Tell me about scholarships.", "workspace_premium"),
    ("exams", "Examinations", "Exams and grading", "How does the examination system work?", "edit_calendar"),
    ("policy", "University policies", "Attendance and conduct", "What are the attendance policies?", "policy"),
]
TOPICS = [
    ("Explore programs", "What programs does the university offer?"),
    ("Admissions and fees", "What are the admission requirements and fees?"),
    ("Semester system", "Explain the semester system."),
    ("Campus facilities", "What facilities are available?"),
    ("Policies and guidelines", "What are the academic policies?"),
]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');
:root{--blue:#3157D5;--soft:#EEF3FF;--ink:#172033;--muted:#667085;--line:#E6EAF0;--side:#F8FAFC}
html,body,.stApp,.stApp p,.stApp li,.stApp button,.stApp input,.stApp textarea,.stApp h1,.stApp h2,.stApp h3{font-family:Inter,system-ui,sans-serif}
.stApp{background:#fff;color:var(--ink)}
header[data-testid="stHeader"]{background:#fff;border-bottom:1px solid var(--line)}
[data-testid="stDecoration"],footer{display:none}
[data-testid="stMainBlockContainer"]{max-width:816px;padding:5rem 1.5rem 9rem}
.topbar{position:fixed;top:0;left:50%;transform:translateX(-50%);height:3.75rem;line-height:3.75rem;z-index:999991;
 max-width:40vw;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;font-size:14px;font-weight:600;pointer-events:none}
button:focus-visible,summary:focus-visible,a:focus-visible{outline:2px solid var(--blue)!important;outline-offset:2px}
.stApp button{min-height:44px;border-radius:10px}

[data-testid="stSidebar"]{background:var(--side);border-right:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:10px;font-weight:600;font-size:16px;margin-bottom:.5rem}
.brand span{width:34px;height:34px;border-radius:9px;background:var(--blue);display:grid;place-items:center}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]{background:transparent;border-color:transparent;justify-content:flex-start}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]>div{justify-content:flex-start}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover{background:var(--soft);color:var(--blue)}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] p{overflow:hidden;white-space:nowrap;text-overflow:ellipsis;text-align:left}
.st-key-active_chat button{background:var(--soft)!important;font-weight:600}
.label{font-size:12px;color:var(--muted);margin-top:.5rem}

.welcome h1{font-size:clamp(25px,4vw,36px);line-height:1.2;letter-spacing:-.02em;font-weight:600;padding:0;margin:4vh 0 .6rem}
.welcome p{color:var(--muted);margin-bottom:1rem}
.st-key-cards{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.st-key-cards>div,.st-key-cards button{width:100%!important;height:100%}
.st-key-cards button{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px;justify-content:flex-start;align-items:flex-start}
.st-key-cards button:hover{border-color:var(--blue);background:#fff;color:var(--ink)}
.st-key-cards button *{justify-content:flex-start;align-items:flex-start;text-align:left;white-space:normal}
.st-key-cards button div,.st-key-cards button>span{flex-direction:column;gap:6px}
.st-key-cards button [data-testid="stIconMaterial"]{color:var(--blue);font-size:22px}
.st-key-cards button p{font-size:12px;line-height:1.45;color:var(--muted)}
.st-key-cards button p strong{display:block;font-size:14px;color:var(--ink)}

[data-testid="stChatMessage"]{background:transparent;padding:0;gap:.75rem;animation:in .2s ease-out}
[class*="st-key-msg_user"] [data-testid="stChatMessage"]{width:fit-content;max-width:85%;margin-left:auto;background:var(--soft);padding:10px 14px;border-radius:14px 14px 4px 14px}
[class*="st-key-msg_user"] [data-testid^="stChatMessageAvatar"]{display:none}
[data-testid="stChatMessageContent"]{min-width:0;overflow-wrap:anywhere;line-height:1.65}
[data-testid="stChatMessage"] h1{font-size:22px}[data-testid="stChatMessage"] h2{font-size:19px}[data-testid="stChatMessage"] h3{font-size:16px}
[data-testid="stChatMessage"] table{display:block;overflow-x:auto}
[data-testid="stChatMessage"] blockquote{background:#FFF7E6;border:1px solid #F7D9A0;border-radius:10px;padding:10px 14px;color:#7A4A00}
.meta{font-size:12px;color:var(--muted);margin-bottom:.5rem}
[class*="st-key-msg_user"] .meta{text-align:right}
@keyframes in{from{opacity:0;transform:translateY(4px)}}

[data-testid="stBottom"]>div{background:#fff}
[data-testid="stBottomBlockContainer"]{max-width:816px;padding:.5rem 1.5rem calc(2rem + env(safe-area-inset-bottom))}
[data-testid="stChatInput"]>div{background:#fff;border:1px solid #CDD5E2;border-radius:16px;box-shadow:0 4px 16px rgba(16,24,40,.06)}
[data-testid="stChatInput"]>div:focus-within{border-color:var(--blue);box-shadow:0 0 0 3px var(--soft)}
[data-testid="stChatInput"] textarea{font-size:16px}
[data-testid="stChatInputSubmitButton"]{background:var(--blue);color:#fff;min-width:40px;min-height:40px}
[data-testid="stChatInputSubmitButton"]:disabled{background:#98A2B3}
[data-testid="stBottomBlockContainer"]::after{content:"Demo data, not official. Confirm with the university.";position:absolute;left:0;right:0;bottom:calc(.55rem + env(safe-area-inset-bottom));text-align:center;font-size:12px;color:var(--muted)}

@media(max-width:640px){
 [data-testid="stMainBlockContainer"]{padding:4.5rem 1rem 9rem}
 [data-testid="stBottomBlockContainer"]{padding-left:.75rem;padding-right:.75rem}
 .st-key-cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
}
@media(max-width:340px){.st-key-cards{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def setting(name: str) -> str:
    try:
        return st.secrets[name]
    except (KeyError, FileNotFoundError):
        return os.getenv(name, "")


def now() -> str:
    return datetime.now(ZoneInfo("Asia/Karachi")).strftime("%I:%M %p").lstrip("0")


state = st.session_state
state.setdefault("chats", {})       # session id -> {"title", "messages"}
state.setdefault("sid", str(uuid.uuid4()))
state.setdefault("pending", None)
state.setdefault("failed", None)    # (session id, question, error text)
state.setdefault("nav_count", 0)    # changes when the mobile drawer should close


def current() -> dict:
    return state.chats.get(state.sid, {"title": "New conversation", "messages": []})


def open_chat(sid: str) -> None:
    state.sid, state.failed = sid, None
    state.nav_count += 1


def new_chat() -> None:
    open_chat(str(uuid.uuid4()))


def delete_chat() -> None:
    state.chats.pop(state.sid, None)
    new_chat()


def queue(question: str, from_sidebar: bool = False) -> None:
    state.pending = question
    if from_sidebar:
        state.nav_count += 1


with st.sidebar:
    st.markdown('<div class="brand"><span><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" '
                'stroke-width="1.8" aria-hidden="true"><path d="M2 9l10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5"/></svg>'
                '</span>UniAssist AI</div>', unsafe_allow_html=True)
    st.button("New chat", key="new_chat", type="primary", icon=":material/add:",
              on_click=new_chat, use_container_width=True)
    search = st.text_input("Search conversations", placeholder="Search conversations",
                           label_visibility="collapsed").strip().lower()
    st.markdown('<div class="label">Recent</div>', unsafe_allow_html=True)
    matches = [(sid, chat) for sid, chat in reversed(list(state.chats.items()))
               if not search or any(search in m["content"].lower() for m in chat["messages"])]
    if not matches:
        st.caption("No matching conversations." if search else "Your conversations will appear here.")
    for sid, chat in matches:
        key = "active_chat" if sid == state.sid else f"chat_{sid}"
        st.button(chat["title"], key=key, on_click=open_chat, args=(sid,), use_container_width=True)
    if state.sid in state.chats:
        with st.popover("Delete this conversation", icon=":material/delete:", use_container_width=True):
            st.write("This cannot be undone.")
            st.button("Delete", key="confirm_delete", on_click=delete_chat)
    with st.expander("Quick topics", icon=":material/explore:"):
        for i, (label, question) in enumerate(TOPICS):
            st.button(label, key=f"topic_{i}", on_click=queue, args=(question, True), use_container_width=True)
    with st.expander("Help and support", icon=":material/help:"):
        st.write("Ask one question at a time and name your program if it matters. "
                 "Conversations are kept only until you refresh or close this page.")

question = st.chat_input("Ask anything about Superior University...", max_chars=1000)
question = (question or state.pending or "").strip()
state.pending = None

title = state.chats.get(state.sid, {}).get("title") or (question[:40] if question else "UniAssist AI")
st.markdown(f'<div class="topbar">{escape(title)}</div>', unsafe_allow_html=True)


def show(m: dict, i: int) -> None:
    with st.container(key=f"msg_{m['role']}_{i}"):
        avatar = ":material/school:" if m["role"] == "assistant" else ":material/person:"
        with st.chat_message(m["role"], avatar=avatar):
            st.markdown(m["content"])
            if m.get("sources"):
                st.caption("Sources: " + ", ".join(s["filename"] for s in m["sources"]))
        st.markdown(f'<div class="meta">{m.get("time", "")}</div>', unsafe_allow_html=True)


messages = current()["messages"]
welcome = st.empty()
if not messages and not question and not state.failed:
    with welcome.container():
        st.markdown('<div class="welcome"><h1>Your university. Your questions. One AI assistant.</h1>'
                    '<p>Get answers about admissions, academics, fees, scholarships and university services.</p></div>',
                    unsafe_allow_html=True)
        with st.container(key="cards"):
            for key, name, desc, q, icon in CARDS:
                st.button(f"**{name}**  \n{desc}", key=f"card_{key}", icon=f":material/{icon}:",
                          on_click=queue, args=(q,), use_container_width=True)

for i, m in enumerate(messages):
    show(m, i)

# Close the drawer on phones after a sidebar choice.
if state.nav_count:
    script = f"""<script>/* {state.nav_count} */
    if (window.innerWidth <= 768) setTimeout(() => {{
      const s = document.querySelector('[data-testid="stSidebar"][data-collapsed="false"], [data-testid="stSidebar"][aria-expanded="true"]');
      const b = s && s.querySelector('[data-testid="stSidebarCollapseButton"] button');
      if (b) b.click();
    }}, 150);
    </script>"""
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError:  # older Streamlit: the drawer simply stays open
        pass

if question:
    sid = state.sid
    state.failed = None
    user = {"role": "user", "content": question, "time": now()}
    show(user, len(messages))
    history = [{"role": m["role"], "content": m["content"]} for m in messages]
    try:
        with st.spinner("Searching the knowledge base..."):
            data = ask(setting("N8N_CHAT_WEBHOOK_URL"), setting("N8N_WEBHOOK_SECRET"),
                       sid, question, history)
        reply = {"role": "assistant", "content": data["answer"],
                 "sources": data.get("sources", []), "time": now()}
        chat = state.chats.setdefault(sid, {"title": question[:40], "messages": []})
        chat["messages"] += [user, reply]
        st.rerun()  # refresh the sidebar list
    except BackendError as e:
        state.failed = (sid, question, str(e))

if state.failed and state.failed[0] == state.sid:
    if not question:
        show({"role": "user", "content": state.failed[1]}, len(messages))
    st.error(state.failed[2])
    st.button("Try again", key="retry", icon=":material/refresh:", on_click=queue, args=(state.failed[1],))
