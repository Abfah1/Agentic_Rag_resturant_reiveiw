from typing import List, Dict, Any
from datetime import datetime

import chromadb
from chromadb.config import Settings

from .config import Paths


def get_client() -> chromadb.Client:
    return chromadb.Client(
        Settings(
            anonymized_telemetry=False,
            persist_directory=str(Paths.chroma),
        )
    )


def get_collection(name: str):
    client = get_client()
    return client.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})


def upsert_docs(collection_name: str, ids: List[str], texts: List[str], metadatas: List[Dict[str, Any]]):
    col = get_collection(collection_name)
    col.upsert(ids=ids, documents=texts, metadatas=metadatas)


def query(collection_name: str, query_texts: List[str], n_results: int = 10, where: Dict[str, Any] | None = None):
    col = get_collection(collection_name)
    return col.query(query_texts=query_texts, n_results=n_results, where=where)


def clear_collection(collection_name: str):
    col = get_collection(collection_name)
    col.delete(where={})


def parse_date_safe(s: str | None):
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except Exception:
            continue
    return None
