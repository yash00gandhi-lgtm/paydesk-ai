from fastembed import TextEmbedding
import psycopg
from pgvector.psycopg import register_vector

DB = "postgresql://paydesk:paydesk123@localhost:5433/paydesk"
model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

question = "ओवरटाइम का रेट कितना होता है?"
qvec = list(model.embed([question]))[0]

with psycopg.connect(DB) as conn:
    register_vector(conn)
    rows = conn.execute(
        "SELECT content, embedding <=> %s AS distance FROM chunks ORDER BY distance LIMIT 2",
        (qvec,),
    ).fetchall()

for content, distance in rows:
    print(round(distance, 3), content)