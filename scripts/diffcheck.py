#!/usr/bin/env python3
"""Verify hard invariants and rewrite guardrails between original and polished text.

Usage:
    python diffcheck.py before.tex after.tex [--format md|text]

Checks:
  - Numbers (integers, decimals, percentages, scientific notation)
  - LaTeX keys: \\cite*{...}, \\ref{...}, \\eqref{...}, \\label{...}, \\autoref{...}
  - Plain/Markdown citations: [1], [3, 7], (Smith et al., 2020)
  - LaTeX equations ($...$, $$...$$, \\(...\\), \\[...\\], equation/align envs)
  - Prose em/en-dashes remaining in after (preserving numeric range en-dashes)
  - Approximate word-level change rate (>25% warning, >50% stop guard)

Exit codes:
  0 — all hard invariants intact and zero prose em-dashes
  1 — hard invariant drift or residual prose em-dash detected
  2 — usage / I/O error
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from collections import Counter
from pathlib import Path

from _docx_io import read_docx_paragraphs

_COMMENT = re.compile(r"(?m)(?<!\\)%.*$")
_NUM = re.compile(
    r"(?<![A-Za-z0-9_])(?:(?<![A-Za-z0-9_\-])-(?=\d))?\d+(?:[.,]\d+)*(?:[eE][+-]?\d+)?(?:\s*\\?%)?(?![A-Za-z0-9_])"
)
_TEX_KEY = re.compile(r"\\(?:cite[a-zA-Z]*|ref|eqref|label|autoref)(?:\s*\[[^\]]*\])*\{([^}]*)\}")
_NUM_CITE = re.compile(r"\[(\d+(?:\s*[,–\-]\s*\d+)*)\]")
_AUTHOR_YEAR = re.compile(
    r"\(([A-Z][A-Za-z\-]+(?:\s+(?:et al\.|&\s+[A-Z][A-Za-z\-]+))?,\s*(?:19|20)\d{2}[a-z]?(?:;\s*[A-Z][A-Za-z\-]+(?:\s+(?:et al\.|&\s+[A-Z][A-Za-z\-]+))?,\s*(?:19|20)\d{2}[a-z]?)*)\)"
)
_MATH_INLINE = re.compile(r"(?<!\\)\$[^$\n]+?\$|\\\([^\n]+?\\\)")
_MATH_DISPLAY = re.compile(r"\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]")
_MATH_ENV = re.compile(r"\\begin\{(equation|align\*?|gather\*?|math)\}[\s\S]*?\\end\{\1\}", re.M)
_PROSE_DASH = re.compile(r"—|(?<!-)---(?!-)|\s--\s|\s–\s")
_CODE_FENCE = re.compile(r"```[\s\S]*?```")


def _clean_comments(text: str, is_tex: bool) -> str:
    return _COMMENT.sub("", text) if is_tex else text


def _strip_code_and_math(text: str, is_tex: bool) -> str:
    t = _clean_comments(text, is_tex)
    t = _CODE_FENCE.sub(" ", t)
    t = _MATH_ENV.sub(" ", t)
    t = _MATH_DISPLAY.sub(" ", t)
    t = _MATH_INLINE.sub(" ", t)
    t = re.sub(r"`[^`]+`", " ", t)
    return t


def extract_numbers(text: str, is_tex: bool) -> Counter[str]:
    return Counter(_NUM.findall(_clean_comments(text, is_tex)))


def extract_tex_keys(text: str, is_tex: bool) -> Counter[str]:
    cleaned = _clean_comments(text, is_tex)
    return Counter(k.strip() for grp in _TEX_KEY.findall(cleaned) for k in grp.split(",") if k.strip())


def extract_text_citations(text: str, is_tex: bool) -> Counter[str]:
    cleaned = _strip_code_and_math(text, is_tex)
    cites: list[str] = []
    for m in _NUM_CITE.findall(cleaned):
        cites.append(f"[{re.sub(r'\\s+', '', m)}]")
    for m in _AUTHOR_YEAR.findall(cleaned):
        cites.append(f"({re.sub(r'\\s+', ' ', m.strip())})")
    return Counter(cites)


def extract_equations(text: str, is_tex: bool) -> list[str]:
    cleaned = _clean_comments(text, is_tex)
    eqs: list[str] = []
    eqs += [m.group(0).strip() for m in _MATH_ENV.finditer(cleaned)]
    stripped = _MATH_ENV.sub(" ", cleaned)
    eqs += [m.group(0).strip() for m in _MATH_DISPLAY.finditer(stripped)]
    stripped = _MATH_DISPLAY.sub(" ", stripped)
    eqs += [m.group(0).strip() for m in _MATH_INLINE.finditer(stripped)]
    return eqs


def count_prose_dashes(text: str, is_tex: bool) -> int:
    return len(_PROSE_DASH.findall(_strip_code_and_math(text, is_tex)))


def word_change_rate(before: str, after: str, is_tex_b: bool, is_tex_a: bool) -> float:
    wb = re.findall(r"[A-Za-z0-9]+", _strip_code_and_math(before, is_tex_b).lower())
    wa = re.findall(r"[A-Za-z0-9]+", _strip_code_and_math(after, is_tex_a).lower())
    if not wb and not wa:
        return 0.0
    ratio = difflib.SequenceMatcher(None, wb, wa).ratio()
    return round((1.0 - ratio) * 100.0, 1)


def compare(before: str, after: str, is_tex_b: bool = False, is_tex_a: bool = False) -> tuple[list[dict], dict]:
    issues: list[dict] = []

    def diff_counters(cb: Counter[str], ca: Counter[str], cat: str):
        for val, cnt in cb.items():
            if ca[val] < cnt:
                issues.append({"status": "REMOVED", "cat": cat, "value": val, "before": cnt, "after": ca[val]})
        for val, cnt in ca.items():
            if cb[val] < cnt:
                issues.append({"status": "ADDED", "cat": cat, "value": val, "before": cb[val], "after": cnt})

    diff_counters(extract_numbers(before, is_tex_b), extract_numbers(after, is_tex_a), "number")
    diff_counters(extract_tex_keys(before, is_tex_b), extract_tex_keys(after, is_tex_a), "tex_key")
    diff_counters(extract_text_citations(before, is_tex_b), extract_text_citations(after, is_tex_a), "citation")

    eb = Counter(extract_equations(before, is_tex_b))
    ea = Counter(extract_equations(after, is_tex_a))
    diff_counters(eb, ea, "equation")

    dashes_before = count_prose_dashes(before, is_tex_b)
    dashes_after = count_prose_dashes(after, is_tex_a)
    if dashes_after > 0:
        issues.append({
            "status": "RESIDUAL",
            "cat": "prose_dash",
            "value": "em/en-dash in prose",
            "before": dashes_before,
            "after": dashes_after,
        })

    rate = word_change_rate(before, after, is_tex_b, is_tex_a)
    meta = {
        "change_rate": rate,
        "dashes_before": dashes_before,
        "dashes_after": dashes_after,
        "words_before": len(re.findall(r"[A-Za-z0-9]+", _strip_code_and_math(before, is_tex_b))),
        "words_after": len(re.findall(r"[A-Za-z0-9]+", _strip_code_and_math(after, is_tex_a))),
    }
    return issues, meta


def render_md(issues: list[dict], meta: dict, before_p: str, after_p: str) -> str:
    rate = meta["change_rate"]
    rate_note = "STOP (>50%)" if rate > 50 else ("WARNING (>25%)" if rate > 25 else "OK")
    out = [
        f"## Invariant Check: `{before_p}` -> `{after_p}`",
        "",
        f"- Words: {meta['words_before']} -> {meta['words_after']} | Approx. change rate: **{rate}%** ({rate_note})",
        f"- Prose em/en-dashes: {meta['dashes_before']} -> **{meta['dashes_after']}**",
        "",
    ]
    if not issues:
        out.append("[OK] All protected invariants intact and zero prose em-dashes remaining.")
        return "\n".join(out)

    out += ["| Status | Category | Value | Count |", "|---|---|---|---|"]
    for i in issues:
        val = i["value"][:72]
        out.append(f"| [{i['status']}] | {i['cat']} | `{val}` | {i['before']} -> {i['after']} |")
    out.append("")
    out.append("[WARNING] Review flagged drift before adopting rewrite.")
    return "\n".join(out)


def render_text(issues: list[dict], meta: dict, before_p: str, after_p: str) -> str:
    rate = meta["change_rate"]
    rate_note = "STOP (>50%)" if rate > 50 else ("WARNING (>25%)" if rate > 25 else "OK")
    out = [
        f"diffcheck: {before_p} -> {after_p}",
        f"  words={meta['words_before']}->{meta['words_after']}  change_rate={rate}% ({rate_note})  "
        f"prose_dashes={meta['dashes_before']}->{meta['dashes_after']}",
    ]
    if not issues:
        out.append("  [OK] All protected invariants intact and zero prose em-dashes remaining.")
        return "\n".join(out)
    for i in issues:
        out.append(f"  [{i['status']}] {i['cat']}: {i['value'][:72]!r} ({i['before']} -> {i['after']})")
    return "\n".join(out)


def _read_text(path: Path, include_references: bool) -> str:
    if path.suffix.lower() == ".docx":
        paras, _ = read_docx_paragraphs(path, include_references=include_references)
        return "\n".join(paras)
    return path.read_text(encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify hard invariants between original and polished academic prose (.tex, .md, .txt, .docx).")
    ap.add_argument("before", type=Path)
    ap.add_argument("after", type=Path)
    ap.add_argument("--format", choices=["md", "text"], default="md")
    ap.add_argument("--include-references", action="store_true", help="For .docx, include the References section")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    try:
        before = _read_text(args.before, args.include_references)
        after = _read_text(args.after, args.include_references)
    except OSError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

    is_tex_b = args.before.suffix.lower() in (".tex", ".sty", ".cls")
    is_tex_a = args.after.suffix.lower() in (".tex", ".sty", ".cls")
    issues, meta = compare(before, after, is_tex_b, is_tex_a)
    renderer = render_md if args.format == "md" else render_text
    print(renderer(issues, meta, str(args.before), str(args.after)))
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
