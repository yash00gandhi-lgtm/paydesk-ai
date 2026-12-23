from fastembed import TextEmbedding
import psycopg
from pgvector.psycopg import register_vector

DB = "postgresql://paydesk:paydesk123@localhost:5433/paydesk"
model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

text = open("knowledge/labour_rules.txt", encoding="utf-8").read()
chunks = [c.strip() for c in text.split("\n\n") if c.strip()]

with psycopg.connect(DB, autocommit=True) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    conn.execute("DROP TABLE IF EXISTS chunks")
    conn.execute("CREATE TABLE chunks (id serial primary key, content text, embedding vector(384))")
    for c, v in zip(chunks, model.embed(chunks)):
        conn.execute("INSERT INTO chunks (content, embedding) VALUES (%s, %s)", (c, v))

print(len(chunks), "chunks saved")