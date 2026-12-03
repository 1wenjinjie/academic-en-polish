#!/usr/bin/env python3
"""Apply run-preserving paragraph edits to a .docx file, outputting clean and/or Track-Changes copies.

Uses Python standard library only (xml.etree.ElementTree + zipfile + difflib) while preserving
original OOXML namespace prefixes, tables, figures, styles, and inline rich runs (bold, italic,
subscript, superscript).

Usage:
    # 1. Export 1-based non-empty body paragraphs (skipping tables and References by default)
    python apply_docx.py input.docx --export-paragraphs paras.json

    # 2. Apply edits from JSON mapping {"7": "Revised paragraph 7...", "12": "..."}
    python apply_docx.py input.docx --edits edits.json --out polished.docx --tracked polished_tracked.docx
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import difflib
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from _docx_io import read_docx_paragraphs

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"
W = f"{{{W_NS}}}"
_TOKEN_RE = re.compile(r"\s+|[A-Za-z0-9_]+|[^\sA-Za-z0-9_]")


def _register_original_namespaces(xml_bytes: bytes) -> None:
    seen: dict[str, str] = {}
    for _, (prefix, uri) in ET.iterparse(io.BytesIO(xml_bytes), events=("start-ns",)):
        if uri not in seen:
            seen[uri] = prefix
            ET.register_namespace(prefix, uri)
    if W_NS not in seen:
        ET.register_namespace("w", W_NS)


def _rpr_key(rpr: ET.Element | None) -> bytes:
    return b"" if rpr is None else ET.tostring(rpr, encoding="utf-8")


def _is_special_rpr(rpr: ET.Element | None) -> bool:
    if rpr is None:
        return False
    b = rpr.find(f"{W}b")
    i = rpr.find(f"{W}i")
    va = rpr.find(f"{W}vertAlign")
    if b is not None and b.attrib.get(f"{W}val", "1") not in ("0", "false"):
        return True
    if i is not None and i.attrib.get(f"{W}val", "1") not in ("0", "false"):
        return True
    return va is not None


def _extract_char_rprs(p_elem: ET.Element) -> tuple[str, list[ET.Element | None], ET.Element | None]:
    chars: list[str] = []
    rprs: list[ET.Element | None] = []
    base_rpr: ET.Element | None = None
    for r in p_elem.findall(f"./{W}r"):
        rpr = r.find(f"{W}rPr")
        text = "".join(t.text or "" for t in r.findall(f"{W}t"))
        if not text:
            continue
        if base_rpr is None and not _is_special_rpr(rpr):
            base_rpr = copy.deepcopy(rpr) if rpr is not None else None
        for ch in text:
            chars.append(ch)
            rprs.append(rpr)
    if base_rpr is None:
        first_r = p_elem.find(f"./{W}r")
        if first_r is not None:
            rpr = first_r.find(f"{W}rPr")
            base_rpr = copy.deepcopy(rpr) if rpr is not None else None
    return "".join(chars), rprs, base_rpr


def _make_run(text: str, rpr: ET.Element | None, deleted: bool = False) -> ET.Element:
    r = ET.Element(f"{W}r")
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    t = ET.SubElement(r, f"{W}delText" if deleted else f"{W}t")
    if text[:1].isspace() or text[-1:].isspace() or "  " in text:
        t.set(f"{{{XML_NS}}}space", "preserve")
    t.text = text
    return r


def _emit_coalesced(parent: ET.Element, pairs: list[tuple[str, ET.Element | None]], deleted: bool = False) -> None:
    if not pairs:
        return
    buf = [pairs[0][0]]
    cur = pairs[0][1]
    ck = _rpr_key(cur)
    for ch, rpr in pairs[1:]:
        k = _rpr_key(rpr)
        if k == ck:
            buf.append(ch)
        else:
            parent.append(_make_run("".join(buf), cur, deleted=deleted))
            buf, cur, ck = [ch], rpr, k
    parent.append(_make_run("".join(buf), cur, deleted=deleted))


def _rewrite_paragraph(
    p_elem: ET.Element,
    new_text: str,
    tracked: bool,
    rev_counter: list[int],
    author: str,
    rev_date: str,
) -> None:
    old_text, old_rprs, base_rpr = _extract_char_rprs(p_elem)
    old_toks: list[str] = []
    old_tok_rprs: list[list[ET.Element | None]] = []
    for m in _TOKEN_RE.finditer(old_text):
        old_toks.append(m.group(0))
        old_tok_rprs.append(old_rprs[m.start():m.end()])
    new_toks = _TOKEN_RE.findall(new_text)

    special_lookup: dict[str, list[ET.Element | None]] = {}
    for tok, tr in zip(old_toks, old_tok_rprs):
        if any(_is_special_rpr(x) for x in tr):
            special_lookup.setdefault(tok, tr)

    sm = difflib.SequenceMatcher(None, old_toks, new_toks, autojunk=False)
    pPr = p_elem.find(f"{W}pPr")
    for child in list(p_elem):
        if child is not pPr:
            p_elem.remove(child)

    def _old_chars(i1: int, i2: int) -> list[tuple[str, ET.Element | None]]:
        return [(ch, rpr) for idx in range(i1, i2) for ch, rpr in zip(old_toks[idx], old_tok_rprs[idx])]

    def _new_chars(tok_slice: list[str]) -> list[tuple[str, ET.Element | None]]:
        out: list[tuple[str, ET.Element | None]] = []
        for idx_t, tok in enumerate(tok_slice):
            next_ns = next((t for t in tok_slice[idx_t + 1:] if not t.isspace()), "")
            is_stat = tok in ("n", "p", "q", "r", "k", "t", "s") and next_ns == "=" and tok in special_lookup
            is_named_special = len(tok) >= 4 and tok in special_lookup
            if is_stat or is_named_special:
                for ch, rpr in zip(tok, special_lookup[tok]):
                    out.append((ch, rpr))
            else:
                for ch in tok:
                    out.append((ch, base_rpr))
        return out

    if not tracked:
        all_chars: list[tuple[str, ET.Element | None]] = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                all_chars.extend(_old_chars(i1, i2))
            elif tag in ("insert", "replace"):
                all_chars.extend(_new_chars(new_toks[j1:j2]))
        _emit_coalesced(p_elem, all_chars, deleted=False)
        return

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            _emit_coalesced(p_elem, _old_chars(i1, i2), deleted=False)
        elif tag == "delete":
            rev_counter[0] += 1
            el = ET.SubElement(
                p_elem, f"{W}del", {f"{W}id": str(rev_counter[0]), f"{W}author": author, f"{W}date": rev_date}
            )
            _emit_coalesced(el, _old_chars(i1, i2), deleted=True)
        elif tag == "insert":
            rev_counter[0] += 1
            el = ET.SubElement(
                p_elem, f"{W}ins", {f"{W}id": str(rev_counter[0]), f"{W}author": author, f"{W}date": rev_date}
            )
            _emit_coalesced(el, _new_chars(new_toks[j1:j2]), deleted=False)
        elif tag == "replace":
            rev_counter[0] += 1
            d = ET.SubElement(
                p_elem, f"{W}del", {f"{W}id": str(rev_counter[0]), f"{W}author": author, f"{W}date": rev_date}
            )
            _emit_coalesced(d, _old_chars(i1, i2), deleted=True)
            rev_counter[0] += 1
            ins = ET.SubElement(
                p_elem, f"{W}ins", {f"{W}id": str(rev_counter[0]), f"{W}author": author, f"{W}date": rev_date}
            )
            _emit_coalesced(ins, _new_chars(new_toks[j1:j2]), deleted=False)


def _special_signature(path: Path) -> dict[int, list[tuple[bytes, str]]]:
    out: dict[int, list[tuple[bytes, str]]] = {}
    with zipfile.ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    body = root.find(f"{W}body")
    if body is None:
        return out
    pno = 0
    for child in body:
        if child.tag != f"{W}p":
            continue
        txt = "".join(e.text for e in child.iter() if e.tag == f"{W}t" and e.text).strip()
        if not txt:
            continue
        pno += 1
        items: list[tuple[bytes, str]] = []
        for r in child.findall(f"./{W}r"):
            rpr = r.find(f"{W}rPr")
            rt = "".join(t.text or "" for t in r.findall(f"{W}t"))
            if rt and _is_special_rpr(rpr):
                items.append((_rpr_key(rpr), rt))
        out[pno] = items
    return out


def apply_edits(
    src: Path,
    dst: Path,
    edits: dict[int, str],
    tracked: bool,
    author: str,
    rev_date: str,
) -> int:
    with zipfile.ZipFile(src, "r") as zin:
        doc_bytes = zin.read("word/document.xml")
        _register_original_namespaces(doc_bytes)
        root = ET.fromstring(doc_bytes)
        body = root.find(f"{W}body")
        if body is None:
            raise ValueError("Invalid .docx: missing w:body")

        pno = 0
        applied = 0
        rev_counter = [100]
        for child in body:
            if child.tag != f"{W}p":
                continue
            txt = "".join(e.text for e in child.iter() if e.tag == f"{W}t" and e.text).strip()
            if not txt:
                continue
            pno += 1
            if pno in edits:
                _rewrite_paragraph(child, edits[pno], tracked=tracked, rev_counter=rev_counter, author=author, rev_date=rev_date)
                applied += 1

        missing = sorted(set(edits) - set(range(1, pno + 1)))
        if missing:
            raise ValueError(f"Paragraph index(es) out of range (max P{pno}): {missing}")

        new_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        dst.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                zout.writestr(item, new_xml if item.filename == "word/document.xml" else zin.read(item.filename))
    return applied


def main() -> int:
    ap = argparse.ArgumentParser(description="Export paragraphs or apply run-preserving edits to a .docx file.")
    ap.add_argument("input", type=Path, help="Source .docx file (never overwritten)")
    ap.add_argument("--export-paragraphs", type=Path, help="Write 1-based paragraph map JSON and exit")
    ap.add_argument("--include-references", action="store_true", help="Include References when exporting paragraphs")
    ap.add_argument("--edits", type=Path, help="JSON file mapping 1-based paragraph numbers (str/int) to new text")
    ap.add_argument("--out", type=Path, help="Output path for clean polished .docx")
    ap.add_argument("--tracked", type=Path, help="Output path for native Word Track-Changes .docx")
    ap.add_argument("--author", default="Academic-EN-Polish", help="Track-Changes author label")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    if not args.input.is_file():
        print(f"File not found: {args.input}", file=sys.stderr)
        return 2

    if args.export_paragraphs:
        paras, ref_cut = read_docx_paragraphs(args.input, include_references=args.include_references)
        payload = {
            "source": str(args.input.name),
            "paragraph_count": len(paras),
            "references_skipped_from": ref_cut,
            "paragraphs": {str(i): p for i, p in enumerate(paras, 1)},
        }
        args.export_paragraphs.parent.mkdir(parents=True, exist_ok=True)
        args.export_paragraphs.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Exported {len(paras)} paragraphs (ref_cut={ref_cut}) to {args.export_paragraphs}")
        return 0

    if not args.edits or (not args.out and not args.tracked):
        print("Specify --export-paragraphs, or provide --edits with --out and/or --tracked.", file=sys.stderr)
        return 2

    raw_edits = json.loads(args.edits.read_text(encoding="utf-8-sig"))
    if isinstance(raw_edits, dict) and "edits" in raw_edits and isinstance(raw_edits["edits"], dict):
        raw_edits = raw_edits["edits"]
    edits = {int(k): str(v) for k, v in raw_edits.items()}

    src_res = args.input.resolve()
    for dst in (args.out, args.tracked):
        if dst and dst.resolve() == src_res:
            print("Refusing to overwrite the source .docx in place; write to a new output path.", file=sys.stderr)
            return 2

    rev_date = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if args.out:
        n = apply_edits(args.input, args.out, edits, tracked=False, author=args.author, rev_date=rev_date)
        src_sig = _special_signature(args.input)
        out_sig = _special_signature(args.out)
        fmt_diffs = [p for p in edits if src_sig.get(p) != out_sig.get(p)]
        print(f"Wrote clean copy: {args.out} ({n} paragraphs edited)")
        if fmt_diffs:
            print(f"[WARNING] Rich-formatting diff detected in paragraph(s): {fmt_diffs}")
        else:
            print("[OK] All bold/italic/subscript/superscript runs preserved 100%.")

    if args.tracked:
        n = apply_edits(args.input, args.tracked, edits, tracked=True, author=args.author, rev_date=rev_date)
        print(f"Wrote Track-Changes copy: {args.tracked} ({n} paragraphs edited)")
        if args.out:
            p_clean, _ = read_docx_paragraphs(args.out, include_references=True)
            p_trk, _ = read_docx_paragraphs(args.tracked, include_references=True)
            if p_clean == p_trk:
                print("[OK] Accepting all Track Changes matches the clean copy 100%.")
            else:
                print("[WARNING] Track-Changes accepted text differs from clean copy.")
                return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
