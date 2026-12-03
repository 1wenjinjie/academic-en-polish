# academic-en-polish

Unified Agent Skill for removing **AI-generated language tells** and **over-defensive writing** from English academic manuscripts (`.tex`, `.md`, `.txt`, `.docx`, or pasted text) while strictly protecting numbers, statistics, equations, citations, academic register, and evidence-calibrated uncertainty.

英文学术稿件去 AI 味 + 去过度防御一体化 Agent Skill（零第三方依赖，兼容 Antigravity / Claude Code / Codex / Cursor / OpenCode）。

---

## What It Solves / 核心能力

1. **Over-Defensive Writing (`references/anti-defensive.md`)**: Strips reviewer-facing prebuttals, stacked hedges (*may potentially*), repeated non-claim disclaimers (*We do not claim…*), self-undermining adjectives (*unfortunately*, *merely*), and scattered limitations in Abstracts/Conclusions, while keeping real scientific uncertainty and material scope boundaries intact.
2. **Language AI Tells (`references/ai-tells-en.md`)**: Cleans structural staging (*not X, but Y*, reflexive *rather than*, superficial `-ing` tails, clause-stacked sentences > 30 words), prose em-dashes (`—`), stock AI vocabulary, significance hype, and boilerplate emphasis — without casualizing academic English or stripping valid method passive, `"we"`, range en-dashes (`pp. 12–18`, `2--6%`), or single epistemic hedges.
3. **Zero-Dependency Verification & Lossless `.docx` Workflow (`scripts/`)**:
   - `scripts/scan.py`: Scans `.tex`, `.md`, `.txt`, and `.docx` (auto-skipping tables & `References`) for AI tells, defensive patterns, long sentences, sentence-length CV, and connective runs.
   - `scripts/diffcheck.py`: Verifies invariance of numbers, LaTeX `\cite/\ref/\label`, in-text citations, equations, prose em-dash count, and word change rate (`>25%` warning / `>50%` stop guard).
   - `scripts/apply_docx.py`: Exports paragraph indices and writes new clean + native Word Track-Changes (`.docx`) copies without touching original tables, figures, styles, bold/italic, or subscripts/superscripts.

---

## Installation / 安装方式

### Option 1: One-Line CLI Install / 一行命令安装 (Recommended)

```bash
npx skills add 1wenjinjie/academic-en-polish --global
```

### Option 2: Git Clone or Manual Copy / 手动克隆安装

Clone `https://github.com/1wenjinjie/academic-en-polish.git` into your agent's skills directory (Python 3.9+ stdlib only; rules also work without Python):

| Tool | Target Directory |
|---|---|
| **Antigravity** | `~/.agents/skills/academic-en-polish/` (and symlink/junction into `~/.gemini/config/skills/academic-en-polish/`, or place directly under `~/.gemini/config/skills/`) |
| **Claude Code** | `~/.claude/skills/academic-en-polish/` |
| **Codex / Cursor / General** | `~/.agents/skills/academic-en-polish/` or `<project>/.agents/skills/academic-en-polish/` |

Restart or start a new session so the agent discovers `academic-en-polish`.

---

## Quick Usage / 常用指令示例

- **Full audit without editing / 全篇诊断不改稿**：
  > `Use academic-en-polish in audit mode to diagnose Manuscript.docx`
  > `用 academic-en-polish 的 audit 模式扫描并诊断 paper.tex 第 1-200 行`
- **Polish a section / 润色高影响章节**：
  > `Polish this Abstract and Introduction with academic-en-polish (preset: high-impact)`
- **Generate clean + Word Track-Changes `.docx` copies / 生成洁净版与 Word 修订版**：
  > `Use academic-en-polish to polish Manuscript.docx and save both clean and Track-Changes copies into a new folder without overwriting the original.`
- **Rebuttal or NSF/NIH proposal / 审稿回复或基金本子**：
  > `Polish this reviewer response with academic-en-polish (preset: rebuttal)`
  > `Review this NIH Specific Aims page with academic-en-polish (preset: proposal)`

---

## Directory Layout / 目录结构

```text
academic-en-polish/
├── SKILL.md                     # Master workflow, hard invariants, conflict hierarchy, A–D gate
├── README.md                    # Usage and installation guide
├── LICENSE                      # MIT License
├── NOTICE                       # Attribution to upstream MIT open-source skills
├── references/
│   ├── ai-tells-en.md           # English AI-tell catalog (S1–S10, L1–L11, P1–P4) & register guard
│   ├── anti-defensive.md        # Defensive writing taxonomy (D1–D15), 5-question test, verb matrix
│   └── document-modes.md        # High-impact positions, rebuttals, NSF/NIH proposals, style anchor
└── scripts/
    ├── _docx_io.py              # Stdlib .docx body-paragraph extractor (skips tables & References)
    ├── scan.py                  # Lexical + defensive + rhythm scanner (.tex/.md/.txt/.docx)
    ├── diffcheck.py             # Number, citation, equation, dash & change-rate invariant checker
    └── apply_docx.py            # Run-preserving clean & native Word Track-Changes .docx writer
```

---

## License & Attribution

Released under the [MIT License](./LICENSE). Synthesizes and reconciles rules from seven MIT-licensed open-source skills; see [NOTICE](./NOTICE) for full upstream attribution.
