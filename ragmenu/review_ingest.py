from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Iterable
import pandas as pd
from dateutil import parser as dtparser
from transformers import pipeline

from .vector_store import upsert_docs
from .config import Collections


@dataclass
class ReviewChunk:
    review_id: str
    text: str
    rating: float | None
    date: str | None  # ISO string
    source: str | None
    url: str | None
    sentiment: float | None  # [-1, 1]


def load_reviews(path: str | Path) -> pd.DataFrame:
    p = Path(path)
    if p.suffix.lower() == ".csv":
        df = pd.read_csv(p)
    elif p.suffix.lower() in {".json", ".jsonl"}:
        df = pd.read_json(p, lines=p.suffix.lower() == ".jsonl")
    else:
        raise ValueError("Unsupported reviews format. Use CSV, JSON, or JSONL.")
    # Expected columns: review_id | text | rating | date | source | url
    missing = [c for c in ["review_id", "text"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return df


def sentence_chunk(text: str) -> List[str]:
    # Simple sentence split; avoids NLTK data downloads by default
    import re
    parts = re.split(r"(?<=[.!?])\s+", str(text).strip())
    return [p for p in parts if p]


def build_sentiment_pipeline(model: str | None = None):
    model_id = model or "distilroberta-base"
    task = "sentiment-analysis"
    try:
        return pipeline(task=task, model=model or "distilroberta-base-finetuned-sst-2-english")
    except Exception:
        # Fallback to default pipeline (may download lightweight model)
        return pipeline(task=task)


def score_sentiment(pipe, text: str) -> float:
    res = pipe(text, truncation=True)
    if isinstance(res, list):
        res = res[0]
    label = res.get("label", "NEUTRAL").upper()
    score = float(res.get("score", 0.5))
    if label.startswith("POS"):
        return score  # [0,1]
    if label.startswith("NEG"):
        return -score
    return 0.0


def ingest_reviews(
    reviews_path: str | Path,
    collection: str = Collections.reviews,
    do_sentiment: bool = True,
) -> int:
    df = load_reviews(reviews_path)
    sent_pipe = build_sentiment_pipeline() if do_sentiment else None

    ids: List[str] = []
    texts: List[str] = []
    metas: List[Dict] = []

    for _, row in df.iterrows():
        rid = str(row.get("review_id"))
        chunks = sentence_chunk(row.get("text", ""))
        for idx, ch in enumerate(chunks):
            sid = f"{rid}_{idx}"
            score = score_sentiment(sent_pipe, ch) if sent_pipe else None
            date_val = None
            if pd.notna(row.get("date")):
                try:
                    date_val = dtparser.parse(str(row.get("date"))).date().isoformat()
                except Exception:
                    date_val = None
            ids.append(sid)
            texts.append(ch)
            metas.append(
                {
                    "review_id": rid,
                    "chunk": idx,
                    "orig_rating": row.get("rating", None),
                    "sentiment": score,
                    "date": date_val,
                    "source": row.get("source", None),
                    "url": row.get("url", None),
                }
            )

    upsert_docs(collection, ids=ids, texts=texts, metadatas=metas)
    return len(ids)
