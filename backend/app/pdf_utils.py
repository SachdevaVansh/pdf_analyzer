from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional

from PyPDF2 import PdfReader

STOPWORDS = {
    "the",
    "and",
    "that",
    "with",
    "have",
    "this",
    "from",
    "shall",
    "will",
    "been",
    "into",
    "which",
    "their",
    "about",
    "after",
    "hereby",
    "thereof",
    "therein",
    "herein",
    "upon",
    "such",
    "only",
    "your",
    "here",
    "what",
    "when",
    "who",
    "does",
    "done",
    "over",
    "into",
}


def normalize_whitespace(text: str) -> str:
    """Collapse whitespace to simplify downstream matching."""

    return re.sub(r"\s+", " ", text or "").strip()


def extract_pages(pdf_path: Path) -> List[Dict[str, object]]:
    """Return normalized text per page along with cumulative char offsets."""

    reader = PdfReader(str(pdf_path))
    pages: List[Dict[str, object]] = []
    char_base = 0

    for idx, page in enumerate(reader.pages):
        raw_text = page.extract_text() or ""
        text = normalize_whitespace(raw_text)
        pages.append(
            {
                "page_number": idx + 1,
                "text": text,
                "char_base": char_base,
            }
        )
        char_base += len(text)

    return pages


def build_keywords(pointer: str) -> List[str]:
    words = re.findall(r"\b\w+\b", pointer.lower())
    return [word for word in words if len(word) > 3 and word not in STOPWORDS]


def _score_page(page_text: str, keywords: List[str]) -> Dict[str, Optional[int]]:
    lowered = page_text.lower()
    score = 0
    chosen_idx: Optional[int] = None
    hits: List[tuple[int, int]] = []

    for order, keyword in enumerate(keywords):
        idx = lowered.find(keyword)
        if idx != -1:
            score += 1
            hits.append((order, idx))

    if hits:
        # Prefer the earliest keyword in the pointer order, then earliest occurrence on the page
        _, chosen_idx = min(hits, key=lambda item: (item[0], item[1]))

    return {"score": score, "first_idx": chosen_idx}


def select_snippet(pages: List[Dict[str, object]], pointer: str) -> Dict[str, object]:
    keywords = build_keywords(pointer)
    best_result: Optional[Dict[str, object]] = None

    for page in pages:
        text = page["text"]  # type: ignore[index]
        if not text:
            continue

        page_score = _score_page(text, keywords) if keywords else {"score": 0, "first_idx": None}
        snippet_start = page_score["first_idx"] if page_score["first_idx"] is not None else 0

        window_start = max(0, snippet_start - 80)
        window_end = min(len(text), snippet_start + 220)
        snippet = text[window_start:window_end].strip()

        result = {
            "snippet": snippet,
            "page_number": page["page_number"],
            "char_start": page["char_base"] + window_start,
            "char_end": page["char_base"] + window_start + len(snippet),
            "score": page_score["score"],
        }

        if best_result is None:
            best_result = result
        else:
            if result["score"] > best_result["score"]:
                best_result = result
            elif result["score"] == best_result["score"] and len(result["snippet"]) < len(best_result["snippet"]):
                best_result = result

    if best_result is None:
        # Fallback to empty doc scenario
        best_result = {
            "snippet": "",
            "page_number": None,
            "char_start": 0,
            "char_end": 0,
            "score": 0,
        }

    return best_result
