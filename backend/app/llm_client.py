
"""AXIOM AI — Unified LLM provider selector."""

import os


def generate_answer(question, evidence, history=None):
    provider = os.getenv(
        "LLM_PROVIDER",
        "ollama",
    ).strip().lower()

    if provider == "groq":
        from app.groq_client import generate_answer as generate

    elif provider == "ollama":
        from app.ollama_client import generate_answer as generate

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )

    return generate(question, evidence, history)
