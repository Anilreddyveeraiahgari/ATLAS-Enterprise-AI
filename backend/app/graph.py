
"""AXIOM AI — Local RAG workflow using LangGraph."""

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.config import settings
from app.guardrails import check_input, check_output
from app.local_vector import search_documents
from app.observability import trace
from app.ollama_client import generate_answer


class State(TypedDict, total=False):
    """Shared state passed between workflow nodes."""

    question: str
    principal: Any
    passages: list
    answer: str
    sources: list
    status: str
    history: list


@trace("guard")
def guard(state: State):
    """Validate the incoming user question."""

    return {
        "question": check_input(state["question"])
    }


@trace("retrieve")
def retrieve(state: State):
    """Retrieve relevant documents from local ChromaDB."""

    question = state["question"]
    principal = state["principal"]

    prior_questions = [
        message["content"]
        for message in state.get("history", [])
        if message["role"] == "user"
    ]

    query = (
        prior_questions[-1] + "\nFollow-up: " + question
        if prior_questions
        else question
    )

    local_hits = search_documents(
        query=query,
        tenant_id=principal.tenant,
        owner_sub=principal.subject,
        top_k=5,
    )

    hits = [
        {
            "id": hit["id"],
            "score": hit["score"],
            "metadata": {
                **hit["metadata"],
                "text": hit["text"],
            },
        }
        for hit in local_hits
        if hit["score"] >= settings().min_relevance
    ]

    sources = [
        {
            "index": index + 1,
            "document_id": hit["metadata"].get(
                "document_id", ""
            ),
            "title": hit["metadata"].get(
                "title", "Document"
            ),
            "page": hit["metadata"].get("page", 1),
            "excerpt": hit["metadata"].get(
                "text", ""
            )[:320],
        }
        for index, hit in enumerate(hits)
    ]

    return {
        "passages": hits,
        "sources": sources,
    }


def route(state: State):
    """Determine whether supporting evidence exists."""

    if state["passages"]:
        return "generate"

    return "no_evidence"


@trace("no_evidence")
def no_evidence(state: State):
    """Return a safe response when no evidence is found."""

    return {
        "answer": (
            "I could not find supporting evidence "
            "in the available documents."
        ),
        "status": "no_evidence",
    }


@trace("generate")
def generate(state: State):
    """Generate a document-grounded answer using Ollama."""

    evidence = "\n\n".join(
        (
            f'[{index + 1}] '
            f'{hit["metadata"].get("title", "Document")}, '
            f'page {hit["metadata"].get("page", 1)}: '
            f'{hit["metadata"].get("text", "")}'
        )
        for index, hit in enumerate(state["passages"])
    )

    generated_answer = generate_answer(
        state["question"],
        evidence,
        state.get("history", []),
    )

    return {
        "answer": generated_answer,
        "status": "answered",
    }


@trace("validate")
def validate(state: State):
    """Apply output guardrails to the generated answer."""

    checked_answer = check_output(state["answer"])

    return {
        "answer": checked_answer,
        "status": (
            "guardrail_blocked"
            if checked_answer != state["answer"]
            else state.get("status", "answered")
        ),
    }


def make_graph():
    """Construct and compile the LangGraph RAG workflow."""

    workflow = StateGraph(State)

    workflow.add_node("guard", guard)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("no_evidence", no_evidence)
    workflow.add_node("generate", generate)
    workflow.add_node("validate", validate)

    workflow.add_edge(START, "guard")
    workflow.add_edge("guard", "retrieve")

    workflow.add_conditional_edges(
        "retrieve",
        route,
        {
            "generate": "generate",
            "no_evidence": "no_evidence",
        },
    )

    workflow.add_edge("generate", "validate")
    workflow.add_edge("validate", END)
    workflow.add_edge("no_evidence", END)

    return workflow.compile()


graph = make_graph()


@trace("chat")
def chat(principal, question, history=None):
    """Execute the complete document question-answering workflow."""

    result = graph.invoke(
        {
            "principal": principal,
            "question": question,
            "history": history or [],
        }
    )

    return {
        "answer": result["answer"],
        "sources": (
            []
            if result.get("status") == "guardrail_blocked"
            else result.get("sources", [])
        ),
        "status": result.get("status", "answered"),
    }
