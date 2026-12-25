
import uuid

from fastapi import HTTPException

from app.db import connection


def authorize_conversation(
    tenant: str,
    conversation_id: uuid.UUID,
    owner: str,
    create: bool = False,
):
    """
    Allow access only when the conversation belongs
    to the authenticated user in the same tenant.
    """
    with connection() as conn:
        if create:
            conn.execute(
                """
                INSERT INTO conversations (
                    id,
                    tenant_id,
                    owner_sub
                )
                VALUES (%s, %s, %s)
                ON CONFLICT (id) DO NOTHING
                """,
                (conversation_id, tenant, owner),
            )

        row = conn.execute(
            """
            SELECT id
            FROM conversations
            WHERE id = %s
              AND tenant_id = %s
              AND owner_sub = %s
            """,
            (conversation_id, tenant, owner),
        ).fetchone()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )


def history(
    tenant: str,
    conversation_id: uuid.UUID,
    owner: str,
    limit: int = 20,
):
    authorize_conversation(
        tenant,
        conversation_id,
        owner,
    )

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT role, content
            FROM (
                SELECT id, role, content
                FROM chat_messages
                WHERE tenant_id = %s
                  AND conversation_id = %s
                ORDER BY id DESC
                LIMIT %s
            ) AS recent
            ORDER BY id ASC
            """,
            (tenant, conversation_id, limit),
        ).fetchall()

    return rows


def save_turn(
    tenant: str,
    conversation_id: uuid.UUID,
    owner: str,
    question: str,
    response: str,
):
    with connection() as conn:
        conversation = conn.execute(
            """
            SELECT id
            FROM conversations
            WHERE id = %s
              AND tenant_id = %s
              AND owner_sub = %s
            FOR UPDATE
            """,
            (conversation_id, tenant, owner),
        ).fetchone()

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found",
            )

        conn.execute(
            """
            INSERT INTO chat_messages (
                tenant_id,
                conversation_id,
                role,
                content
            )
            VALUES
                (%s, %s, 'user', %s),
                (%s, %s, 'assistant', %s)
            """,
            (
                tenant,
                conversation_id,
                question,
                tenant,
                conversation_id,
                response,
            ),
        )


def list_messages(
    tenant: str,
    conversation_id: uuid.UUID,
    owner: str,
):
    authorize_conversation(
        tenant,
        conversation_id,
        owner,
    )

    with connection() as conn:
        rows = conn.execute(
            """
            SELECT role, content, created_at
            FROM chat_messages
            WHERE tenant_id = %s
              AND conversation_id = %s
            ORDER BY id ASC
            LIMIT 100
            """,
            (tenant, conversation_id),
        ).fetchall()

    return rows
