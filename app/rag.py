import os
import psycopg
from fastembed import TextEmbedding
from pgvector.psycopg import register_vector

DB = os.getenv("RAG_DB_URL", "postgresql://paydesk:paydesk123@localhost:5433/paydesk")
_model = None


def _get_model():
    global _model
    if _model is None:
        _model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    return _model


def search_rules(question: str, k: int = 2) -> list[str]:
    vec = list(_get_model().embed([question]))[0]
    with psycopg.connect(DB) as conn:
        register_vector(conn)
        rows = conn.execute(
            "SELECT content FROM chunks ORDER BY embedding <=> %s LIMIT %s",
            (vec, k),
        ).fetchall()
    return [r[0] for r in rows]