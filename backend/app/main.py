from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from . import pdf_utils
from .schemas import AnalyzeResponse, PointerResult, Snippet

BASE_DIR = Path(__file__).resolve().parents[1]
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="PDF Facts Analyzer", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _save_upload(file: UploadFile) -> Path:
    suffix = Path(file.filename or "uploaded.pdf").suffix or ".pdf"
    unique_name = f"{int(time.time())}-{uuid.uuid4().hex}{suffix}"
    destination = UPLOAD_DIR / unique_name

    contents = file.file.read()
    destination.write_bytes(contents)
    file.file.close()
    return destination


def _build_rationale(pointer: str, snippet: Snippet) -> str:
    if not snippet.text:
        return "No matching text could be identified for this pointer in the PDF."

    if snippet.page_number is None:
        return "Snippet returned without a specific page reference."

    return (
        "Snippet selected based on keyword overlap between the pointer and page "
        f"{snippet.page_number}."
    )


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_pdf(
    file: UploadFile = File(...),
    pointers: str = Form(..., description="JSON array of textual instructions"),
):
    try:
        pointer_list = json.loads(pointers)
    except json.JSONDecodeError as exc:  # pragma: no cover - defensive
        raise HTTPException(status_code=400, detail="Pointers must be valid JSON") from exc

    if not isinstance(pointer_list, list) or not all(isinstance(p, str) for p in pointer_list):
        raise HTTPException(status_code=400, detail="Pointers must be a JSON array of strings")

    stored_file = _save_upload(file)
    pages = pdf_utils.extract_pages(stored_file)

    results: List[PointerResult] = []
    for pointer in pointer_list:
        snippet_info = pdf_utils.select_snippet(pages, pointer)
        snippet = Snippet(
            text=snippet_info["snippet"],
            page_number=snippet_info["page_number"],
            char_start=int(snippet_info["char_start"]),
            char_end=int(snippet_info["char_end"]),
        )
        results.append(
            PointerResult(
                pointer=pointer,
                snippets=[snippet],
                rationale=_build_rationale(pointer, snippet),
            )
        )

    relative_path = stored_file.relative_to(BASE_DIR)
    return AnalyzeResponse(file_name=file.filename or stored_file.name, stored_path=str(relative_path), results=results)


@app.get("/health")
def health_check():
    return {"status": "ok"}
