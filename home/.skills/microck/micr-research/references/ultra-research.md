# Ultra research

Start this workflow only when the user explicitly asks for **Ultra research**. A long deadline, a quoted phrase, a comparison of research modes, or a provider's `--mode ultra` does not activate it. For a request to check a hosted job alone, use [Existing runs](deep-research.md#existing-runs).

Begin directly with Ultra research before forming an answer or running Deep research. Do not start from a Deep research draft. Apply the [Deep research evidence rules](deep-research.md#starting-deep-research) and [source routes](../SKILL.md) throughout. A hosted report can enter as raw leads, never as a finished or verified answer. The coordinator owns the run directory, the budget, and the final delivery. Check [resource limits](#when-resources-are-limited) before dispatch.

## Set up the isolated run directory

Resolve ambiguous subjects before dispatch: overloaded names, unspecified versions or editions, overlapping scopes, implicit time windows, or undefined units and denominators. Lock resolved scope in `brief.md` without suggesting conclusions, or ask one focused clarifying question when interactive and ambiguity materially changes the answer.

Classify the brief (`Decision`, `Explanatory`, `Investigative`, or hybrid) and write one neutral `brief.md` inside a fresh run directory outside the project:

```text
brief.md   Original questions, resolved subjects, brief type, criteria, permitted & high-value specialist routes, explicit caps, stop limits
best.md    Incumbent verified complete report (the ONLY artifact handed across clean-reset waves)
state.md   Coordinator-only telemetry: wave count, budget/clock, promotion verdicts, closed dead routes, pending job IDs
waves/     Disposable per-wave candidate reports and evaluator audits (never shown to later workers)
```

**Enforce clean-artifact amnesia.** Workers never see `state.md`, `waves/`, peer candidates, rejected drafts, experiment ledgers, or evaluator prose logs. Only `brief.md` (and `best.md` plus a stateless stretch target on Wave 2+) crosses into a worker's context. Never store secrets or raw transcripts.

If the user imposed a tight total source cap (for example, `<= 24` documents across the whole run), you may add a neutral URL-indexed raw text folder `cache/` so workers can reuse already-fetched verbatim pages by exact URL without browsing peer fetch lists or notes. Otherwise give each worker a full independent source allowance rather than starving parallel researchers inside one single-agent cap.

## Wave 1: parallel uncontaminated complete-artifact discovery

Dispatch at least two fresh researchers in parallel with clean, isolated contexts. Run Wave 1 **unhinted from scratch** with no shared conclusions and no peer visibility.

- **Every worker writes a complete, self-contained candidate report (`candidate.md`) answering the entire brief**, with inline citations and primary URLs. Never split one question into chapter fragments or compressed finding tuples for a blind coordinator to stitch together.
- Encourage distinct starting angles or evidence classes across parallel workers while letting every worker cover the full scope of the brief. For product, tool, tech, or current-events briefs, pair official/primary records (docs, specs, filings, benchmarks) with practitioner and live evidence (GitHub issues, Reddit via `reddit` CLI, X via `x.md`/`x-cli`, case histories). Skip social routes for pure statutory, academic, archival, or primary-filing briefs.

> Work strictly from `brief.md` and permitted routes. Independently investigate the full question, test plausible rival explanations or failure cases, verify decisive claims against primary originals, and deliver one complete, self-contained `candidate.md` with inline citations and explicit limits. Stop within your time, source, and length allowances.

## Evaluate host-isolated and promote monotonically

Give a fresh evaluator who did none of the research ONLY `brief.md` and the **anonymized complete candidates** (`A`, `B`, ...). On Wave 2+, include the incumbent `best.md` anonymized alongside the new candidates so every promotion is tested head-to-head.

1. **Brief-first checklist.** Before reading candidates, list the core questions, causal or comparative links, counter-evidence, boundary conditions, and precision standards a complete answer must establish.
2. **Primary-source spot audit.** Re-open decisive cited URLs (or repeat decisive calculations), verify dates, versions, units, and denominators, trace syndicated copies to one origin, and catch unsupported leaps, missing specifics, over-hedged vagueness, or bloated repetition (restating the same numbers, credits, rules, or tables across multiple sections without adding new evidence).
3. **Monotonic promotion.** Pick the single strongest verified complete candidate.
   - **Monotonicity rule:** On Wave 2+, replace `best.md` **only** when a new candidate strictly improves on the incumbent `best.md` in blind comparison **and** preserves `best.md`'s verified decisive facts, relations, citations, and qualifications without inflating length through redundant restatements. If no new candidate beats `best.md`, keep `best.md` unchanged.
4. **Stateless stretch targets (no prose handoff).** Return two short target lists (3–5 sharp bullets each, zero prose summaries of rejected drafts, zero writing advice, and never reference candidate labels such as `A`, `B`, or `cand_1`):
   - **`tight` targets:** Specific claims in `best.md` needing primary-source proof or correction, dropped specifics (exact dates, names, versions, units), weak causal links, or under-sourced counter-evidence.
   - **`bold` targets:** Omitted angles, rival explanations, edge cases, or untouched primary or practitioner evidence classes missing from `best.md` (including relevant GitHub, Reddit, or X leads surfaced by losing candidates, phrased strictly as open targets to verify independently against primary records where possible).

## Wave 2+: clean-reset climb with diversified stretch targets

Whenever budget and time permit and the plateau check below says `CONTINUE`, launch two fresh parallel clean-reset workers with **total amnesia** of all prior scratch work, failed paths, and evaluator notes. Give each worker ONLY `brief.md`, the current `best.md`, and its assigned stretch target:

- **Slot 1 (`tight`: Verification & Precision):** Audit `best.md` against the `tight` targets. Verify or correct weak claims at primary sources, restore missing exact specifics and relations, sharpen counter-evidence, edit in place rather than appending duplicate summaries or tables, and write a complete, self-contained improved `candidate.md` preserving every verified strength of `best.md`.
- **Slot 2 (`bold`: Blind-Spot & Structural Expansion):** Treat `best.md`'s framing as incomplete. Independently investigate the `bold` targets (omitted mechanisms, rival hypotheses, counter-examples, untouched primary records), integrate verified breakthroughs directly into the report's structure without restating existing sections, and write a complete, self-contained `candidate.md` preserving `best.md`'s verified core.

Send `{incumbent best.md, Slot 1 candidate, Slot 2 candidate}` anonymized to a fresh evaluator under the monotonic promotion rule.

If `tight` fixed verified errors **and** `bold` uncovered major verified breakthroughs so neither single candidate dominates the other, either promote the stronger one and pass the remaining gap into the next clean-reset wave, or run one bounded clean synthesis pass over `{brief.md, Slot 1, Slot 2}` that keeps each fact, credit, and table in one canonical section (never bolting duplicate donor tables or restated blocks onto the base) and **promote it only if a fresh blind evaluation verifies it beats `best.md`, Slot 1, and Slot 2**. Never ship an unverified merge.

## Two-Gate plateau referee and budget control

Track one wall clock and one spend, call, and source ceiling in `state.md`, always reserving capacity for evaluation and delivery. Count concurrent wall time once, give workers explicit return times, and follow [hosted job limits](deep-research.md#hosted-research) before any billable call.

After each evaluated wave, run a compact **Two-Gate plateau check** (by the evaluator or coordinator from `brief.md`, wave verdicts, and remaining budget):

1. **Gate 1 (Past initial climb):** Wave 1 and at least one clean-reset climb wave (Wave 2) have completed, OR remaining time/budget cannot fit another full wave plus evaluation.
2. **Gate 2 (Plateau / diminishing returns):** The last wave produced no macro improvement (no new promoted `best.md`, only minor phrasing edits, repeated source origins, or no feasible remaining check within `brief.md`'s core scope likely to alter the conclusion, fix a material error, or close a substantive gap; peripheral side quests and unreachable private records do not justify another wave).

Stop and deliver `best.md` when **both Gate 1 and Gate 2 hold**, when permitted routes are exhausted, or on binding limits or cancellation. For a requested [minimum duration](deep-research.md#starting-deep-research), keep running clean-reset climb waves on fresh angles or deeper primary verification until the minimum time or genuine saturation is reached; never pad a single session or repeat identical searches.

On resume after interruption, read `state.md` and `best.md`, [reconcile pending jobs](deep-research.md#recover-before-replacing), and launch the next clean wave from `best.md`.

## Output caps and delivery

- **Single canonical location (anti-repetition).** State each decisive figure, date, credit, rule, and table once in its primary section or table; use the opening summary for high-level conclusions only, and never restate detailed tables, gap lists, or raw source blocks across multiple sections during refinement waves or merges.
- **Explicit output caps.** Treat any user-specified word, character, bullet, or structure cap as a hard limit in every wave and during evaluation. Trim repetition and filler first; preserve decisive findings, exact specifics, explicit relations, essential qualifiers, and primary citations.
- **Adaptive output (when uncapped).** Match form and depth to brief type and evidence complexity (recommendation and reversal conditions for decisions; causal model and boundary conditions for explanations; verified timeline, conflicts, and gaps for investigations).

Deliver the verified incumbent `best.md` following [Deliver](deep-research.md#deliver), stating unresolved gaps, stopping limits, and any hosted job IDs or result paths.

## When resources are limited

- **One worker slot:** Run two fresh Wave 1 passes sequentially -> evaluate and promote `best.md` -> run one clean-reset Wave 2 climb (`medium` target combining top verification and blind-spot bullets) -> evaluate monotonically against `best.md`.
- **No delegation permitted:** Write an initial complete `best.md`, run an explicit brief-first audit to list weak claims and blind spots, execute a separate targeted search pass on those gaps, and promote the revised draft only where primary sources confirm an improvement; disclose which independent roles were missing.
- **Tight total source cap:** Do not fragment a small cap (e.g., `<= 24` total sources) into four tiny workers. Allocate generous Wave 1 shares with the neutral URL `cache/` and reserve enough fresh opens for one focused Wave 2 climb plus primary verification.
- **No durable storage outside the project:** Keep compact state in session and disclose limited resumability. Never claim independence, persistence, or verification that did not occur. If a missing capability was required by the user, report the blocker.
