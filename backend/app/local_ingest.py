
import os
import io
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader
from docx import Document

from app.local_vector import add_documents, delete_document


ROOT = Path(__file__).resolve().parents[1]

UPLOAD_DIR = Path(
    os.getenv("AXIOM_DATA_DIR", str(ROOT / "data"))
) / "uploads"

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


def split_text(text, size=1200, overlap=180):
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Invalid chunk size or overlap")

    text = " ".join(text.split())

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + size, len(text))
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def extract_pages(content: bytes, suffix: str):
    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(content))

        if len(reader.pages) > 100:
            raise HTTPException(
                status_code=413,
                detail="PDF exceeds 100 pages",
            )

        return [
            (index + 1, page.extract_text() or "")
            for index, page in enumerate(reader.pages)
        ]

    if suffix == ".docx":
        document = Document(io.BytesIO(content))

        text = "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

        for table in document.tables:
            for row in table.rows:
                text += "\n" + " | ".join(
                    cell.text for cell in row.cells
                )

        return [(1, text)]

    if suffix in {".txt", ".md"}:
        try:
            return [(1, content.decode("utf-8"))]

        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=400,
                detail="Text file must be UTF-8 encoded",
            ) from exc

    raise HTTPException(
        status_code=415,
        detail="Unsupported document type",
    )


def ingest_document(
    file: UploadFile,
    tenant_id: str,
    owner_sub: str,
):
    if not tenant_id or not owner_sub:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    filename = Path(file.filename or "").name
    suffix = Path(filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Allowed file types: PDF, DOCX, TXT, MD",
        )

    # Limit the amount of data read from the uploaded file.
    content = file.file.read(MAX_UPLOAD_BYTES + 1)

    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 10 MB",
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    try:
        pages = extract_pages(content, suffix)

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not parse the uploaded document",
        ) from exc

    document_id = str(uuid.uuid4())

    texts = []
    ids = []
    metadatas = []

    for page_number, page_text in pages:
        for chunk in split_text(page_text):
            chunk_index = len(texts)

            texts.append(chunk)
            ids.append(f"{document_id}:{chunk_index}")

            metadatas.append({
                "document_id": document_id,
                "tenant_id": tenant_id,
                "owner_sub": owner_sub,
                "title": filename,
                "page": page_number,
                "chunk_index": chunk_index,
            })

    if not texts:
        raise HTTPException(
            status_code=422,
            detail="No extractable text found in document",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    saved_file = UPLOAD_DIR / f"{document_id}{suffix}"

    try:
        # Save the original document.
        saved_file.write_bytes(content)

        # Index document chunks in ChromaDB.
        add_documents(
            texts=texts,
            ids=ids,
            metadatas=metadatas,
        )

        # Register the document in PostgreSQL.
        from app.db import connection

        with connection() as conn:
            conn.execute(
                """
                INSERT INTO documents (
                    id,
                    tenant_id,
                    owner_sub,
                    title,
                    status
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    document_id,
                    tenant_id,
                    owner_sub,
                    filename,
                    "ready",
                ),
            )

    except Exception:
        # Clean up any partially indexed chunks.
        try:
            delete_document(
                document_id,
                tenant_id,
                owner_sub,
            )
        finally:
            saved_file.unlink(missing_ok=True)

        raise

    return {
        "document_id": document_id,
        "filename": filename,
        "status": "ready",
        "chunks": len(texts),
    }
