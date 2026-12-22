from fastembed import TextEmbedding

model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
vec = list(model.embed(["PF kitna katta hai?"]))[0]
print(len(vec))
print(vec[:5])