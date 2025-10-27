from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Paths:
    base: Path = Path.cwd()
    data: Path = base / "data"
    storage: Path = base / ".ragmenu"
    chroma: Path = storage / "chroma"


class Collections:
    reviews = "reviews"
    dishes = "dishes"


DEFAULT_EMBEDDING_MODEL = "intfloat/e5-base-v2"
DEFAULT_TOP_K = 40
RECENT_MONTHS = 18


Paths.storage.mkdir(parents=True, exist_ok=True)
Paths.chroma.mkdir(parents=True, exist_ok=True)
