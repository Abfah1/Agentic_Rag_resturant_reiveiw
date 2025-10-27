from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Optional
import re
from unidecode import unidecode


@dataclass
class Dish:
    dish_id: str
    name: str
    section: str | None
    description: str | None
    price: float | None
    tags: List[str]


PRICE_PAT = re.compile(r"\$?\s*(\d+[\.]\d{0,2})")


def parse_price(text: str) -> Optional[float]:
    m = PRICE_PAT.search(text)
    if not m:
        return None
    try:
        return float(m.group(1))
    except Exception:
        return None


def parse_markdown_menu(md: str) -> List[Dish]:
    lines = [unidecode(l).strip() for l in md.splitlines()]
    section = None
    dishes: List[Dish] = []
    idx = 0
    for i, line in enumerate(lines):
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        # pattern: "1. Dish Name - $12" then next line description
        m = re.match(r"^\d+\.?\s*(.+?)\s*-\s*\$?(\d+[\.]\d{0,2})\s*$", line)
        if m:
            name = m.group(1).strip()
            price = float(m.group(2))
            # try next line for description
            desc = None
            if i + 1 < len(lines) and lines[i + 1] and not lines[i + 1].startswith("## "):
                desc = lines[i + 1]
            idx += 1
            dishes.append(
                Dish(
                    dish_id=f"dish_{idx}",
                    name=name,
                    section=section,
                    description=desc,
                    price=price,
                    tags=derive_tags(name, desc),
                )
            )
    return dishes


def derive_tags(name: str, description: str | None) -> List[str]:
    text = f"{name} {description or ''}".lower()
    tags = []
    rules = {
        "vegetarian": ["paneer", "veg", "vegetarian", "tomato", "mozzarella", "cheese", "salad"],
        "vegan": ["vegan", "plant"],
        "gluten-free": ["gluten-free", "no gluten", "gf"],
        "spicy": ["spicy", "chili", "pepper", "arrabbiata"],
        "seafood": ["fish", "shrimp", "calamari", "branzino"],
        "chicken": ["chicken", "pollo"],
        "beef": ["beef", "veal", "osso buco"],
    }
    for tag, kws in rules.items():
        if any(k in text for k in kws):
            tags.append(tag)
    return tags


def ocr_menu_image(path: str | Path) -> str:
    try:
        from paddleocr import PaddleOCR  # type: ignore
    except Exception as e:
        raise RuntimeError(
            "PaddleOCR is not installed. Install with 'pip install paddleocr' or provide a Markdown menu."
        ) from e
    ocr = PaddleOCR(use_angle_cls=True, lang="en")
    result = ocr.ocr(str(path), cls=True)
    lines: List[str] = []
    for page in result:
        for line in page:
            lines.append(line[1][0])
    return "\n".join(lines)


def load_menu(menu_path: str | Path) -> List[Dish]:
    p = Path(menu_path)
    if not p.exists():
        raise FileNotFoundError(p)
    if p.suffix.lower() in {".md", ".txt"}:
        md = p.read_text(encoding="utf-8", errors="ignore")
        return parse_markdown_menu(md)
    elif p.suffix.lower() in {".jpg", ".jpeg", ".png", ".pdf"}:
        text = ocr_menu_image(p)
        return parse_markdown_menu(text)
    else:
        raise ValueError(f"Unsupported menu file type: {p.suffix}")
