#!/usr/bin/env python3
"""Scan English academic prose for AI-tell and defensive-writing candidates.

Usage:
    python scan.py <file> [--axis all|lang|def] [--lines START-END] [--format md|text]
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
from pathlib import Path

from _docx_io import read_docx_paragraphs

PATTERNS: list[tuple[str, str, str, str, str]] = [
    # (axis, code, category, regex, hint)
    ("lang", "S1", "Negative parallelism",
     r"\bnot (only|just|merely|simply) [^.;]{1,50}\bbut (also )?"
     r"|\bit(?:'s| is) not [^.;]{1,35}[,;—]\s*it(?:'s| is)\b"
     r"|\bis not about [^.;]{1,35}\bit is about\b",
     "state the positive claim directly unless X is a real position"),
    ("lang", "S2", "Superficial -ing tail",
     r",\s*(highlight|underscor|demonstrat|showcas|reflect|emphasi[sz]|ensur|foster|illustrat|signif)(ing)\b",
     "cut filler tail or split into an evidence-backed sentence"),
    ("lang", "S3", "Pseudo-deep saying",
     r"\b(the real question is|at its core|what really matters|the heart of the matter|the deeper issue)\b",
     "replace aphorism with the specific technical claim"),
    ("lang", "S4", "Staged run-up / reveal",
     r"\b(let'?s (dive in|explore|break (this )?down)|here'?s (what you need to know|the (key )?insight)"
     r"|the answer is simple|the reason is simple|but what does this mean|the hard part is)\b",
     "use plain declarative academic prose"),
    ("lang", "S5", "'As can be seen' wrapper",
     r"\b(as can be seen( from)?|it can be (seen|observed|noted) that|we can (see|observe) that"
     r"|as (is )?shown in [^,.;]{1,20},?\s*(it|we) can)\b",
     "lead with the finding and put the figure/table reference in parentheses"),
    ("lang", "S6", "Prose em/en-dash",
     r"—|(?<!-)---(?!-)|\s--\s|\s–\s",
     "replace prose dash with comma, colon, parentheses, or two sentences (keep range en-dashes)"),
    ("lang", "S7", "Reflexive rather-than",
     r"\brather than (?!just|than|having|be\b)[^.;,]{2,50}(?=[,;.]|\s+\b(?:we|this|the|our|it|these)\b)"
     r"|\binstead of [^.;]{1,40}\b(?:we|this|the)\b",
     "state what the work does directly unless contrasting a real competing method"),
    ("lang", "S8", "Chatbot / meta residue",
     r"\b(i hope this helps|let me know if|as of my last"
     r"|was added to replace the previous|the table below compares)\b"
     r"|\b(certainly|great question|of course)!",
     "delete chatbot residue or document self-narration"),
    ("lang", "L1", "AI-signature vocabulary",
     r"\b(delv(?:e|es|ing|ed)|underscor(?:e|es|ing|ed)|showcas(?:e|es|ing|ed)|pivotal"
     r"|intricate|intricacies|tapestry|testament|realm|seamless(?:ly)?|foster(?:s|ing|ed)?"
     r"|harness(?:es|ing|ed)?|unlock(?:s|ing|ed)?|unveil(?:s|ing|ed)?|embark(?:s|ing|ed)?"
     r"|multifaceted|holistic|cutting-edge|game-chang(?:er|ing)|synergy|paradigm shift"
     r"|meticulous(?:ly)?|commendable|noteworthy|invaluable|vibrant|groundbreaking)\b",
     "replace with plain precise verb or concrete noun"),
    ("lang", "L2", "Boilerplate emphasis",
     r"\b(it is worth (noting|mentioning)( that)?|it should be noted( that)?|it is important to note( that)?"
     r"|needless to say)\b|\b(notably|importantly|interestingly|crucially),",
     "delete; let the technical fact carry importance"),
    ("lang", "L3", "Significance hype",
     r"\b(paves? the way( for)?|opens? (up )?new avenues|sheds? light on|bridges? the gap"
     r"|a (crucial|pivotal|critical) step toward|of paramount importance"
     r"|has the potential to revolutioni[sz]e|plays? an? (vital|crucial|key|critical) role"
     r"|lays? a solid foundation|marking a pivotal moment)\b",
     "name the concrete consequence or delete"),
    ("lang", "L4", "Empty intensifier",
     r"\b(significantly|substantially|dramatically|remarkably|considerably|greatly"
     r"|(extensive|comprehensive|thorough) experiments|a wide range of|numerous|superior performance)\b",
     "replace with numbers + baseline, or delete ('significantly' requires a statistical test)"),
    ("lang", "L5", "Nominalization / wordy",
     r"\b(perform(?:s|ed|ing)? an? (analysis|evaluation|comparison|investigation)"
     r"|conduct(?:s|ed|ing)? an? (analysis|investigation|study) (of|into)"
     r"|achiev(?:e|es|ed|ing) an? improvement|mak(?:e|es|ing) a comparison"
     r"|provid(?:e|es|ing) a description|in order to|with the aim of|for the purpose of)\b",
     "use direct verb; 'in order to' -> 'to'"),
    ("lang", "L6", "Copula avoidance",
     r"\b(serves? as|stands? as|functions? as|acts? as|boasts?)\b",
     "use 'is', 'are', or 'has'"),
    ("lang", "L7", "Formulaic opener",
     r"\b(in recent years|with the rapid (development|growth|advancement)"
     r"|in today'?s world|in the era of|despite recent advances"
     r"|has emerged as a promising|has attracted (increasing|growing|widespread) attention)\b",
     "open with the concrete scientific problem or failure mode"),
    ("lang", "L8", "Formulaic closer",
     r"\b(in conclusion|in summary),"
     r"|\b(overall, these results (demonstrate|show)"
     r"|this further (validates|confirms)|this highlights the importance"
     r"|demonstrat(?:e|es|ing) the effectiveness of (our|the proposed))\b",
     "delete pure restatement; keep only a genuinely new inference"),
    ("lang", "L9", "Novelty / priority claim",
     r"\b(to (the best of )?our knowledge|to our best knowledge|for the first time"
     r"|the first (study|work|method|paper|approach|framework|model|system|analysis) to\b"
     r"|a? novel (method|approach|framework|model|system|algorithm|architecture|technique)"
     r"|we (are|were) the first|uniquely)\b",
     "describe the exact technical delta rather than asserting priority"),
    ("lang", "L10", "Over-claiming verb",
     r"\b(proves?|proved|demonstrat(?:e|es|ed|ing) that|confirm(?:s|ed|ing) that"
     r"|validat(?:e|es|ed|ing) that|establish(?:es|ed|ing) that)\b",
     "calibrate verb to evidence ('shows', 'indicates', 'suggests')"),

    ("def", "D1", "Hedge stacking",
     r"\b(may|might|could) (potentially|possibly|perhaps|arguably)\b"
     r"|\b(may|might|could) suggest that [^.;]{0,45}\b(may|might|could)\b"
     r"|\bappears? to possibly\b|\bseems? to potentially\b",
     "keep at most one hedge matched to real uncertainty"),
    ("def", "D1b", "Vague qualifier",
     r"\b(to some extent|somewhat|relatively|fairly|to a certain degree)\b",
     "quantify with data or cut"),
    ("def", "D2", "Prebuttal / non-claim",
     r"\b(we do not claim( that)?|we make no claim|this is not to say( that)?"
     r"|this should not be (interpreted|taken) as|it should be noted that this does not imply"
     r"|to avoid misunderstanding|one might argue that|a potential concern is"
     r"|we emphasize that|while we (recognize|acknowledge))\b|\bto be clear,",
     "delete if unprovoked, or state positive scope once"),
    ("def", "D3", "Disclaimer suffix",
     r"\b((although|though|while) further (research|work|study) is needed"
     r"|more (work|research) is (needed|required) to confirm"
     r"|further (research|work|studies) (is|are) (needed|warranted|required))\b",
     "delete generic suffix; put concrete limits once in Limitations"),
    ("def", "D4", "Concessive boilerplate",
     r"\b(although (our|the proposed) (method|approach|work) has (certain|some) limitations"
     r"|despite (some|certain) (shortcomings|limitations),?\s*overall)\b|\badmittedly,",
     "drop empty concession; state concrete limitations plainly"),
    ("def", "D5", "Self-undermining tone",
     r"\b(unfortunately|our humble attempt|we merely|only achieves|still lags far behind"
     r"|limited improvement|severely insufficient|this preliminary (work|study) (only|merely))\b",
     "remove self-sabotaging wording; report metric and trade-off neutrally"),
    ("def", "D6", "Excusing weak results",
     r"\b(the lower score is likely due to|this degradation is expected because"
     r"|remains encouraging despite|given the difficulty of the setting)\b",
     "report numbers first; explain only when supported by diagnostics"),
    ("def", "D7", "Omitted-experiment defense",
     r"\b(we did not include [^.;]{1,30} because|is unnecessary because"
     r"|such a comparison would be unfair|we leave this out since)\b",
     "describe the protocol positively or note material omissions once in Limitations"),
    ("def", "D8", "Fairness self-defense",
     r"\b(for a fair comparison|to ensure fairness|provides? a fair setting|we believe this is sufficient)\b",
     "state the controlled variable directly"),
    ("def", "D9", "Scope-label repetition",
     r"\b(preliminary|exploratory|proof-of-concept|within-scope|indicative|under our experimental settings?)\b",
     "check whether repeated across paragraphs; define scope once in Methods"),
    ("def", "D10", "Promotional compensation",
     r"\b(compelling|encouraging|favorable|promising)\b",
     "replace vague praise adjective with measurement or named property"),
    ("def", "D11", "AI summary closer",
     r"\b(together, these results|taken together, these findings|provides? a concrete foundation for"
     r"|these results further validate)\b",
     "delete redundant summary or keep only the single data-backed inference"),
    ("def", "D12", "Absolute defensive claim",
     r"\b(any adaptive method would fail|this guarantees|it is impossible to|there is no need to|no method can)\b",
     "replace absolute with the exact empirical or theoretical condition"),
    ("def", "D13", "Unattributed authority",
     r"\b(it is (widely|generally) (believed|accepted|assumed)|experts (argue|believe|say)"
     r"|some researchers (suggest|argue)|studies have shown)\b(?![^.;]{0,30}(\\cite|\[|\([A-Z]))",
     "attach existing citation, state directly, or flag for author"),
    ("def", "D14", "Source self-deprecation",
     r"\b(following the original [^,.;]{1,30} formulation|we retain the reported"
     r"|as described in the original work)\b",
     "state the equation/parameter directly and cite cleanly"),
]

EN_CONNECTIVES = (
    "moreover", "furthermore", "additionally", "in addition", "also",
    "in particular", "consequently", "therefore", "thus", "however",
    "nevertheless", "nonetheless", "overall", "notably", "importantly",
)

TEX_SKIP_ENV = re.compile(
    r"\\begin\{(equation|align|gather|multline|eqnarray|array|matrix|tabular|table"
    r"|figure|lstlisting|verbatim|tikzpicture|algorithm|algorithmic)\*?\}"
)
TEX_END_ENV = re.compile(
    r"\\end\{(equation|align|gather|multline|eqnarray|array|matrix|tabular|table"
    r"|figure|lstlisting|verbatim|tikzpicture|algorithm|algorithmic)\*?\}"
)


def strip_tex(line: str) -> str:
    line = re.sub(r"(?<!\\)%.*$", "", line)
    line = re.sub(r"\$\$.*?\$\$", " ", line)
    line = re.sub(r"(?<!\\)\$[^$]*\$", " ", line)
    line = re.sub(r"\\\[[^\]]*\\\]|\\\([^)]*\\\)", " ", line)
    line = re.sub(
        r"\\(cite[a-zA-Z]*|ref|eqref|label|autoref|url|bibliography"
        r"|includegraphics|input|include)\s*(\[[^\]]*\])?\{[^}]*\}",
        " ",
        line,
    )
    line = re.sub(r"\\[a-zA-Z@]+\*?", " ", line)
    return line


def strip_md_inline(line: str) -> str:
    return re.sub(r"`[^`]+`", " ", line)


def parse_range(spec: str | None, total: int) -> tuple[int, int]:
    if not spec:
        return 1, total
    m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", spec.strip())
    if not m:
        sys.exit("--lines expects START-END, e.g. 10-120")
    return max(1, int(m.group(1))), min(total, int(m.group(2)))


def split_sentences(text: str) -> list[str]:
    prose_lines = [ln for ln in text.splitlines() if not re.search(r"\t\(\d+\)\s*$", ln)]
    cleaned = "\n".join(prose_lines)
    cleaned = re.sub(r"\b(Fig|Tab|Eq|Ref|Sec|No|Vol|al|vs|e\.g|i\.e)\.", r"\1<DOT>", cleaned)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(\[])", cleaned)
    return [p.replace("<DOT>", ".").strip() for p in parts if p.strip()]


def word_count(sentence: str) -> int:
    return len(re.findall(r"[A-Za-z][A-Za-z'\-]*", sentence))


def scan_lines(lines: list[str], axis_filter: str, is_tex: bool, is_md: bool, lo: int, hi: int):
    compiled = [
        (ax, code, cat, re.compile(rx, re.IGNORECASE), hint)
        for ax, code, cat, rx, hint in PATTERNS
        if axis_filter == "all" or ax == axis_filter
    ]
    hits: list[dict] = []
    prose: list[str] = []
    in_skip = False
    in_fence = False

    for idx, raw in enumerate(lines, start=1):
        if is_md and raw.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        if is_tex:
            if in_skip:
                if TEX_END_ENV.search(raw):
                    in_skip = False
                continue
            if TEX_SKIP_ENV.search(raw):
                in_skip = not bool(TEX_END_ENV.search(raw))
                continue
            text = strip_tex(raw)
        else:
            text = strip_md_inline(raw) if is_md else raw

        if not (lo <= idx <= hi):
            continue
        if not text.strip():
            continue
        prose.append(text.strip())

        for ax, code, cat, rx, hint in compiled:
            for m in rx.finditer(text):
                frag = m.group(0).strip()
                if not frag:
                    continue
                start = max(0, m.start() - 28)
                end = min(len(text), m.end() + 28)
                hits.append({
                    "line": idx,
                    "axis": ax,
                    "code": code,
                    "cat": cat,
                    "match": frag,
                    "context": text[start:end].strip(),
                    "hint": hint,
                })
    return hits, "\n".join(prose)


def sentence_stats(prose: str) -> dict:
    sentences = split_sentences(prose)
    lengths = [word_count(s) for s in sentences]
    paired = [(s, n) for s, n in zip(sentences, lengths) if n > 0]
    lengths = [n for _, n in paired]
    mean_len = round(statistics.mean(lengths), 1) if lengths else 0.0
    cv = round(statistics.pstdev(lengths) / mean_len, 2) if len(lengths) > 1 and mean_len else 0.0

    runs: list[int] = []
    cur = 0
    conn_hits = 0
    for s, _ in paired:
        head = s.lstrip("\"'([").lower()
        opened = any(re.match(rf"^{re.escape(c)}\b", head) for c in EN_CONNECTIVES)
        if opened:
            conn_hits += 1
            cur += 1
        else:
            if cur >= 2:
                runs.append(cur)
            cur = 0
    if cur >= 2:
        runs.append(cur)

    return {
        "n_sent": len(paired),
        "mean": mean_len,
        "cv": cv,
        "long": [(s, n) for s, n in paired if n > 30],
        "connective_rate": round(conn_hits / len(paired), 2) if paired else 0.0,
        "connective_runs": runs,
    }


def truncate(s: str, n: int = 72) -> str:
    s = re.sub(r"\s+", " ", s)
    return s if len(s) <= n else s[: n - 1] + "…"


def render_md(path: Path, hits: list[dict], st: dict, is_docx: bool = False, ref_cut: int | None = None) -> str:
    n_lang = sum(1 for h in hits if h["axis"] == "lang")
    n_def = sum(1 for h in hits if h["axis"] == "def")
    loc_label = "Para" if is_docx else "Line"
    out = [
        f"# Academic Polish Scan: `{path.name}`",
        "",
        f"- Total candidate hits: **{len(hits)}** (`lang`: {n_lang}, `def`: {n_def})"
        + (f" | Skipped `References` from P{ref_cut}" if ref_cut else ""),
        f"- Sentences: {st['n_sent']} | Mean length: {st['mean']} words | "
        f"Length CV: **{st['cv']}** {'(uniform rhythm warning < 0.35)' if 0 < st['cv'] < 0.35 else ''}",
        f"- Sentence-initial connectives: {st['connective_rate']:.0%}"
        + (f" | Consecutive runs: {st['connective_runs']}" if st["connective_runs"] else ""),
        "",
    ]

    if hits:
        grouped: dict[str, list[dict]] = {}
        for h in hits:
            grouped.setdefault(f"{h['axis']}/{h['code']} {h['cat']}", []).append(h)
        out += ["## By Category", "", "| Category | Count | Hint |", "|---|---|---|"]
        for key, grp in sorted(grouped.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            out.append(f"| {key} | {len(grp)} | {grp[0]['hint']} |")
        out += ["", f"## {loc_label}-by-{loc_label} Candidates", "", f"| {loc_label} | Type | Match | Context |", "|---|---|---|---|"]
        for h in sorted(hits, key=lambda x: (x["line"], x["code"])):
            loc = f"P{h['line']}" if is_docx else str(h["line"])
            out.append(
                f"| {loc} | {h['axis']}/{h['code']} {h['cat']} | "
                f"`{truncate(h['match'], 36)}` | {truncate(h['context'])} |"
            )
        out.append("")
    else:
        out.append("No lexical/pattern candidates hit. Still inspect paragraph structure, claim-evidence alignment, and terminology consistency manually.\n")

    if st["long"]:
        out += [f"## Long Sentences (> 30 words: {len(st['long'])})", ""]
        for s, n in st["long"][:20]:
            out.append(f"- ({n}w) {truncate(s, 115)}")
        if len(st["long"]) > 20:
            out.append(f"- … {len(st['long']) - 20} more")
        out.append("")

    out.append("> Hits are **candidates** only. Keep `significant` with statistical tests, `robust` with robustness tests, and single calibrated hedges.")
    return "\n".join(out)


def render_text(path: Path, hits: list[dict], st: dict, is_docx: bool = False, ref_cut: int | None = None) -> str:
    n_lang = sum(1 for h in hits if h["axis"] == "lang")
    n_def = sum(1 for h in hits if h["axis"] == "def")
    ref_note = f"  ref_cut=P{ref_cut}" if ref_cut else ""
    out = [
        f"{path.name}  hits={len(hits)} (lang={n_lang}, def={n_def})  "
        f"sent={st['n_sent']} mean={st['mean']} cv={st['cv']} conn={st['connective_rate']} runs={st['connective_runs']}{ref_note}"
    ]
    for h in sorted(hits, key=lambda x: (x["line"], x["code"])):
        loc = f"P{h['line']}" if is_docx else str(h["line"])
        out.append(
            f"{loc:>5}  {h['axis']}/{h['code']:<4} {h['cat']:<24} "
            f"{truncate(h['match'], 32):<34} | {truncate(h['context'], 64)}"
        )
    for s, n in st["long"]:
        out.append(f"{'':>5}  LONG({n}w) {truncate(s, 100)}")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Scan English academic text (.tex, .md, .txt, .docx) for AI tells and defensive writing.")
    ap.add_argument("file", type=Path)
    ap.add_argument("--axis", choices=["all", "lang", "def"], default="all")
    ap.add_argument("--lines", help="Line (or .docx paragraph) range START-END, e.g. 20-180")
    ap.add_argument("--format", choices=["md", "text"], default="md")
    ap.add_argument("--include-references", action="store_true", help="For .docx, also scan the References section")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    if not args.file.is_file():
        sys.exit(f"File not found: {args.file}")

    suffix = args.file.suffix.lower()
    is_tex = suffix in (".tex", ".sty", ".cls")
    is_md = suffix in (".md", ".markdown")
    is_docx = suffix == ".docx"

    ref_cut: int | None = None
    if is_docx:
        lines, ref_cut = read_docx_paragraphs(args.file, include_references=args.include_references)
    else:
        raw = args.file.read_text(encoding="utf-8", errors="replace")
        lines = raw.splitlines()

    lo, hi = parse_range(args.lines, len(lines))
    hits, prose = scan_lines(lines, args.axis, is_tex, is_md, lo, hi)
    st = sentence_stats(prose)
    renderer = render_md if args.format == "md" else render_text
    sys.stdout.write(renderer(args.file, hits, st, is_docx=is_docx, ref_cut=ref_cut) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
