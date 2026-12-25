"""AXIOM AI FastAPI application and authenticated API endpoints."""

import uuid
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from app.guest_routes import router as guest_router
from app.observability import initialize
from app.auth import router as auth_router, get_current_principal
from app.local_routes import router as local_router
from app.demo_context import Principal
from fastapi.responses import RedirectResponse
from app.config import settings
from app.db import connection, audit
from app.rag import chat
from app.guardrails import classify_input
from app.memory import (
    authorize_conversation,
    history,
    save_turn,
    list_messages,
)


initialize()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"

app = FastAPI(
    title="AXIOM AI",
    description=(
        "Enterprise RAG platform using FastAPI, LangGraph, "
        "Ollama, ChromaDB, PostgreSQL, JWT authentication, "
        "guardrails, and human-in-the-loop approvals."
    ),
    version="1.0.0",
    docs_url="/api/docs",
)

app.include_router(auth_router)
app.include_router(guest_router)

app.include_router(
    local_router,
    dependencies=[Depends(get_current_principal)],
)

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR / "static")),
    name="static",
)

templates = Jinja2Templates(
    directory=str(FRONTEND_DIR / "templates")
)


class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    conversation_id: uuid.UUID | None = None


class Feedback(BaseModel):
    document_id: str | None = None
    rating: int = Field(ge=-1, le=1)
    note: str = Field(default="", max_length=500)


class ApprovalDecision(BaseModel):
    approve: bool


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="workspace.html",
        context={},
    )

@app.get("/dashboard")
def dashboard():
    return RedirectResponse(
        url="/",
        status_code=302,
    )


@app.get("/health/live")
def live():
    return {"status": "alive"}


@app.get("/health/ready")
def ready():
    try:
        with connection() as conn:
            conn.execute("SELECT 1").fetchone()

        return {"status": "ready"}

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from exc


@app.get("/api/documents")
def documents(
    p: Principal = Depends(get_current_principal),
):
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                title,
                status,
                current_version,
                created_at,
                allowed_groups
            FROM documents
            WHERE tenant_id = %s
              AND owner_sub = %s
            ORDER BY created_at DESC
            LIMIT 100
            """,
            (
                p.tenant,
                p.subject,
            ),
        ).fetchall()

    return {"documents": rows}


@app.post("/api/chat")
def ask(
    body: Ask,
    p: Principal = Depends(get_current_principal),
):
    reason = classify_input(body.question)

    if reason:
        with connection() as conn:
            audit(
                conn,
                p.subject,
                p.tenant,
                "guardrail_input_blocked",
                {"reason": reason},
            )

        raise HTTPException(
            status_code=400,
            detail=f"Input guardrail blocked request ({reason}).",
        )

    conversation_id = body.conversation_id or uuid.uuid4()

    authorize_conversation(
        tenant=p.tenant,
        conversation_id=conversation_id,
        owner=p.subject,
        create=(body.conversation_id is None),
    )

    sensitive_actions = (
        "delete",
        "export",
        "send to",
        "update policy",
    )

    requires_approval = any(
        action in body.question.lower()
        for action in sensitive_actions
    )

    if settings().hitl_enabled and requires_approval:
        with connection() as conn:
            row = conn.execute(
                """
                INSERT INTO approvals (
                    tenant_id,
                    requester,
                    question,
                    status
                )
                VALUES (%s, %s, %s, 'pending')
                RETURNING id
                """,
                (
                    p.tenant,
                    p.subject,
                    body.question,
                ),
            ).fetchone()

            audit(
                conn,
                p.subject,
                p.tenant,
                "approval_requested",
                {"id": str(row["id"])},
            )

        return {
            "answer": (
                "This request requires administrator "
                "approval before any action."
            ),
            "sources": [],
            "status": "pending_approval",
            "approval_id": str(row["id"]),
            "conversation_id": str(conversation_id),
        }

    prior = history(
        tenant=p.tenant,
        conversation_id=conversation_id,
        owner=p.subject,
    )

    result = chat(
        p,
        body.question,
        prior,
    )

    save_turn(
        tenant=p.tenant,
        conversation_id=conversation_id,
        owner=p.subject,
        question=body.question,
        response=result["answer"],
    )

    blocked_answer = (
        "The response was blocked by the "
        "sensitive-data output guardrail."
    )

    if result.get("answer") == blocked_answer:
        with connection() as conn:
            audit(
                conn,
                p.subject,
                p.tenant,
                "guardrail_output_blocked",
                {
                    "conversation_id": str(conversation_id)
                },
            )

        result["status"] = "guardrail_blocked"
        result["sources"] = []

    return {
        **result,
        "conversation_id": str(conversation_id),
    }


@app.get("/api/conversations/{conversation_id}/messages")
def conversation_messages(
    conversation_id: uuid.UUID,
    p: Principal = Depends(get_current_principal),
):
    messages = list_messages(
        tenant=p.tenant,
        conversation_id=conversation_id,
        owner=p.subject,
    )

    return {
        "conversation_id": str(conversation_id),
        "messages": messages,
    }


@app.post("/api/feedback")
def feedback(
    body: Feedback,
    p: Principal = Depends(get_current_principal),
):
    with connection() as conn:
        conn.execute(
            """
            INSERT INTO feedback (
                tenant_id,
                actor,
                rating,
                note
            )
            VALUES (%s, %s, %s, %s)
            """,
            (
                p.tenant,
                p.subject,
                body.rating,
                body.note,
            ),
        )

    return {"saved": True}


@app.get("/api/admin/metrics")
def metrics(
    p: Principal = Depends(get_current_principal),
):
    if not p.admin:
        raise HTTPException(
            status_code=403,
            detail="Admin only",
        )

    with connection() as conn:
        docs = conn.execute(
            """
            SELECT status, count(*) AS total
            FROM documents
            WHERE tenant_id = %s
            GROUP BY status
            """,
            (p.tenant,),
        ).fetchall()

        fb = conn.execute(
            """
            SELECT rating, count(*) AS total
            FROM feedback
            WHERE tenant_id = %s
            GROUP BY rating
            """,
            (p.tenant,),
        ).fetchall()

    return {
        "documents": docs,
        "feedback": fb,
    }


@app.get("/api/approvals")
def list_approvals(
    p: Principal = Depends(get_current_principal),
):
    if not p.admin:
        raise HTTPException(
            status_code=403,
            detail="Admin only",
        )

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                requester,
                question,
                status,
                reviewer,
                created_at,
                reviewed_at
            FROM approvals
            WHERE tenant_id = %s
            ORDER BY created_at DESC
            LIMIT 100
            """,
            (p.tenant,),
        ).fetchall()

    return {"approvals": rows}


@app.post("/api/approvals/{approval_id}/decision")
def decide(
    approval_id: uuid.UUID,
    body: ApprovalDecision,
    p: Principal = Depends(get_current_principal),
):
    if not p.admin:
        raise HTTPException(
            status_code=403,
            detail="Admin only",
        )

    decision = (
        "approved" if body.approve else "rejected"
    )

    with connection() as conn:
        row = conn.execute(
            """
            UPDATE approvals
            SET
                status = %s,
                reviewer = %s,
                reviewed_at = NOW()
            WHERE id = %s
              AND tenant_id = %s
              AND status = 'pending'
            RETURNING id
            """,
            (
                decision,
                p.subject,
                approval_id,
                p.tenant,
            ),
        ).fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail="Pending approval not found",
            )

        audit(
            conn,
            p.subject,
            p.tenant,
            "approval_decided",
            {
                "id": str(approval_id),
                "approved": body.approve,
            },
        )

    return {
        "status": decision,
        "executed": False,
    }


@app.get("/api/admin/guardrails")
def guardrail_metrics(
    p: Principal = Depends(get_current_principal),
):
    if not p.admin:
        raise HTTPException(
            status_code=403,
            detail="Admin only",
        )

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT action, count(*) AS total
            FROM audit_events
            WHERE tenant_id = %s
              AND action IN (
                  'guardrail_input_blocked',
                  'guardrail_output_blocked'
              )
            GROUP BY action
            ORDER BY action
            """,
            (p.tenant,),
        ).fetchall()

    return {
        "events": rows,
        "mode": "deterministic_demo",
    }
