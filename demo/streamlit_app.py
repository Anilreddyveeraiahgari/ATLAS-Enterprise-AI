"""AXIOM AI — Public Document Intelligence Demo."""

import os
import sys
import uuid
from pathlib import Path
from types import SimpleNamespace

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
load_dotenv(ROOT / ".env")

os.environ["LLM_PROVIDER"] = "groq"
os.environ["RIUS_DISABLED"] = "true"
os.environ["RIUS_CAPTURE_CONTENT"] = "false"
os.environ["AXIOM_DATA_DIR"] = str(ROOT / "data" / "public_demo")
os.environ.setdefault("GROQ_MODEL", "openai/gpt-oss-120b")

st.set_page_config(
    page_title="AXIOM AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Shared palette from the original AXIOM workspace stylesheet.
# Streamlit selectors may need adjustment after future framework updates.
st.markdown("""
<style>
:root {
    --axiom-bg: #0f1115;
    --axiom-sidebar: #15181e;
    --axiom-surface: #1c2028;
    --axiom-border: #343943;
    --axiom-text: #f8f5ed;
    --axiom-muted: #a1a1aa;
    --axiom-amber: #f59e0b;
    --axiom-gold: #fbbf24;
}
.stApp { background: var(--axiom-bg); color: var(--axiom-text); }
[data-testid="stHeader"] { background: var(--axiom-bg); }
[data-testid="stSidebar"] {
    background: var(--axiom-sidebar);
    border-right: 1px solid var(--axiom-border);
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    background: var(--axiom-sidebar);
}
[data-testid="stMainBlockContainer"] {
    max-width: 1100px; padding-top: 2.6rem; padding-bottom: 2rem;
}
.axiom-brand {
    display: flex; align-items: center; gap: 13px;
    margin: 0 0 24px; padding-bottom: 20px;
    border-bottom: 1px solid var(--axiom-border);
}
.axiom-mark {
    display: grid; place-items: center; flex-shrink: 0;
    width: 48px; height: 48px; border-radius: 12px;
    color: #111214; background: linear-gradient(145deg,#fbbf24,#d97706);
    font-size: 32px; line-height: 1;
}
.axiom-brand-name {
    font-size: 23px; font-weight: 800; letter-spacing: .06em;
    color: var(--axiom-text); line-height: 1.15;
}
.axiom-brand-sub {
    color: var(--axiom-muted); letter-spacing: .14em; font-size: 11px;
}
.axiom-topbar {
    display:flex; flex-wrap:wrap; justify-content:space-between;
    align-items:center; gap:12px; border-bottom:1px solid var(--axiom-border);
    padding-bottom:16px; margin-bottom:22px;
    color:var(--axiom-muted); font-weight:700; font-size:12px;
    letter-spacing:.12em;
}
.axiom-topbar strong, .axiom-mode {color:var(--axiom-gold);}
.axiom-hero {
    text-align:center; padding:36px 10px 28px;
}
.axiom-hero-mark {
    display:grid; place-items:center; width:68px; height:68px;
    margin:0 auto 24px; border-radius:19px;
    background:rgba(245,158,11,.12); border:1px solid #51401f;
    color:var(--axiom-gold); font-size:43px;
}
.axiom-kicker {
    color:var(--axiom-amber); letter-spacing:.15em;
    font-size:12px; font-weight:800; margin-bottom:12px;
}
.axiom-hero h1 {
    font-size:clamp(1.65rem,3vw,2.45rem); line-height:1.2;
    color:var(--axiom-text); margin:0 0 12px;
}
.axiom-hero p {color:var(--axiom-muted); margin:0;}
[data-testid="stMetric"] {
    background:var(--axiom-surface); border:1px solid var(--axiom-border);
    border-radius:14px; padding:12px 15px;
}
[data-testid="stMetricValue"] {color:var(--axiom-gold); font-size:1.55rem;}
[data-testid="stButton"] button {
    background:var(--axiom-surface); border:1px solid #51401f;
    border-radius:11px; color:var(--axiom-gold); font-weight:600;
}
[data-testid="stButton"] button:hover {
    border-color:var(--axiom-amber); background:#30271a;
    color:var(--axiom-gold);
}
[data-testid="stButton"] button[kind="primary"] {
    background:var(--axiom-amber); border-color:var(--axiom-amber);
    color:#111214; font-weight:750;
}
[data-testid="stButton"] button[kind="primary"]:hover {
    background:var(--axiom-gold); color:#111214;
}
[data-testid="stFileUploaderDropzone"] {
    background:var(--axiom-bg); border:1px solid var(--axiom-border);
    border-radius:12px;
}
[data-testid="stChatMessage"] {
    background:var(--axiom-surface); border:1px solid var(--axiom-border);
    border-radius:14px; padding:14px;
}
[data-testid="stChatInput"] {
    border-radius:14px; border:1px solid #51401f;
}
[data-testid="stChatInput"] textarea { color:var(--axiom-text); }
[data-testid="stChatInputSubmitButton"]:not(:disabled) {
    color:#111214; background:var(--axiom-amber); border-radius:9px;
}
[data-testid="stCaptionContainer"] {color:var(--axiom-muted);}
.axiom-assistant-label {
    color:var(--axiom-gold); font-weight:700;
    margin-top:12px; padding-bottom:8px;
    border-bottom:1px solid var(--axiom-border);
}
.axiom-session-label {color:var(--axiom-gold); font-weight:700;}
</style>
""", unsafe_allow_html=True)

if not os.getenv("GROQ_API_KEY"):
    st.error("Groq API key is not configured.")
    st.stop()

from app.local_ingest import extract_pages, split_text
from app.local_vector import add_documents, delete_document
from app.graph import chat
from fastapi import HTTPException

# Session isolation.
if "owner_id" not in st.session_state:
    st.session_state.owner_id = str(uuid.uuid4())
if "documents" not in st.session_state:
    st.session_state.documents = []
if "messages" not in st.session_state:
    st.session_state.messages = []
if "request_count" not in st.session_state:
    st.session_state.request_count = 0
if "upload_version" not in st.session_state:
    st.session_state.upload_version = 0

principal = SimpleNamespace(
    subject=st.session_state.owner_id,
    tenant="public-demo",
    groups=(),
    admin=False,
)

# Workspace sidebar.
with st.sidebar:
    st.markdown("""
    <div class="axiom-brand">
        <div class="axiom-mark" aria-hidden="true">✦</div>
        <div><div class="axiom-brand-name">AXIOM</div>
        <div class="axiom-brand-sub">ENTERPRISE AI</div></div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Documents")
    st.caption("Groq · " + os.environ["GROQ_MODEL"])

    uploaded_file = st.file_uploader(
        "Upload document",
        type=["pdf", "docx", "txt", "md"],
        key=f"upload_{st.session_state.upload_version}",
    )
    st.caption("PDF, DOCX, TXT, MD · 10 MB per file · 3 documents")

    if st.button("Process Document", type="primary", use_container_width=True):
        if uploaded_file is None:
            st.warning("Select a document first.")
        elif len(st.session_state.documents) >= 3:
            st.warning("Maximum 3 documents per demo session.")
        elif uploaded_file.size > 10 * 1024 * 1024:
            st.error("Maximum file size is 10 MB.")
        else:
            document_id = str(uuid.uuid4())
            try:
                with st.spinner("Processing document..."):
                    filename = Path(uploaded_file.name).name
                    suffix = Path(filename).suffix.lower()
                    pages = extract_pages(uploaded_file.getvalue(), suffix)
                    texts = []
                    ids = []
                    metadatas = []

                    for page_number, text in pages:
                        for chunk in split_text(text):
                            index = len(texts)
                            texts.append(chunk)
                            ids.append(f"{document_id}:{index}")
                            metadatas.append({
                                "document_id": document_id,
                                "tenant_id": principal.tenant,
                                "owner_sub": principal.subject,
                                "title": filename,
                                "page": page_number,
                                "chunk_index": index,
                            })
                            if len(texts) > 300:
                                raise ValueError("Document exceeds demo chunk limit.")

                    if not texts:
                        raise ValueError("No extractable text found.")

                    add_documents(texts=texts, ids=ids, metadatas=metadatas)
                    st.session_state.documents.append({
                        "document_id": document_id,
                        "filename": filename,
                        "chunks": len(texts),
                    })
                    st.success(f"Indexed {len(texts)} chunks.")

            except Exception:
                try:
                    delete_document(document_id, principal.tenant, principal.subject)
                except Exception:
                    pass
                st.error("Document processing failed or the document exceeds demo limits.")

    st.divider()
    st.subheader("Session Documents")
    if not st.session_state.documents:
        st.caption("No documents uploaded yet.")
    for document in st.session_state.documents:
        st.text(document["filename"])
        st.caption(f'{document["chunks"]} chunks')

    st.divider()
    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if st.button("Reset Workspace", use_container_width=True):
        try:
            for document in st.session_state.documents:
                delete_document(
                    document["document_id"], principal.tenant, principal.subject
                )
            st.session_state.documents = []
            st.session_state.messages = []
            st.session_state.upload_version += 1
            st.rerun()
        except Exception:
            st.error("Workspace cleanup failed.")

    st.divider()
    st.markdown('<div class="axiom-session-label">● Guest Workspace</div>',
                unsafe_allow_html=True)
    st.caption("Public demo · Session-only conversation history · No login")

# Main workspace.
st.markdown("""
<div class="axiom-topbar">
    <span>YOUR WORKSPACE / <strong>KNOWLEDGE</strong></span>
    <span class="axiom-mode">● GUEST MODE</span>
</div>
""", unsafe_allow_html=True)

st.info("Public portfolio demo. Use sample or non-confidential documents only. "
        "Retrieved passages are sent to Groq.")

if not st.session_state.messages:
    st.markdown("""
    <div class="axiom-hero">
        <div class="axiom-hero-mark" aria-hidden="true">✦</div>
        <div class="axiom-kicker">AXIOM ENTERPRISE AI</div>
        <h1>Ask your organization's knowledge</h1>
        <p>Upload a document and ask questions about its content.</p>
    </div>
    """, unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
col1.metric("Documents", len(st.session_state.documents))
col2.metric("Indexed Chunks", sum(doc["chunks"] for doc in st.session_state.documents))
col3.metric("LLM Provider", "Groq")

st.markdown('<div class="axiom-assistant-label">✦ AXIOM AI Assistant</div>',
            unsafe_allow_html=True)
st.caption("Answers use documents indexed in this demo session.")


def render_sources(sources):
    if sources:
        with st.expander("Supporting Sources"):
            for source in sources:
                st.text(f'[{source.get("index")}] {source.get("title")}')
                st.caption(f'Page {source.get("page", 1)}')
                st.text(source.get("excerpt", ""))


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        render_sources(message.get("sources", []))

question = st.chat_input(
    "Ask AXIOM AI about your documents...",
    max_chars=1500,
    disabled=not st.session_state.documents,
)

if question:
    if st.session_state.request_count >= 20:
        st.warning("Demo session request limit reached.")
        st.stop()

    history = [
        {"role": message["role"], "content": message["content"]}
        for message in st.session_state.messages[-12:]
    ]
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        st.session_state.request_count += 1
        try:
            with st.spinner("Searching documents..."):
                result = chat(principal=principal, question=question, history=history)
                answer = result["answer"]
                sources = result.get("sources", [])
                st.markdown(answer)
                render_sources(sources)
                st.session_state.messages.append({
                    "role": "assistant", "content": answer, "sources": sources,
                })
        except HTTPException:
            st.warning("Request blocked by input validation.")
        except Exception:
            st.error("Unable to generate an answer. Try again later.")

st.divider()
st.caption("AXIOM AI | LangGraph • ChromaDB • Sentence Transformers • Groq • Streamlit")
