from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class Snippet(BaseModel):
    text: str = Field(..., description="Snippet text extracted from the PDF")
    page_number: Optional[int] = Field(None, description="1-based page index where snippet was found")
    char_start: int = Field(..., description="Start character offset within the document")
    char_end: int = Field(..., description="End character offset within the document")


class PointerResult(BaseModel):
    pointer: str
    snippets: List[Snippet]
    rationale: str


class AnalyzeResponse(BaseModel):
    file_name: str
    stored_path: str
    results: List[PointerResult]
