
from functools import lru_cache

from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():
    """Load the embedding model once."""
    return SentenceTransformer(MODEL_NAME)


def embed_text(text: str) -> list[float]:
    """Convert text into a 384-dimensional vector."""
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    vector = get_embedding_model().encode(
        text,
        normalize_embeddings=True
    )

    return vector.tolist()


def embed_documents(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for multiple documents."""
    if not texts:
        return []

    vectors = get_embedding_model().encode(
        texts,
        batch_size=16,
        normalize_embeddings=True
    )

    return vectors.tolist()
