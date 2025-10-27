from __future__ import annotations

import math
import statistics
import datetime as dt
from dataclasses import dataclass
from typing import List, Dict, Any


def time_decay(days: float, half_life: float = 270.0) -> float:
    return 0.5 ** (days / half_life)


def dish_score(
    ratings: List[float],
    dates: List[dt.date],
    price: float | None,
    cat_median_price: float | None,
    veg_match: bool,
    spicy_match: bool,
    weights=(0.40, 0.15, 0.10, 0.15, 0.10, 0.10),
) -> float:
    if not ratings:
        return -999.0
    avg = sum(ratings) / max(1, len(ratings))
    var_pen = statistics.pstdev(ratings) if len(ratings) > 1 else 0.0
    days = [(dt.date.today() - d).days for d in dates if isinstance(d, dt.date)]
    recency = sum(time_decay(x) for x in days) / max(1, len(days)) if days else 0.0
    volume = math.log1p(len(ratings))
    if price is not None and cat_median_price and cat_median_price > 0:
        value = (avg) / max(0.1, price / cat_median_price)
    else:
        value = avg
    dietary = (1 if veg_match else 0) + (1 if spicy_match else 0)
    w1, w2, w3, w4, w5, w6 = weights
    return w1 * avg + w2 * recency + w3 * volume + w4 * value + w5 * dietary - w6 * var_pen


@dataclass
class Evidence:
    text: str
    source: str | None
    url: str | None
    date: dt.date | None
    sentiment: float | None


@dataclass
class ScoredDish:
    name: str
    price: float | None
    section: str | None
    score: float
    why: Dict[str, Any]
    evidence: List[Evidence]
