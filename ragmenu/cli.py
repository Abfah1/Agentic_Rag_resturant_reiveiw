from __future__ import annotations

import json
from pathlib import Path
from typing import Optional
import click
from tabulate import tabulate

from .config import Collections
from .menu_ingest import load_menu
from .review_ingest import ingest_reviews
from .agent import rank_dishes


@click.group()
def ragmenu():
    """Local RAG for restaurant menus and reviews."""


@ragmenu.command()
@click.option("--reviews", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True,
              help="CSV/JSON/JSONL with columns: review_id,text,rating,date,source,url")
@click.option("--no-sentiment", is_flag=True, default=False, help="Skip running a sentiment model.")
def index_reviews(reviews: Path, no_sentiment: bool):
    cnt = ingest_reviews(reviews, collection=Collections.reviews, do_sentiment=not no_sentiment)
    click.echo(f"Indexed {cnt} review chunks into Chroma collection '{Collections.reviews}'.")


@ragmenu.command()
@click.option("--menu", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True,
              help="Menu file (.md/.txt or image/pdf for OCR)")
@click.option("--top", type=int, default=5, help="Number of dish recommendations to show")
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=None,
              help="Optional JSON output path for recommendations")
def recommend(menu: Path, top: int, out: Optional[Path]):
    dishes = load_menu(menu)
    results = rank_dishes(dishes, top_n=top)
    rows = []
    for r in results:
        rows.append([
            r.name,
            r.section or "",
            f"${r.price:.2f}" if r.price is not None else "",
            f"{r.score:.3f}",
            ", ".join(r.why.get("tags", []) or []),
            len(r.evidence),
        ])
    click.echo(tabulate(rows, headers=["Dish", "Section", "Price", "Score", "Tags", "Citations"]))

    # print evidence succinctly
    for r in results:
        click.echo("\n---")
        click.echo(f"{r.name} ({r.section or ''}) - Score {r.score:.3f}")
        for ev in r.evidence:
            src = f" [{ev.source}]" if ev.source else ""
            date = f" {ev.date.isoformat()}" if ev.date else ""
            url = f"\n{ev.url}" if ev.url else ""
            click.echo(f"• {ev.text}{src}{date}{url}")

    if out:
        payload = [
            {
                "name": r.name,
                "section": r.section,
                "price": r.price,
                "score": r.score,
                "why": r.why,
                "evidence": [
                    {"text": e.text, "source": e.source, "url": e.url, "date": e.date.isoformat() if e.date else None}
                    for e in r.evidence
                ],
            }
            for r in results
        ]
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        click.echo(f"Wrote recommendations to {out}")


if __name__ == "__main__":
    ragmenu()
