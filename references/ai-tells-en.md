# English Academic AI-Tell Catalog & Register Overrides

Unified from `blader/humanizer` (v4.0), `AIScientists-Dev/academic-humanizer`,
`taehyeonglim/academic-humanizer`, and `LinYeeGiong/academic-deai`.

> **Catalog-Example Guard:** Before/After examples illustrate phrasing only.
> Never copy concrete numbers, settings, or mechanisms from these examples into
> the user's manuscript.

---

## 1. Do-NOT Invariant List (Zero-Touch Spans)

Exclude these from both pattern detection and prose rewriting — preserve 100%
character-for-character:

- **Statistics & numbers**: `F, t, p, β, b, η², ω², d, r, R², χ², z, Q, α, N, n, M, SD, SE, CI, OR, RR, df, MSE, RMSEA, CFI, λ`, values, percentages, dates, and units.
- **Citations & cross-references**: `\cite*{}`, `\ref{}`, `\eqref{}`, `\label{}`, `(Author, Year)`, `(Smith et al., 2020)`, `Smith (2020)`, `[1]`, `[3, 7]`, and full reference list entries.
- **Equations, code, and macros**: `$...$`, `$$...$$`, `\(...\)`, `\[...\]`, math/table/figure/algorithm environments, code blocks, inline code, paths, URLs, DOIs.
- **Direct quotations**: verbatim text inside quotation marks.
- **Range en-dashes**: `pp. 12–18`, `2019–2021`, `N = 30–45`, `2--6%`, `Fig. 2–4`.
- **Technical terms & proper nouns**: field-standard abbreviations (`mAP`, `IoU`, `SWIR`, `NIR`, `LLM`, `ANOVA`, `fMRI`), formal definitions, theorems, dataset/model/instrument names.

---

## 2. Academic Register Overrides (3-Point Consistency Guard)

General humanizers target casual blog prose. In scholarly prose, **neutral,
formal, and plain is the correct human voice**. Apply these overrides
consistently across (1) pattern detection, (2) dash scanning, and (3) the final
self-audit pass:

### EXCLUDE (Disabled in Academic English)
- **Personality / casual voice**: Never inject opinions, humor, contractions,
  first-person anecdotes, or "messy human" riffs.
- **Single epistemic hedges**: Keep single calibrated hedges (*may*, *suggests*,
  *appears to*, *is consistent with*, *tends to*, *we hypothesize*) when the
  uncertainty is backed by study design. Consolidate only stacked hedges (see
  `anti-defensive.md` D1).

### DEMOTE (Apply Only on Clusters or Unbacked Use)
- **Method/results passive voice**: Keep *"Samples were normalized…"*, *"Models
  were trained…"*. Convert only bloated nominalizations or subjectless
  fragments (*"No configuration needed."*).
- **Logical connectives**: Keep single logical transitions (*therefore*, *thus*,
  *consequently*, *however*, *in contrast*) when expressing a real logical link.
  Remove consecutive sentence-initial chains (*Moreover… Furthermore…
  Additionally…*).
- **Borderline academic words**: Keep *significant* (when a statistical test is
  reported), *robust* (when robustness is tested), *comprehensive* (in fixed
  terms like *comprehensive metabolic panel*), and single natural uses of *key*
  or *highlight*. Remove when unbacked or clustered (3+ buzzwords in a
  paragraph).
- **Genuine contrasts & triples**: Keep *not only… but also* or a three-item
  list when every item carries distinct, supported meaning; cut when padded or
  repeated.

### KEEP (Always Clean in Academic English)
- **Dash rule**: Zero prose em-dashes (`—`, `---`, spaced ` — `, prose ` -- `)
  and zero mid-prose parenthetical en-dashes. Recast using commas, colons,
  parentheses, or separate sentences. **Preserve all range en-dashes.**
- All `S1–S8`, `L1–L11`, and `P1–P4` tells below.

### Audit-Pass Guard
During Stage 2's self-audit (*"What still sounds AI-generated?"*), **never**
list single epistemic hedges, method passive, single logical connectives, or
legitimate domain vocabulary as AI tells — otherwise the final pass will strip
scholarly register.

---

## 3. Structural & Staging AI Tells (Highest Priority)

Fix structure before swapping words. Patterns marked `[script]` are flagged by
`scripts/scan.py`.

### S1. Hollow "Not X, but Y" & Negative Parallelism `[script]`
- **Signals**: *not just/only/merely X, but Y*; *it is not X, it is Y*; *This does not mean X. It means Y.*; clipped negative tails (*"..., no guessing"*).
- **Problem**: Invents an unstated strawman X just to dramatize Y.
- **Fix**: State Y directly. Keep the contrast only if X is a real position in
  the literature or earlier text.
  - *Before:* *This framework is not merely a detector, but a unified paradigm for scene understanding.*
  - *After:* *The framework jointly performs detection and scene classification.*

### S2. Superficial "-ing" Participial Tails `[script]`
- **Signals**: main clause + `, highlighting / underscoring / demonstrating / showcasing / reflecting / emphasizing / ensuring / fostering …`
- **Fix**: Delete the filler tail, or split into a separate sentence backed by
  evidence.
  - *Before:* *Recall increased to 0.74, highlighting the effectiveness of the proposed loss.*
  - *After:* *Recall increased to 0.74; ablating the loss lowers it to 0.68 (Table 4).*

### S3. Sayings That Sound Deep & Aphorisms `[script]`
- **Signals**: *the real question is*, *at its core*, *what really matters*, *fundamentally*, *the heart of the matter*, *X is the Y of Z*, *X becomes a trap*.
- **Fix**: Replace pseudo-profundity with the concrete technical claim.

### S4. Staged Run-Up & Reveal Framing `[script]`
- **Signals**: *Let's dive in*, *Let's explore*, *Here is the key insight:*, *The answer is simple:*, *But what does this mean?*, *the hard part is…*.
- **Fix**: Plain declarative statement.

### S5. "As Can Be Seen From Fig. X" Wrappers `[script]`
- **Signals**: *As can be seen from Fig. X*, *It can be observed that*, *We can see that*.
- **Fix**: Lead with the finding and place the reference in parentheses.
  - *Before:* *As can be seen from Fig. 4, it can be observed that error decreases with sample size.*
  - *After:* *Error decreases with sample size (Fig. 4).*

### S6. Em-Dash & Parenthetical Dash Overuse `[script]`
- **Signals**: `—`, `---`, spaced ` -- `, or mid-prose ` – `.
- **Fix**: Replace with commas, colons, parentheses, or two sentences. Always
  preserve numeric/citation range en-dashes (`12–18`, `2--6%`).

### S7. Reflexive "Rather Than" / "Instead of" Contrast `[script]`
- **Signals**: *Rather than doing X, we do Y* or *Instead of X, this paper Y*
  where nobody assumed X.
- **Fix**: State what the paper does directly. Keep *rather than* only when
  contrasting with an actual competing approach in the literature.
  - *Before:* *Rather than designing a new backbone, we attach a lightweight adapter to frozen encoders.*
  - *After:* *We attach a lightweight adapter to frozen encoders without modifying backbone weights.*

### S8. Chatbot Residue & Document Meta-Narration `[script]`
- **Signals**: *Certainly!*, *I hope this helps*, *As of my last update*;
  diff-anchored phrasing (*was added to replace the previous approach*),
  self-evident layout narration (*the table below compares*).
- **Fix**: Delete outright; describe the technical subject directly.

### S9. Overlong, Clause-Stacked Sentences `[script: length]`
- **Signals**: >~30 words or 3+ chained subordinate clauses (*which / that / while / with*).
- **Fix**: Split into concise sentences — one core idea per sentence.

### S10. Forced Rule-of-Three & Repeated Openings `[manual]`
- **Signals**: Unbacked triads (*"faster, simpler, and more robust"* where only
  speed was measured); consecutive sentences starting with identical subject
  scaffolding.
- **Fix**: Keep only supported items; merge or vary sentence openings.

---

## 4. Lexical & Phrasal AI Tells

### L1. AI-Signature Vocabulary `[script]`
- **Signals**: *delve, underscore, showcase, pivotal, intricate, tapestry,
  testament, realm, landscape (abstract), seamless(ly), foster, leverage
  (filler), harness, unlock, unveil, embark, navigate (abstract), multifaceted,
  holistic, cutting-edge, game-changer, synergy, paradigm shift, meticulous(ly),
  commendable, noteworthy, invaluable, vibrant, groundbreaking (figurative)*.
- **Fix**: Plain precise verb or concrete noun; delete if empty.

### L2. Boilerplate Emphasis `[script]`
- **Signals**: *It is worth noting that*, *It should be noted that*, *It is
  important to note*, *Notably,*, *Importantly,*, *Interestingly,*, *Crucially,*,
  *Needless to say*.
- **Fix**: Delete. Let the content carry importance.

### L3. Significance Hype `[script]`
- **Signals**: *paves the way for*, *opens new avenues*, *sheds light on*,
  *bridges the gap*, *of paramount importance*, *has the potential to
  revolutionize*, *plays a vital/crucial/key role*, *lays a solid foundation*,
  *marking a pivotal moment*.
- **Fix**: Name the specific technical consequence, or delete.

### L4. Empty Intensifiers & Vague Magnitude `[script]`
- **Signals**: *significantly* (without a test), *substantially, dramatically,
  remarkably, considerably, greatly*; *extensive / comprehensive / thorough
  experiments*; *a wide range of*, *numerous*, *various*, *superior
  performance*.
- **Fix**: Replace with exact counts, ranges, and strongest-baseline deltas from
  the source, or delete the intensifier. Never invent numbers.

### L5. Nominalization & Wordy Connectors `[script]`
- **Signals**: *perform an analysis of*, *conduct an investigation into*,
  *achieve an improvement in*, *make a comparison*, *provide a description of*,
  *in order to*, *with the aim of*, *for the purpose of*.
- **Fix**: Direct verb (*analyze*, *compare*, *improve*); *in order to* → *to*.

### L6. Copula Avoidance `[script]`
- **Signals**: *serves as*, *stands as*, *functions as*, *acts as*, *boasts*,
  *features* (used as *has*).
- **Fix**: Use *is*, *are*, *has*.

### L7. Formulaic Openers `[script]`
- **Signals**: *In recent years, X has attracted increasing attention*; *With
  the rapid development of…*; *In today's world*; *In the era of…*; *Despite
  recent advances,…*; *X has emerged as a promising…*.
- **Fix**: Open directly with the concrete scientific problem or failure mode.

### L8. Formulaic Closers & One-Line Restatements `[script]`
- **Signals**: Mid-paper *In conclusion / In summary*; paragraph-end *"Overall,
  these results demonstrate the effectiveness of…"*, *"This further
  validates…"*, *"That distinction matters."*
- **Fix**: Delete pure restatements; keep only a genuinely new inference.

### L9. Unverifiable Novelty & Priority Padding `[script]`
- **Signals**: *to the best of our knowledge*, *for the first time*, *the first
  study/method to*, *we are the first*, *uniquely*, repeated *"novel"* (>1 per
  section).
- **Fix**: State the exact technical difference from prior work instead of
  making an unverifiable priority boast.

### L10. Over-Claiming Verbs `[script]`
- **Signals**: *proves*, *demonstrates that*, *confirms that*, *establishes
  that*, *guarantees* used for correlations, ablations, or single-dataset runs.
- **Fix**: Match verb strength to evidence (see `anti-defensive.md` §3).

### L11. Connective Chains & Decorative Formatting `[script / manual]`
- **Signals**: Consecutive sentences opening with *Moreover / Furthermore /
  Additionally / In addition / In particular / Consequently*; unnecessary
  boldface labels on prose lists; Title Case section headings where the venue
  uses sentence case; unhyphenated/over-hyphenated predicate compounds (*"the
  report is high-quality"* → *"the report is high quality"*).
- **Fix**: Let logical progression link adjacent sentences; keep boldface and
  formatting minimal and venue-compliant.

---

## 5. Paragraph & Document-Level Tells (`[manual]`)

- **P1. Uniform Paragraph Template**: Every paragraph follows `topic → 3 supports → wrap-up hype`. Cut redundant wrap-ups and vary paragraph structure.
- **P2. Uniform Sentence Rhythm**: Sentence-length coefficient of variation (`CV < 0.35` in `scan.py`) signals mechanical cadence. Mix crisp short statements with analytical sentences.
- **P3. Elegant Variation**: Cycling synonyms for one entity (*our method / the proposed framework / this approach / the model*). Pick one canonical name and keep it consistent.
- **P4. Citation Dumping & Cliché Contribution Lists**: Replace *"Many methods exist [3, 7, 9, 12]"* with targeted attribution of the 1–2 closest works; replace generic bullets (*"(1) a novel method; (2) extensive experiments"*) with specific quantified results.
