
from functools import lru_cache
from pathlib import Path
import os
import chromadb

from app.local_embeddings import embed_text, embed_documents


ROOT = Path(__file__).resolve().parents[1]
CHROMA_DIR = Path(
    os.getenv("AXIOM_DATA_DIR", "/srv/data")
) / "chroma"


@lru_cache(maxsize=1)
def get_collection():
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(
        path=str(CHROMA_DIR)
    )

    return client.get_or_create_collection(
        name="atlas_documents",
        configuration={"hnsw": {"space": "cosine"}},
    )


def add_documents(texts, ids, metadatas):
    if not texts:
        raise ValueError("No text chunks supplied")

    if not (len(texts) == len(ids) == len(metadatas)):
        raise ValueError("Chunk data lengths do not match")

    for metadata in metadatas:
        if not metadata.get("tenant_id"):
            raise ValueError("Missing tenant_id")

        if not metadata.get("owner_sub"):
            raise ValueError("Missing owner_sub")

        if not metadata.get("document_id"):
            raise ValueError("Missing document_id")

    embeddings = embed_documents(texts)

    get_collection().upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def search_documents(
    query: str,
    tenant_id: str,
    owner_sub: str,
    top_k: int = 5,
):
    if not tenant_id or not owner_sub:
        raise ValueError("Authenticated identity required")

    top_k = max(1, min(int(top_k), 20))

    collection = get_collection()

    results = collection.query(
        query_embeddings=[embed_text(query)],
        n_results=top_k,
        where={
            "$and": [
                {"tenant_id": {"$eq": tenant_id}},
                {"owner_sub": {"$eq": owner_sub}},
            ]
        },
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    matches = []

    for doc_id, text, metadata, distance in zip(
        results["ids"][0],
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        # Defense in depth.
        if (
            metadata.get("tenant_id") != tenant_id
            or metadata.get("owner_sub") != owner_sub
        ):
            continue

        matches.append({
            "id": doc_id,
            "text": text,
            "metadata": metadata,
            "score": max(0.0, 1.0 - float(distance)),
        })

    return matches


def delete_document(
    document_id: str,
    tenant_id: str,
    owner_sub: str,
):
    get_collection().delete(
        where={
            "$and": [
                {"document_id": {"$eq": document_id}},
                {"tenant_id": {"$eq": tenant_id}},
                {"owner_sub": {"$eq": owner_sub}},
            ]
        }
    )
