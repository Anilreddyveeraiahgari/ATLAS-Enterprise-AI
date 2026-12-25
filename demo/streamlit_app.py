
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
    page_icon="⚡",
    layout="wide",
)

if not os.getenv("GROQ_API_KEY"):
    st.error("Groq API key is not configured.")
    st.stop()

from app.local_ingest import extract_pages, split_text
from app.local_vector import add_documents, delete_document
from app.graph import chat
from fastapi import HTTPException


# Session isolation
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


# Application header
st.title("⚡ AXIOM AI")
st.subheader("Enterprise Document Intelligence")
st.caption("Retrieval-Augmented Generation • LangGraph • Groq")

st.info(
    "Public portfolio demo. Use sample or non-confidential "
    "documents only. Retrieved passages are sent to Groq."
)


# Sidebar
with st.sidebar:
    st.header("Knowledge Workspace")

    st.success("Groq inference configured")

    st.caption(
        f"Model: {os.environ['GROQ_MODEL']}"
    )

    uploaded_file = st.file_uploader(
        "Upload document",
        type=["pdf", "docx", "txt", "md"],
        key=f"upload_{st.session_state.upload_version}",
    )

    if st.button("Process Document", use_container_width=True):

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

                    pages = extract_pages(
                        uploaded_file.getvalue(),
                        suffix,
                    )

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
                                raise ValueError(
                                    "Document exceeds demo chunk limit."
                                )

                    if not texts:
                        raise ValueError(
                            "No extractable text found."
                        )

                    add_documents(
                        texts=texts,
                        ids=ids,
                        metadatas=metadatas,
                    )

                    st.session_state.documents.append({
                        "document_id": document_id,
                        "filename": filename,
                        "chunks": len(texts),
                    })

                    st.success(
                        f"Indexed {len(texts)} chunks."
                    )

            except Exception:
                try:
                    delete_document(
                        document_id,
                        principal.tenant,
                        principal.subject,
                    )
                except Exception:
                    pass

                st.error(
                    "Document processing failed or "
                    "the document exceeds demo limits."
                )

    st.divider()
    st.subheader("Session Documents")

    for document in st.session_state.documents:
        st.write(document["filename"])
        st.caption(f'{document["chunks"]} chunks')

    if st.button("New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if st.button("Reset Workspace", use_container_width=True):
        try:
            for document in st.session_state.documents:
                delete_document(
                    document["document_id"],
                    principal.tenant,
                    principal.subject,
                )

            st.session_state.documents = []
            st.session_state.messages = []
            st.session_state.upload_version += 1
            st.rerun()

        except Exception:
            st.error("Workspace cleanup failed.")


# Dashboard
col1, col2, col3 = st.columns(3)

col1.metric(
    "Documents",
    len(st.session_state.documents),
)

col2.metric(
    "Indexed Chunks",
    sum(
        doc["chunks"]
        for doc in st.session_state.documents
    ),
)

col3.metric("LLM Provider", "Groq")

st.divider()
st.header("Knowledge Assistant")

if not st.session_state.messages:
    st.markdown(
        "Upload a document and ask questions about its content."
    )


def render_sources(sources):
    if sources:
        with st.expander("Supporting Sources"):
            for source in sources:
                st.markdown(
                    f'**[{source.get("index")}] '
                    f'{source.get("title")}**'
                )

                st.caption(
                    f'Page {source.get("page", 1)}'
                )

                st.text(source.get("excerpt", ""))


# Conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        render_sources(message.get("sources", []))


# Chat input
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
        {
            "role": message["role"],
            "content": message["content"],
        }
        for message in st.session_state.messages[-12:]
    ]

    st.session_state.messages.append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        st.session_state.request_count += 1

        try:
            with st.spinner("Searching documents..."):

                result = chat(
                    principal=principal,
                    question=question,
                    history=history,
                )

                answer = result["answer"]
                sources = result.get("sources", [])

                st.markdown(answer)
                render_sources(sources)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                })

        except HTTPException:
            st.warning("Request blocked by input validation.")

        except Exception:
            st.error("Unable to generate an answer. Try again later.")


st.divider()

st.caption(
    "AXIOM AI | FastAPI • LangGraph • ChromaDB • "
    "Sentence Transformers • Groq • Streamlit"
)
