import os
import sys

# Ensure FFmpeg is in the system path for pydub, whisper, and yt-dlp
FFMPEG_BIN_PATH = r"C:\Users\HARSH\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin"
if FFMPEG_BIN_PATH not in os.environ["PATH"]:
    os.environ["PATH"] += os.pathsep + FFMPEG_BIN_PATH

import streamlit as st
import time
import uuid
from dotenv import load_dotenv
from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarize import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_question, load_rag_chain
from core.db_manager import DatabaseManager

load_dotenv()
db_mgr = DatabaseManager()

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Video Assistant",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>

/* ---------------- ROOT ---------------- */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

:root{
    --bg:#09090b;
    --bg-secondary:#111827;
    --surface:rgba(255,255,255,0.05);
    --surface-hover:rgba(255,255,255,0.08);

    --border:rgba(255,255,255,0.08);

    --primary:#3b82f6;
    --primary-light:#60a5fa;

    --success:#22c55e;
    --warning:#f59e0b;
    --danger:#ef4444;

    --text:#f8fafc;
    --muted:#94a3b8;
}

/* ---------------- APP ---------------- */

html,
body,
[class*="css"]{
    font-family:'Inter',sans-serif;
}

.stApp{
    background:
    radial-gradient(circle at top left,#172554 0%,transparent 35%),
    radial-gradient(circle at top right,#1e1b4b 0%,transparent 35%),
    linear-gradient(180deg,#09090b 0%,#111827 100%);
    color:var(--text);
}

/* ---------------- CONTAINER ---------------- */

.main .block-container{
    max-width:1400px;
    padding-top:2rem;
    padding-bottom:2rem;
}

/* ---------------- SIDEBAR ---------------- */

[data-testid="stSidebar"]{
    background:rgba(17,24,39,0.85);
    backdrop-filter:blur(24px);
    border-right:1px solid var(--border);
}

[data-testid="stSidebar"] *{
    color:white;
}

/* ---------------- HEADINGS ---------------- */

h1{
    font-size:3rem !important;
    font-weight:800 !important;
    letter-spacing:-1px;
}

h2,h3,h4{
    font-weight:700 !important;
}

.hero-title{
    font-size:4rem;
    font-weight:900;
    line-height:1;
    background:linear-gradient(
        90deg,
        #ffffff,
        #60a5fa,
        #38bdf8
    );
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;
}

.hero-sub{
    color:var(--muted);
    font-size:1rem;
    margin-top:10px;
}

/* ---------------- GLASS CARD ---------------- */

.card{
    background:var(--surface);
    backdrop-filter:blur(20px);
    border:1px solid var(--border);
    border-radius:24px;

    padding:24px;

    margin-bottom:20px;

    transition:0.25s ease;
}

.card:hover{
    transform:translateY(-2px);
    background:var(--surface-hover);
}

.card-title{
    font-size:0.8rem;
    text-transform:uppercase;
    letter-spacing:2px;
    color:var(--muted);
    margin-bottom:15px;
}

.card-content{
    color:white;
    line-height:1.8;
}

/* ---------------- BADGES ---------------- */

.badge{
    display:inline-flex;
    align-items:center;
    gap:6px;

    padding:8px 14px;

    border-radius:999px;

    font-size:12px;
    font-weight:600;
}

.badge-purple{
    background:rgba(59,130,246,.15);
    color:#93c5fd;
    border:1px solid rgba(59,130,246,.2);
}

.badge-cyan{
    background:rgba(6,182,212,.15);
    color:#67e8f9;
    border:1px solid rgba(6,182,212,.2);
}

.badge-green{
    background:rgba(34,197,94,.15);
    color:#86efac;
    border:1px solid rgba(34,197,94,.2);
}

/* ---------------- INPUTS ---------------- */

.stTextInput input{
    background: #ffffff !important;
    border: 1px solid rgba(255,255,255,.15) !important;
    border-radius: 16px !important;
    color: #000000 !important;
    padding: 14px !important;
}

.stTextInput input:focus{
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 1px #3b82f6 !important;
}

.stSelectbox div[data-baseweb="select"]{
    background: #ffffff !important;
    color: #000000 !important;
    border-radius: 16px !important;
    border: 1px solid rgba(255,255,255,.15) !important;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #000000 !important;
}

/* ---------------- BUTTONS ---------------- */

.stButton button{

    width:100%;

    border:none !important;

    border-radius:14px !important;

    background:
    linear-gradient(
    135deg,
    #2563eb,
    #3b82f6
    ) !important;

    color:white !important;

    font-weight:700 !important;

    padding:14px 20px !important;

    transition:0.2s;
}

.stButton button:hover{
    transform:translateY(-2px);
    box-shadow:0 15px 30px rgba(59,130,246,.3);
}

/* ---------------- METRIC CARDS ---------------- */

.metric-card{

    background:rgba(255,255,255,.04);

    border:1px solid rgba(255,255,255,.08);

    border-radius:22px;

    padding:20px;

    text-align:center;
}

.metric-number{
    font-size:2rem;
    font-weight:800;
    color:white;
}

.metric-label{
    color:var(--muted);
}

/* ---------------- STATUS ---------------- */

.status-bar{
    background:rgba(255,255,255,.05);
    border:1px solid rgba(255,255,255,.06);

    border-radius:14px;

    padding:12px 16px;

    margin-bottom:8px;
}

.status-dot{
    width:10px;
    height:10px;
    border-radius:50%;
    display:inline-block;
    margin-right:10px;
}

.dot-active{
    background:#60a5fa;
    box-shadow:0 0 10px #60a5fa;
}

.dot-done{
    background:#22c55e;
}

.dot-pending{
    background:#64748b;
}

/* ---------------- CHAT ---------------- */

.chat-container{

    background:rgba(255,255,255,.03);

    border:1px solid rgba(255,255,255,.06);

    border-radius:24px;

    padding:20px;

    max-height:500px;

    overflow-y:auto;
}

.chat-bubble{

    padding:14px 18px;

    border-radius:18px;

    margin-bottom:12px;
}

.user-bubble{

    background:#2563eb;

    color:white;

    margin-left:auto;

    width:fit-content;
}

.bot-bubble{

    background:rgba(255,255,255,.06);

    color:white;

    width:fit-content;
}

/* ---------------- TRANSCRIPT ---------------- */

.transcript-box{

    background:rgba(255,255,255,.04);

    border:1px solid rgba(255,255,255,.08);

    border-radius:20px;

    padding:20px;

    max-height:500px;

    overflow-y:auto;

    line-height:1.8;
}

/* ---------------- TABS ---------------- */

.stTabs [data-baseweb="tab"]{

    background:rgba(255,255,255,.04);

    border-radius:12px;

    margin-right:8px;

    color:white;
}

.stTabs [aria-selected="true"]{
    background:#2563eb !important;
}

/* ---------------- SCROLLBAR ---------------- */

::-webkit-scrollbar{
    width:6px;
}

::-webkit-scrollbar-thumb{
    background:#334155;
    border-radius:999px;
}

/* ---------------- PROGRESS ---------------- */

.stProgress > div > div > div{
    background:#3b82f6 !important;
}

</style>
""", unsafe_allow_html=True)

# ─── Session State Init ──────────────────────────────────────────────────────────
for key, default in {
    "result": None,
    "chat_history": [],
    "processing": False,
    "pipeline_done": False,
    "pipeline_steps": {},
    "meeting_id": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ─── Helpers ────────────────────────────────────────────────────────────────────
def step_status(steps: dict, key: str) -> str:
    s = steps.get(key, "pending")
    if s == "active":  return "dot-active"
    if s == "done":    return "dot-done"
    return "dot-pending"

def render_step_bar(label: str, key: str, icon: str):
    css = step_status(st.session_state.pipeline_steps, key)
    st.markdown(f"""
    <div class="status-bar">
        <div class="status-dot {css}"></div>
        <span>{icon} {label}</span>
    </div>""", unsafe_allow_html=True)

# ─── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div style="font-size:0.9rem;font-weight:700;color:white;margin-bottom:0.5rem">📥 Input Source</div>', unsafe_allow_html=True)
    input_type = st.radio("Choose Input Type", ["YouTube URL", "File Upload"], label_visibility="collapsed")
    
    source = ""
    if input_type == "YouTube URL":
        source = st.text_input("YouTube URL", placeholder="https://youtube.com/watch?v=...")
    else:
        uploaded_file = st.file_uploader("Upload Audio or Video", type=["mp3", "wav", "mp4", "m4a", "mov"])
        if uploaded_file is not None:
            os.makedirs("downloads", exist_ok=True)
            source = os.path.join("downloads", uploaded_file.name)
            with open(source, "wb") as f:
                f.write(uploaded_file.getbuffer())

    language = st.selectbox("Language", ["english", "hinglish"], index=0)

    run_btn = st.button("⚡  Analyse", use_container_width=True)

    # --- Past Meetings History ---
    st.markdown("---")
    st.markdown('<div style="font-size:0.9rem;font-weight:700;color:white;margin-bottom:0.5rem">📂 Past Meetings</div>', unsafe_allow_html=True)
    past_meetings = db_mgr.get_past_meetings()
    if past_meetings:
        for m in past_meetings:
            if st.button(f"🎬 {m['title'][:32]}...", key=f"hist_{m['id']}", use_container_width=True, type="secondary"):
                loaded = db_mgr.get_meeting_by_id(m['id'])
                if loaded:
                    st.session_state.meeting_id = m['id']
                    st.session_state.result = {
                        "title": loaded["title"],
                        "transcript": loaded["transcript"],
                        "summary": loaded["summary"],
                        "action_items": loaded["action_items"],
                        "key_decisions": loaded["key_decisions"],
                        "open_questions": loaded["open_questions"],
                        "rag_chain": load_rag_chain(m['id'])
                    }
                    st.session_state.pipeline_done = True
                    st.session_state.pipeline_steps = {k: "done" for k in ["audio","transcript","title","summary","extract","rag"]}
                    st.session_state.chat_history = []
                    st.rerun()
    else:
        st.markdown('<div style="font-size:0.8rem;color:gray">No past meetings found.</div>', unsafe_allow_html=True)

    if st.session_state.pipeline_done:
        st.markdown("---")
        st.markdown('<span class="badge badge-green">Pipeline Status</span>', unsafe_allow_html=True)
        if not st.session_state.pipeline_steps:
            st.session_state.pipeline_steps = {k: "done" for k in ["audio","transcript","title","summary","extract","rag"]}
        for step, icon, label in [
            ("audio",      "🔊", "Audio Processing"),
            ("transcript", "📝", "Transcription"),
            ("title",      "🏷️", "Title Generation"),
            ("summary",    "📋", "Summarisation"),
            ("extract",    "🔍", "Extraction"),
            ("rag",        "🧠", "RAG Engine"),
        ]:
            render_step_bar(label, step, icon)

# ─── Main Area ──────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">AI Video Assistant</div>', unsafe_allow_html=True)
st.markdown("---")

# ── Run Pipeline ────────────────────────────────────────────────────────────────
if run_btn:
    source_clean = source.strip().strip('"\'')
    if not source_clean:
        st.error("Please enter a YouTube URL or upload a file.")
    else:
        source = source_clean
        st.session_state.pipeline_done = False
        st.session_state.result = None
        st.session_state.chat_history = []
        st.session_state.pipeline_steps = {}

        progress_placeholder = st.empty()

        def update_step(key, state):
            st.session_state.pipeline_steps[key] = state

        try:
            with progress_placeholder.container():
                st.info("⚙️ Pipeline running — see sidebar for live status…")

            meeting_id = str(uuid.uuid4())
            st.session_state.meeting_id = meeting_id

            update_step("audio", "active")
            chunks = process_input(source)
            update_step("audio", "done")

            update_step("transcript", "active")
            transcript = transcribe_all(chunks, language)
            update_step("transcript", "done")

            update_step("title", "active")
            title = generate_title(transcript)
            update_step("title", "done")

            update_step("summary", "active")
            summary = summarize(transcript)
            update_step("summary", "done")

            update_step("extract", "active")
            action_items  = extract_action_items(transcript)
            decisions     = extract_key_decisions(transcript)
            questions     = extract_questions(transcript)
            update_step("extract", "done")

            update_step("rag", "active")
            rag_chain = build_rag_chain(transcript, meeting_id)
            update_step("rag", "done")

            # Save meeting record to database
            db_mgr.save_meeting(
                meeting_id=meeting_id,
                title=title,
                source=source,
                language=language,
                summary=summary,
                action_items=action_items,
                decisions=decisions,
                questions=questions,
                transcript=transcript
            )

            st.session_state.result = {
                "title": title,
                "transcript": transcript,
                "summary": summary,
                "action_items": action_items,
                "key_decisions": decisions,
                "open_questions": questions,
                "rag_chain": rag_chain,
            }
            st.session_state.pipeline_done = True
            progress_placeholder.success("✅ Analysis complete!")
            time.sleep(0.5)
            progress_placeholder.empty()
            st.rerun()

        except Exception as e:
            for k in ["audio","transcript","title","summary","extract","rag"]:
                if st.session_state.pipeline_steps.get(k) == "active":
                    st.session_state.pipeline_steps[k] = "pending"
            progress_placeholder.error(f"❌ Error: {e}")

# ── Results ──────────────────────────────────────────────────────────────────────
if st.session_state.result:
    r = st.session_state.result

    # Title banner
    st.markdown(f"""
    <div class="card">
        <div class="card-title">📌 Session Title</div>
        <div style="font-family:'Syne',sans-serif;font-size:1.4rem;font-weight:700;color:var(--text)">
            {r['title']}
        </div>
    </div>""", unsafe_allow_html=True)

    # Top row: summary + transcript
    col1, col2 = st.columns([3, 2], gap="medium")

    with col1:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">📋 Summary</div>
            <div class="card-content">{r['summary']}</div>
        </div>""", unsafe_allow_html=True)

    with col2:
        with st.expander("📝 Full Transcript", expanded=False):
            st.markdown(f'<div class="transcript-box">{r["transcript"]}</div>', unsafe_allow_html=True)

    # Second row: action items | decisions | questions
    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">✅ Action Items</div>
            <div class="card-content">{r['action_items']}</div>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">🔑 Key Decisions</div>
            <div class="card-content">{r['key_decisions']}</div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">❓ Open Questions</div>
            <div class="card-content">{r['open_questions']}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── RAG Chat ──────────────────────────────────────────────────────────────
    st.markdown('<div style="font-family:\'Syne\',sans-serif;font-size:1.2rem;font-weight:700;margin-bottom:1rem">💬 Chat with your Meeting</div>', unsafe_allow_html=True)

    # Chat history display
    if st.session_state.chat_history:
        chat_html = '<div class="chat-container">'
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                chat_html += f"""
                <div class="chat-msg" style="align-items:flex-end">
                    <span class="chat-label user-label">You</span>
                    <div class="chat-bubble user-bubble">{msg['content']}</div>
                </div>"""
            else:
                chat_html += f"""
                <div class="chat-msg" style="align-items:flex-start">
                    <span class="chat-label bot-label">🤖 Assistant</span>
                    <div class="chat-bubble bot-bubble">{msg['content']}</div>
                </div>"""
        chat_html += '</div>'
        st.markdown(chat_html, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card" style="text-align:center;padding:2rem">
            <div style="font-size:2rem;margin-bottom:0.5rem">💬</div>
            <div style="color:var(--text-muted);font-size:0.85rem">Ask anything about your meeting transcript</div>
        </div>""", unsafe_allow_html=True)

    # Chat input
    chat_col1, chat_col2 = st.columns([5, 1], gap="small")
    with chat_col1:
        user_input = st.text_input("Your question", placeholder="What were the main decisions made?", label_visibility="collapsed")
    with chat_col2:
        send_btn = st.button("Send →", use_container_width=True)

    if send_btn and user_input.strip():
        with st.spinner("Thinking…"):
            answer = ask_question(r["rag_chain"], user_input.strip())
        st.session_state.chat_history.append({"role": "user",      "content": user_input.strip()})
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat", type="secondary"):
            st.session_state.chat_history = []
            st.rerun()

else:
    # Empty state
    st.markdown("""
    <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding:5rem 2rem;text-align:center">
        <div style="font-size:4rem;margin-bottom:1rem">🎬</div>
        <div style="font-family:'Syne',sans-serif;font-size:1.5rem;font-weight:700;color:var(--text);margin-bottom:0.5rem">
            Ready to Analyse
        </div>
        <div style="color:var(--text-muted);font-size:0.85rem;max-width:380px;line-height:1.7">
            Enter a YouTube URL or local file path in the sidebar and click <strong>Analyse</strong>.
        </div>
    </div>""", unsafe_allow_html=True)