# Anti-Defensive Writing Reference (Academic English)

Unified from `Worigin0314/academic-defensive-writing-auditor`,
`Kiterlin/anti-defensive-writing`, `Adkid-Zephyr/anti-defensive-writing-Skill`,
and `LinYeeGiong/academic-deai`.

---

## 1. Core Posture

Write as a competent researcher presenting evidence-backed work, not as a
defendant negotiating with an imagined hostile reviewer.

Prefer:
> **claim → evidence → concise boundary**

Over:
> **anticipated objection → disclaimer → apology → weakened claim → second disclaimer**

- **Press-Conference Posture**: Organize around the paper's strongest verified
  contribution — why the problem matters, why prior methods fall short, what the
  paper provides, and what evidence supports it. Never write a chronological lab
  diary (*"first we tried X, then Y failed"*).
- **Positive Scope Delimitation**: State what the study *examines, tests, and
  establishes* rather than enumerating what it *does not claim or attempt*.
- **Integrity Boundary**: Confidence never justifies hiding material unfavorable
  results, switching metrics mid-evaluation, or inflating claims beyond
  evidence.

---

## 2. Defensive Writing Taxonomy (`D1–D15`)

Patterns tagged `[script]` are detected as candidates by `scripts/scan.py`.

### D1. Hedge Stacking & Vague Qualifiers `[script]`
- **Signals**: *may potentially*, *could possibly*, *might arguably*, *appears
  to possibly*, *may suggest that … could*; vague dampeners (*somewhat*,
  *relatively*, *fairly*, *to some extent*).
- **Fix**: Keep at most **one** hedge calibrated to the actual evidence; replace
  vague degree words with numbers or cut them.
  - *Before:* *These results may potentially suggest that X could, to some extent, improve Y.*
  - *After:* *X increases Y by 4.2 points over the baseline (Table 2).* (or *These results suggest that X improves Y.* when observational)

### D2. Reviewer-Facing Prebuttals & Repeated Non-Claim Disclaimers `[script]`
- **Signals**: *We do not claim that…*, *We make no claim regarding…*, *This is
  not to say that…*, *This should not be interpreted as…*, *To avoid
  misunderstanding…*, *One might argue that…*, *A potential concern is…*, *To be
  clear…*, *We emphasize that…*.
- **Fix**: Delete if nobody raised the objection. If scope must be bounded,
  state it positively once (*"We evaluate on single-region satellite imagery."*).

### D3. Generic Disclaimer Suffixes `[script]`
- **Signals**: *although further research is needed*, *more work is required to
  confirm this*, *further studies are warranted*.
- **Fix**: Delete generic suffixes outright. Place specific missing validations
  once in **Limitations**.

### D4. Concessive Boilerplate `[script]`
- **Signals**: *Although our method has certain limitations,…*, *Despite some
  shortcomings, overall…*, *Admittedly,… nevertheless…*.
- **Fix**: If the limitation is unnamed, delete the concessive clause. If it is
  concrete and material, state it plainly in its own sentence rather than using
  it as a springboard for self-praise.

### D5. Self-Undermining Phrases & Excessive Modesty `[script]`
- **Signals**: *unfortunately*, *merely*, *only achieves*, *still lags far
  behind*, *limited improvement*, *severely insufficient*, *our humble attempt*,
  *this preliminary work merely*.
- **Fix**: Delete self-sabotaging adverbs/adjectives. State the metric and
  condition neutrally.

### D6. Excusing Imperfect Results `[script]`
- **Signals**: *The lower score is likely due to…*, *This degradation is
  expected because…*, *The result remains encouraging despite…*, *Given the
  difficulty of the setting…*.
- **Fix**: Report the measurement first. Give a causal explanation **only** when
  backed by diagnostics or ablations; otherwise flag as *Needs Author
  Confirmation*.

### D7. Justifying Omitted Experiments `[script]`
- **Signals**: *We did not include X because…*, *X is unnecessary because…*,
  *Such a comparison would be unfair…*, *We leave this out since…*.
- **Fix**: Describe the evaluation protocol positively. If an omission is
  material to interpreting conclusions, state it once calmly in Limitations
  instead of arguing with an imagined reviewer.

### D8. Fairness Self-Defense `[script]`
- **Signals**: *For a fair comparison…*, *To ensure fairness…*, *This provides a
  fair setting…*, *We believe this is sufficient…*.
- **Fix**: State the controlled variable directly.
  - *Before:* *For a fair comparison, all methods use the same backbone.*
  - *After:* *All methods use the same backbone.*

### D9. Preliminary / Limited-Scope Label Repetition `[script]`
- **Signals**: Repeated *preliminary*, *initial*, *exploratory*, *indicative*,
  *suggestive*, *proof-of-concept*, *within-scope*, *under our experimental
  settings* across multiple paragraphs.
- **Fix**: Define the experimental setting once in Methods; remove repeated
  reminders elsewhere.

### D10. Promotional Compensation `[script]`
- **Signals**: Compensating for insecurity with unquantified adjectives —
  *strong*, *favorable*, *compelling*, *promising*, *encouraging*, *practical*,
  *reliable*, *safe*, *robust* (without a test).
- **Fix**: Replace adjectives with measurements, protocol facts, or named
  properties.

### D11. AI-Style Automatic Summary Closers `[script]`
- **Signals**: *Together, these results demonstrate…*, *Taken together, these
  findings…*, *This provides a concrete foundation for…*, *These results further
  validate…*.
- **Fix**: Delete pure restatements or replace with the single specific
  inference justified by the data.

### D12. Absolute Defensive Claims `[script]`
- **Signals**: *Any adaptive method would fail…*, *This guarantees…*, *It is
  impossible…*, *There is no need…*, *No method can…*.
- **Fix**: State the exact empirical or theoretical condition instead of an
  unfalsifiable absolute.

### D13. Unattributed Borrowed Authority `[script]`
- **Signals**: *It is widely believed that*, *Experts argue*, *It is generally
  accepted*, *Some researchers suggest*, *Studies have shown* (with no citation).
- **Fix**: Attach the source's existing citation, rewrite as your own direct
  statement, or flag under *Needs Author Confirmation*.

### D14. Pre-Emptive Denial of Unmade Inferences & Contribution Relabeling `[manual]`
- **Signals**: Appending *"but cannot isolate individual module contributions"*
  or *"our method is not simply X applied to Y"* right after a clean result or
  figure caption.
- **Fix**: State the exact technical delta or supported conclusion; stop trying
  to pre-block every conceivable misreading inline.

### D15. Source-Attribution Self-Deprecation `[script]`
- **Signals**: *following the original … formulation*, *we retain the reported
  hyperparameters*, *as described in the original work* used as apologetic
  source disclaimers rather than clean citations.
- **Fix**: State the parameter or equation directly and cite cleanly: *"We set
  $\lambda = 0.1$ [7]."*

---

## 3. Five-Question Necessity Test & Evidence-Verb Calibration

### The 5-Question Test (Run on Every Suspicious Clause)
1. **Validity**: Would removing it make the claim materially misleading?
2. **Evidence**: Does it report a concrete condition, statistical bound, or
   methodological constraint?
3. **Reviewer simulation**: Does it exist mainly to ward off an imagined critic?
4. **Positive reformulation**: Can it be phrased as what was evaluated or
   observed?
5. **Duplication**: Is this exact scope/limitation already stated elsewhere?

Classify as:
- `NECESSARY_CAVEAT` → Preserve once in the proper section.
- `DEFENSIVE` → Delete or rewrite positively.
- `MIXED` → Strip defensive wrapper, keep concrete technical condition.
- `CLEAN` → Leave untouched.

### Evidence-to-Verb Matrix (Neither Over-Claim Nor Under-Claim)

| Evidence in Draft | Calibrated English Verbs / Phrasing | Avoid |
|---|---|---|
| Direct controlled comparison with numbers | *outperforms*, *reduces*, *increases*, *matches*, *achieves* | *may somewhat improve* (under-claim) / *proves universally* (over-claim) |
| Statistical test reported (`p`, `CI`) | *significantly higher (p < 0.01)* | *significantly higher* without test |
| Ablation removing component X | *removing X lowers …, indicating X contributes to …* | *proves X is the sole cause* |
| Observational / correlational data | *is associated with*, *correlates with*, *is consistent with* | *causes*, *leads to*, *proves* |
| Untested mechanism / interpretation | *suggests*, *may*, *we hypothesize* | *demonstrates*, *confirms* |
| Single dataset / fixed setting | *on this benchmark, …* (note cross-dataset generalization once in Limitations) | repeating *within our experimental setting* in every paragraph |

---

## 4. Handling Unfavorable Results (Integrity-Safe Protocol)

1. **Check materiality**: If the result affects the central claim or reader
   interpretation, keep and report it. Never bury it or switch metrics to hide
   it.
2. **Lead with the strongest verified value and state the exact trade-off**:
   - *Defensive:* *Although accuracy is unfortunately slightly lower, which
     reveals limitations of our method, latency is still encouraging.*
   - *Direct:* *The method reduces latency from 100 ms to 60 ms at 89% accuracy,
     compared with 90% for the baseline under the same protocol (Table 3).*
3. **Never extrapolate a local gap into a global flaw**: a lower score on one
   subset is a localized observation, not *"inherent failure of the framework"*.
4. **Never invent excuses**: if the root cause was not diagnosed experimentally,
   report the numbers without speculating.
5. **Compare against the strongest competitor first**, not a trivial baseline.

---

## 5. Seven Mandatory Preservation Rules (Do NOT Over-Correct)

1. **Causation vs. correlation**: Never turn an observational association into a
   causal claim.
2. **Genuine mechanistic hypotheses**: Keep single *may / suggests / we
   hypothesize* when a mechanism is not directly tested.
3. **Material external-validity boundaries**: State single-dataset, single-site,
   or simulation constraints clearly **once** in Methods/Limitations (and in
   Abstract/Conclusion only if omitting would mislead).
4. **Statistical uncertainty**: Keep CIs, SDs, p-values, and non-significant
   findings verbatim.
5. **Fair attribution of prior work**: Explaining a baseline's assumptions
   (*"Method A requires source-domain labels"*) is scientific clarity, not
   defensiveness.
6. **Substantive Limitations section**: Keep the dedicated Limitations section
   specific and candid — do not gut it into a vague one-liner.
7. **One polite concession in Rebuttals**: *"We thank the reviewer for pointing
   this out"* may stay once; cut repeated apologies.

---

## 6. Paper-Level Defensive Score (`0–10`) & Pre-Submission Audit

- **0–2**: Clean, direct scholarly prose.
- **3–4**: Mild localized hedging or minor disclaimer phrasing.
- **5–6**: Noticeable defensive habits (repeated caveats, fairness self-defense,
  or soft contribution framing).
- **7–8**: Strong defensive tone (prebuttals, result excuses, limitations in
  high-impact slots).
- **9–10**: Rebuttal-like / legalistic disclaimer prose throughout.

**Severity Tiers:**
- **Critical**: Rebuttal-like prebuttals, legalistic non-claim lists,
  self-undermining abstract/conclusion, apologetic framing.
- **Major**: Repeated caveats, unbacked result excuses, omitted-experiment
  defenses, promotional compensation.
- **Minor**: Isolated fairness phrasing, single redundant qualifier, minor
  source-attribution self-deprecation.
