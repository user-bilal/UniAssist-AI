"""UniAssist AI - Streamlit frontend. All answers come from n8n."""
import os
import uuid
import streamlit as st
from dotenv import load_dotenv
from client import BackendError, ask

load_dotenv()
st.set_page_config(page_title="UniAssist AI", page_icon="🎓")

def setting(name: str) -> str:
    try:
        return st.secrets[name]
    except (KeyError, FileNotFoundError):
        return os.getenv(name, "")

st.markdown("""<style>
.hero{background:#0b1f44;color:#fff;padding:1.4rem 1.6rem;border-radius:14px;border-bottom:5px solid #7cc4ff;margin-bottom:1rem}
.hero h1{color:#fff;margin:0;padding:0}.hero p{margin:.3rem 0 0;color:#d6ebff}
</style><div class="hero"><h1>UniAssist AI</h1><p>Your Smart University Information Assistant</p></div>""",
            unsafe_allow_html=True)

state = st.session_state
state.setdefault("sid", str(uuid.uuid4()))
state.setdefault("messages", [])
state.setdefault("status", "Not checked yet")

with st.sidebar:
    st.header("UniAssist AI")
    st.write("Ask about admissions, programs, fees, scholarships, policies, departments and facilities. Follow-up questions work.")
    st.warning("Demonstration data. Not officially verified by Superior University.")
    status_box = st.empty()
    if st.button("Clear conversation"):
        state.messages, state.sid = [], str(uuid.uuid4())

def show(m: dict) -> None:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            st.caption("Sources: " + ", ".join(s["filename"] for s in m["sources"]))

if not state.messages:
    st.write("Welcome. Choose a question or type your own.")
picked = None
cols = st.columns(2)
for i, q in enumerate(["What programs does the university offer?", "What are the admission requirements?",
                       "Tell me about scholarships.", "Explain the semester system.",
                       "What are the attendance policies?", "What facilities are available?"]):
    if cols[i % 2].button(q, use_container_width=True):
        picked = q

for m in state.messages:
    show(m)
question = (st.chat_input("Ask about the university", max_chars=1000) or picked or "").strip()
if question:
    user = {"role": "user", "content": question}
    show(user)
    history = [{"role": m["role"], "content": m["content"]} for m in state.messages]
    try:
        with st.spinner("Searching the knowledge base..."):
            data = ask(setting("N8N_CHAT_WEBHOOK_URL"), setting("N8N_WEBHOOK_SECRET"), state.sid, question, history)
        reply = {"role": "assistant", "content": data["answer"], "sources": data.get("sources", [])}
        show(reply)
        state.messages += [user, reply]
        state.status = "Connected"
    except BackendError as e:
        state.status = "Last request failed"
        st.error(str(e))
status_box.write(f"Backend: {state.status}")
