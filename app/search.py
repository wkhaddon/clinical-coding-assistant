"""Local lexical search over a normalized Norwegian ICD-10 code list."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
import csv

_TOKEN_RE = re.compile(r"[a-z0-9æøå]+", re.IGNORECASE)


def normalize(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", (text or "").lower())
    return _TOKEN_RE.findall(text)


@dataclass(frozen=True)
class Code:
    code: str
    title: str
    extra: str = ""

    @property
    def searchable_text(self) -> str:
        return f"{self.code} {self.title} {self.extra}"


def load_codes(path: str | Path) -> list[Code]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        return [Code(r["code"].strip(), r["title"].strip(), r.get("extra", "").strip())
                for r in rows if r.get("code", "").strip() and r.get("title", "").strip()]


def search(query: str, codes: list[Code], limit: int = 5) -> list[tuple[Code, int, list[str]]]:
    """Simple explainable lexical ranker; scores are not probabilities or clinical confidence."""
    terms = list(dict.fromkeys(normalize(query)))
    if not terms:
        return []
    hits = []
    for item in codes:
        title_terms = set(normalize(item.title))
        all_terms = set(normalize(item.searchable_text))
        matched = [term for term in terms if term in all_terms or any(t.startswith(term) for t in all_terms)]
        if not matched:
            continue
        score = sum(4 if term in title_terms else 1 for term in matched)
        if item.code.lower() in query.lower():
            score += 8
        hits.append((item, score, matched))
    return sorted(hits, key=lambda hit: (-hit[1], hit[0].code))[:limit]
