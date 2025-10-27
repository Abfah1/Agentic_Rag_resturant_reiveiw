from __future__ import annotations

from typing import List, Dict, Any
import datetime as dt
from rapidfuzz import fuzz

from .config import Collections, DEFAULT_TOP_K
from .vector_store import query as vs_query, parse_date_safe
from .ranking import ScoredDish, Evidence, dish_score
from .menu_ingest import Dish


def _dish_terms(d: Dish) -> List[str]:
    terms = [d.name]
    # minimal synonym expansion via simple rules
    lower = (d.description or "").lower()
    if "spicy" in lower or "chili" in lower:
        terms.extend(["spicy", "chili", "hot"])
    if any(t in (d.tags or []) for t in ["vegetarian", "vegan"]):
        terms.extend(["vegetarian", "vegan", "meatless"])
    return list(dict.fromkeys(terms))


def search_reviews_for_dish(dish: Dish, top_k: int = DEFAULT_TOP_K) -> Dict[str, Any]:
    terms = _dish_terms(dish)
    query_text = "; ".join(terms)
    res = vs_query(Collections.reviews, [query_text], n_results=top_k)
    return res


def _filter_by_fuzzy(dish_name: str, texts: List[str], threshold: int = 40) -> List[int]:
    idxs: List[int] = []
    for i, t in enumerate(texts):
        score = max(
            fuzz.partial_ratio(dish_name.lower(), t.lower()),
            fuzz.token_set_ratio(dish_name.lower(), t.lower()),
        )
        if score >= threshold:
            idxs.append(i)
    return idxs


def rank_dishes(
    dishes: List[Dish],
    persona: Dict[str, Any] | None = None,
    min_citations: int = 2,
    recency_months: int = 18,
    top_n: int = 5,
) -> List[ScoredDish]:
    now = dt.date.today()
    recency_cutoff = now - dt.timedelta(days=recency_months * 30)

    # derive category medians for value-for-money
    by_section: Dict[str, List[float]] = {}
    for d in dishes:
        if d.section and d.price:
            by_section.setdefault(d.section, []).append(d.price)
    medians = {k: sorted(v)[len(v) // 2] for k, v in by_section.items() if v}

    scored: List[ScoredDish] = []

    for d in dishes:
        res = search_reviews_for_dish(d)
        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]

        # fuzzy filter to keep only chunks likely about the dish
        keep_idxs = _filter_by_fuzzy(d.name, docs)
        docs = [docs[i] for i in keep_idxs]
        metas = [metas[i] for i in keep_idxs]

        ratings: List[float] = []
        dates: List[dt.date] = []
        evidence: List[Evidence] = []
        for text, m in zip(docs, metas):
            sent = m.get("sentiment")
            if isinstance(sent, (int, float)):
                # map [-1,1] to [0,5] rough score
                ratings.append((float(sent) + 1.0) * 2.5)
            date_iso = m.get("date")
            dte = parse_date_safe(date_iso)
            if dte and dte >= recency_cutoff:
                dates.append(dte)
            ev = Evidence(
                text=text,
                source=m.get("source"),
                url=m.get("url"),
                date=parse_date_safe(date_iso),
                sentiment=float(sent) if isinstance(sent, (int, float)) else None,
            )
            evidence.append(ev)

        veg_match = "vegetarian" in (d.tags or []) or "vegan" in (d.tags or [])
        spicy_match = "spicy" in (d.tags or [])
        cat_med = medians.get(d.section or "", None)
        score = dish_score(ratings, dates, d.price, cat_med, veg_match, spicy_match)

        # keep top evidences by most recent
        evidence_sorted = sorted(
            [e for e in evidence if e.date], key=lambda x: x.date, reverse=True
        ) or evidence
        evidence_top = evidence_sorted[: max(2, min(3, len(evidence_sorted)))]

        why = {
            "avg_rating_chunks": sum(ratings) / len(ratings) if ratings else None,
            "num_chunks": len(ratings),
            "recent_chunks": len(dates),
            "price": d.price,
            "category_median": cat_med,
            "tags": d.tags,
        }

        scored.append(
            ScoredDish(
                name=d.name,
                price=d.price,
                section=d.section,
                score=score,
                why=why,
                evidence=evidence_top,
            )
        )

    # filter by minimum citations
    scored = [s for s in scored if len(s.evidence) >= min_citations]
    scored.sort(key=lambda x: x.score, reverse=True)
    return scored[:top_n]
