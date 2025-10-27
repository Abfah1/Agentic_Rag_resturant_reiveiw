from typing import List

from sentence_transformers import SentenceTransformer


class Embedder:
    def __init__(self, model_name: str = "intfloat/e5-base-v2") -> None:
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: List[str]) -> List[List[float]]:
        # e5 models expect "query: ..." / "passage: ..." prefixes for best results
        return self.model.encode(texts, normalize_embeddings=True).tolist()

    def encode_queries(self, queries: List[str]) -> List[List[float]]:
        return self.encode([f"query: {q}" for q in queries])

    def encode_docs(self, docs: List[str]) -> List[List[float]]:
        return self.encode([f"passage: {d}" for d in docs])
