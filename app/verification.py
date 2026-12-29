"""Basic integrity checks for downloaded PDF files."""
from __future__ import annotations

import hashlib
from pathlib import Path

from pypdf import PdfReader


def verify_pdf(path: str | Path) -> dict:
    file_path = Path(path)
    if not file_path.is_file():
        return {"valid": False, "reason": "file_not_found"}

    data = file_path.read_bytes()
    if not data.startswith(b"%PDF-"):
        return {"valid": False, "reason": "missing_pdf_header"}
    if b"%%EOF" not in data[-2048:]:
        return {"valid": False, "reason": "missing_eof_marker"}

    try:
        pages = len(PdfReader(str(file_path), strict=True).pages)
    except Exception as exc:
        return {"valid": False, "reason": "pdf_parse_error", "detail": str(exc)}

    return {
        "valid": pages > 0,
        "reason": None if pages > 0 else "empty_pdf",
        "pages": pages,
        "size_bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
