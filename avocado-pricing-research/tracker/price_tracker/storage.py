"""CSV storage for PriceRow records (append-only, idempotent)."""

from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import Iterable, List

from .models import CSV_FIELDNAMES, PriceRow

log = logging.getLogger(__name__)


def _key(row: dict) -> tuple:
    return (
        row.get("date"), row.get("source"), row.get("market"),
        row.get("city") or "", row.get("origin") or "",
        row.get("grade") or "", str(row.get("size_count") or ""),
        row.get("pack") or "",
    )


def _ensure_header(path: Path) -> None:
    if path.exists() and path.stat().st_size > 0:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=CSV_FIELDNAMES).writeheader()


def existing_keys(path: Path) -> set:
    if not path.exists():
        return set()
    with path.open("r", newline="", encoding="utf-8") as f:
        return {_key(r) for r in csv.DictReader(f)}


def append_rows(path: Path, rows: Iterable[PriceRow]) -> int:
    rows = list(rows)
    if not rows:
        return 0
    _ensure_header(path)
    keys = existing_keys(path)
    written = 0
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
        for r in rows:
            d = r.to_csv_row()
            if _key(d) in keys:
                log.info("skip dup: %s", _key(d))
                continue
            w.writerow({k: d.get(k, "") for k in CSV_FIELDNAMES})
            keys.add(_key(d))
            written += 1
    return written


def read_all(path: Path) -> List[dict]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def default_log_path() -> Path:
    return Path(__file__).resolve().parents[1] / "data" / "price_log.csv"
