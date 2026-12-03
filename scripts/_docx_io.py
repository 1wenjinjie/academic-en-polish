#!/usr/bin/env python3
"""Minimal stdlib .docx body-paragraph reader for scan.py and diffcheck.py."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

_W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_REF_HEADING = re.compile(r"^(?:\d+\.?\s*)?(references|bibliography|works cited)\s*$", re.IGNORECASE)


def _para_text(p_elem: ET.Element) -> str:
    parts: list[str] = []
    for elem in p_elem.iter():
        tag = elem.tag
        if tag == f"{_W_NS}t" and elem.text:
            parts.append(elem.text)
        elif tag == f"{_W_NS}tab":
            parts.append("\t")
        elif tag in (f"{_W_NS}br", f"{_W_NS}cr"):
            parts.append(" ")
    return "".join(parts).strip()


def read_docx_paragraphs(path: Path, include_references: bool = False) -> tuple[list[str], int | None]:
    """Return (non-empty body paragraphs, 1-based paragraph index where References was cut or None).

    Skips tables (<w:tbl>) and tracked deletions (<w:delText>).
    """
    with zipfile.ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))

    body = root.find(f"{_W_NS}body")
    if body is None:
        return [], None

    paras: list[str] = []
    ref_cut: int | None = None
    for child in body:
        if child.tag != f"{_W_NS}p":
            continue
        text = _para_text(child)
        if not text:
            continue
        if not include_references and _REF_HEADING.match(text):
            ref_cut = len(paras) + 1
            break
        paras.append(text)
    return paras, ref_cut
