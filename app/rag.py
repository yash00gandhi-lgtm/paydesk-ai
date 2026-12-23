import os
import psycopg
from fastembed import TextEmbedding
from pgvector.psycopg import register_vector

DB = os.getenv("RAG_DB_URL", "postgresql://paydesk:paydesk123@localhost:5433/paydesk")
THRESHOLD = float(os.getenv("RAG_MAX_DISTANCE", "0.78"))
_model = None


def _get_model():
    global _model
    if _model is None:
        _model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    return _model


def search_rules(question: str, k: int = 3, max_distance: float | None = None) -> list[dict]:
    limit = THRESHOLD if max_distance is None else max_distance
    vec = list(_get_model().embed([question]))[0]
    with psycopg.connect(DB) as conn:
        register_vector(conn)
        rows = conn.execute(
            "SELECT content, embedding <=> %s AS d FROM chunks ORDER BY d LIMIT %s",
            (vec, k),
        ).fetchall()
    return [
        {"topic": c.split(". ")[0], "text": c, "distance": round(float(d), 3)}
        for c, d in rows
        if d <= limit
    ]