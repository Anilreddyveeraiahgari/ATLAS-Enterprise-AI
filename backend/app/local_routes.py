
from fastapi import (
    APIRouter,
    Depends,
    File,
    Query,
    UploadFile,
)

from app.auth import get_current_principal
from app.demo_context import Principal
from app.local_ingest import ingest_document
from app.local_vector import search_documents


router = APIRouter(
    prefix="/api/local",
    tags=["Local RAG"],
)


@router.post("/upload")
def upload_local_document(
    file: UploadFile = File(...),
    p: Principal = Depends(get_current_principal),
):
    return ingest_document(
        file=file,
        tenant_id=p.tenant,
        owner_sub=p.subject,
    )


@router.get("/search")
def search_local_documents(
    q: str = Query(min_length=2, max_length=2000),
    top_k: int = Query(default=5, ge=1, le=20),
    p: Principal = Depends(get_current_principal),
):
    matches = search_documents(
        query=q,
        tenant_id=p.tenant,
        owner_sub=p.subject,
        top_k=top_k,
    )

    return {
        "query": q,
        "matches": matches,
        "count": len(matches),
    }
