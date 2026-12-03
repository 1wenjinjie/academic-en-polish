# Document Modes, High-Impact Positions & Style Calibration

Read this file when working on high-impact paper sections, peer-review
rebuttals, funding proposals, or when matching an author/venue writing sample.

---

## 1. High-Impact Positions (`preset: high-impact`)

Reviewers form their initial decision from the Abstract, Introduction,
Contribution bullets, Figure captions, and Conclusion. Apply strict posture
here:

- **Abstract**: Establish four elements rapidly: (1) concrete problem, (2) key
  gap in existing methods, (3) your approach, (4) strongest quantified result
  and its scope. Never open with a wall of background (*"In recent years…"*),
  never include pre-emptive disclaimers, and keep a caveat only if omitting it
  would make a headline claim misleading.
- **Introduction & Contribution Bullets**: Lead paragraphs with claims, not
  caveats. Each contribution bullet must state a **specific technical delta or
  quantified outcome**, not *"a novel framework"* or *"extensive experiments"*.
  Never discuss limitations before the contribution is established.
- **Figure & Table Captions**: Describe what is shown and the key pattern
  visible in the figure. Delete defensive footnotes that pre-empt misreadings
  already clarified in Methods.
- **Conclusion**: Reinforce what problem was solved, what method was proposed,
  and what evidence established its value. Never smuggle in fresh
  self-negations, generic *"further work is needed"* closers, or repeated
  limitations in the final paragraph.

---

## 2. Peer-Review Rebuttal & Revision Mode (`preset: rebuttal`)

1. **Triage reviewer comments before editing the manuscript**:
   - *Demonstrated technical issue*: address directly in both rebuttal and
     manuscript.
   - *Question needing verification*: answer directly with existing evidence or
     a focused diagnostic.
   - *Optional extra experiment / tangential concern*: answer politely in the
     rebuttal without turning every hypothetical reviewer question into a new
     limitation paragraph in the paper.
2. **Tone rules**:
   - Keep **one** concise acknowledgment (*"We thank the reviewer for noting
     this."*) when appropriate.
   - Lead immediately with the concrete change or data point (`answer → evidence
     → manuscript revision pointer`), not three sentences of background
     restatement (avoid `blader` §26 "re-explaining what the reviewer already
     wrote").
   - Cut repeated apologies (*"We sincerely apologize for the confusion…"*),
     defensive justifications of omitted work, and emotional concessions.

---

## 3. Funding Proposal Mode (`preset: proposal` — NSF / NIH)

A funding proposal is evaluated on **vision + feasibility**, not finished paper
results. Do **not** flatten credible vision language (*long-term goal*,
*transformative*, *establish a foundation*) the way paper mode would. Instead,
enforce **claim ↔ feasibility** alignment:

1. **First-pages primacy**: Focus deepest edits on NIH **Specific Aims** (page
   1) or NSF **Project Summary** (*Overview*, *Intellectual Merit*, *Broader
   Impacts*) + first 2–3 pages of Project Description. Ensure five elements land
   early: concrete hook, gap and its cost, central idea in one sentence, crisp
   parallel aims/thrusts, and concrete payoff.
2. **Fix proposal-specific weak moves**:
   - *Vague importance* (*"X is critically important"*) → concrete failure cost.
   - *Method-as-aim* (*"Aim 2: Apply transfer learning"*) → scientific question
     or testable outcome.
   - *Dominoed aims* (Aim 2 collapses if Aim 1 fails) → frame aims as parallel
     and independently valuable, or state explicit fallback.
   - *Hedged central hypothesis* (*"we will explore whether possibly…"*) →
     falsifiable commitment on the Aims page; reserve calibrated hedging for
     Approach interpretation.
   - *Boilerplate Broader Impacts* (*"we will mentor students and publish"*) →
     named programs, courses, tools, or measurable outreach.
3. **Preserve funded-proposal craft**:
   - Bold run-in lead-ins (**Goal:**, **Innovation:**, **Feasibility:**) are
     useful for skimming reviewers in proposals (exception to prose-only bold
     trimming).
   - Anchor every bold aim in real supplied footing: preliminary data, prior
     publications, classical theoretical results, or named collaborators. Never
     invent preliminary data or letters — flag missing footing under *Needs
     Author Confirmation*.

---

## 4. Author & Venue Style Calibration

When the user supplies 1–2 paragraphs from their own published work or a target
journal (e.g., *IEEE TGRS*, *Remote Sensing of Environment*, *ISPRS*, *CVPR /
ICLR*, *Nature*):

1. **Extract 5 concrete style signals** before rewriting:
   - Typical sentence length and variation (short declarative vs. analytical).
   - Connective frequency and preferred transitions.
   - Voice convention (active `"we"` vs. impersonal passive in Methods/Results).
   - Venue register (CS/CV conferences: terse, results-forward; Geoscience /
     Remote Sensing / Nature-family: slightly more expository, clear physical
     interpretation).
   - Notation and citation style (IEEE numeric `[1]`, author-year `(Smith, 2020)`,
     LaTeX macros).
2. **Guardrail**: Style matching calibrates *formal academic* rhythm only.
   Never lower formality if a sample contains informal notes, and never import
   AI tells even if present in a rough draft.
