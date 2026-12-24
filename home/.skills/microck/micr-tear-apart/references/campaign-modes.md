# Campaign configuration, timeboxing, and iteration control

Use this reference in Step 2 and Step 4 to configure the user's run cleanly and enforce strict stop laws across iterative, timeboxed, and parallel campaigns.

## 1. User-configurable campaign fields

Present only the fields the user has not already set, pre-filled with smart defaults from Step 1's repository scan:

| Field | Options | Default rule |
| --- | --- | --- |
| **Target scope** | Whole repo, named modules/files, or specific risk class (races, parsers, auth, API, UI, Worker/DO, DB) | Top 1 to 3 highest-risk stateful/concurrent/parsing surfaces from repo scan |
| **Budget / Stop rule** | `iterations: N` (e.g. `1`, `3`, `5`), `timebox: <duration>` (e.g. `20m`, `1h`, `4h`, `overnight` = `8h`), or `finite-list` (named targets) | `1` pass if user asked to "add a tear test"; `3` iterations if user asked to "tear apart" / "hunt bugs" without a duration; exact `timebox` whenever user specifies a duration |
| **Layers** | `auto`, or subset of `pbt`, `mbt`, `system`, `component`, `cloudflare`, `db`, `mobile`, `native-host` | `auto` (lightest layer that reaches each target's risk) |
| **Search intensity** | `quick` (`--runs 100`, `maxSteps 12`), `standard` (`--runs 300`, `maxSteps 24`), `deep` (`--runs 1000+`, `--seeds 1..10`, `PBT_PROFILE=nightly`), or custom numbers | Start at `quick` on Pass 1 and escalate toward `standard` / `deep` on later passes |
| **Concurrency & scheduling** | `concurrency`: `1` (serial) or `2`-`4`; `schedule`: `none`, `random`, `pct`, `pct:<depth>`, or per-stream; `keep-going`: on/off | `concurrency: 2` on async/shared-state code; `--schedule pct` whenever a scheduler, system switch, DO gate, or DB proxy exists; `--keep-going` on Pass 2+ |
| **Finding handling** | `report-only`, `pin-and-export`, or `fix-and-verify` | `pin-and-export` for TypeScript repos (or `report-only` for audit-only / non-TS repos). Never edit app code to fix a real bug unless `fix-and-verify` is selected. |
| **Retention & recording** | `keep-tests` vs `ephemeral-hunt`; `record`: `on-failure` (multi-host/UI) / `always` / `off` | `keep-tests`, `record: on-failure` for systems/browser |
| **Parallelism** | `single` (linear passes) vs `fan-out` (parallel subagents over disjoint targets) | `single` for <= 3 targets or <= 30m; `fan-out` for >= 4 disjoint targets or timeboxes >= 1h |

## 2. Stop machine (the only legal stops)

Classify the run at Step 2 and write the classification and budget into `progress.md`:

1. **Deadline passed (`timebox` mode):** run `date +%s` at the top of every iteration before starting work. If `now >= deadline_epoch`, or if the remaining seconds cannot fit one meaningful unit (author/escalate + run + verify), stop cleanly. Let an in-flight batch finish and consolidate before stopping.
2. **Iteration count reached (`iterations` mode):** stop after iteration `N` finishes and consolidates.
3. **Finite list exhausted (`finite-list` mode):** every listed target has passed its Pass-1 baseline, planted-bug proof, and configured escalation passes. Stopping early when the list finishes is correct; never invent busywork to pad remaining time.
4. **User stops:** always honor a user stop immediately.

Forbidden behaviors:
- Never stop an open-ended `timebox` run early because pass 1 "looks good enough" or "found nothing obvious".
- Never call `sleep` to burn remaining clock time.
- Never manufacture bookkeeping-only passes (renaming variables, re-reading unchanged files, syncing counts across multiple ledgers) just to stay busy.

### Mapping wall-clock timebox to `tear test --time`

Inside a timeboxed run, bound each `tear test` invocation with `--time <slice> --progress` so one deep batch never overshoots the outer deadline:
- Reserve at least 15% of the remaining budget (or 2 minutes minimum) for shrinking, exact replay verification (`--replay --twice` for MBT, scoped `PBT_REPLAY` for PBT), and final consolidation.
- Note that `tear test --time` accepts `30s`, `5m`, `1h`, or plain seconds (not compound forms like `5m30s`), and still lets an in-progress trial and its shrink complete cleanly.

## 3. Escalation ladder (multi-iteration and timeboxed runs)

Progress cleanly from shallow coverage to adversarial fault finding:

| Pass | Goal | Concrete escalation |
| --- | --- | --- |
| **Pass 1** | Establish working signal | Smallest test on top target(s): 2 to 4 actions, 1 to 2 named invariants, `maxSteps: 10-12`, `concurrency: 2` if async. Run baseline, prove planted bug, replay token, revert. |
| **Pass 2** | Exercise hard transitions | Add cancellation, retries, timeouts, duplicate/out-of-order inputs, boundary values, and error paths. Enable `--keep-going`. Check `actions never chosen` and add `w.collect` / `cover`. |
| **Pass 3** | Drive interleavings | Turn on `--schedule pct` (or `random`) with host schedulers (`EffectHostScheduler`, `StepScheduler`, `DbGates`/`mysqlServer`), widen `--concurrency`, and raise `--runs` and `--max-steps`. |
| **Pass 4** | Break external and cross-process boundaries | Stand in for external APIs (`services`) with chunked streams, 429s, and cut connections, or lift interacting services/UI into `*.system.ts` or `*.tear.tsx`. |
| **Pass 5+** | Broaden surfaces and deep fuzz | Move to the next unexamined high-risk module, run multi-seed batches (`--seeds 1..20`, `--time 5m`), `PBT_PROFILE=nightly` / `PBT_MAX_RUNS=10000`, and `--weight` sweeps toward rare states. |

### Stall recovery (open-ended timebox with time left)

If a pass finds no new bugs and time remains, do not stop. Apply one of these reframes on the next pass:

1. **Shift target surface:** move from an exhausted module to the next unexamined stateful, parsing, or boundary module.
2. **Tighten invariants:** inspect whether assertions only checked "did not throw" instead of domain conservation laws (no lost items, no double claim, monotonic versions, exact round-trip, state agreement across nodes).
3. **Inspect coverage blindness:** check `actions never chosen`, add `w.collect` labels on rare branches, use `--weight` to push exploration into starved branches, or inspect reachable states with `tear view --explore`.
4. **Upgrade the layer:** if a local single-process test is clean, move to a process host (`js()`, `browser()`, `cloudflare()`, `mysqlServer()`) or a multi-node `*.system.ts` where network reordering and clock jumps live.

## 4. On-disk shared state (single source of truth)

For multi-iteration, timeboxed, or `fan-out` campaigns, maintain two compact files in a scratch folder outside git (such as `~/.tear-campaigns/<slug>/`):

### `progress.md`
- **Header:** repo path, stop mode (`iterations` / `timebox` / `finite-list`), deadline epoch (if timeboxed), concurrency cap (if fan-out), active field values.
- **Target table:** `target | layer | status (todo/doing/done) | planted-bug-proof | findings | test file`.
- **Confirmed findings table:** `id | identity | target | shrunk steps / counterexample | replay command | replay verification | disposition`.
- **Compact pass log:** one line per pass (timestamp, pass #, action taken, trials/steps, outcome).

### `cheatsheet.md`
Seeded with headings only (`## Environment & toolchains`, `## Build & run commands`, `## Host & determinism gotchas`, `## Known masks`). Append every hard-won repo fact (such as `--no-namespaces`, Bun conditions, fixture setup, or flaky clock sources) immediately so no later pass or subagent re-discovers it.

## 5. Parallel subagent fan-out (`parallelism: fan-out`)

Use parallel fan-out only when multiple **disjoint** surfaces exist (separate modules, separate test files, no shared edit target) and the platform supports subagents:

1. **Independence rule:** dispatch parallel subagents only over disjoint files/surfaces. Units that touch the same test file or shared app module run serially across successive batches.
2. **Concurrency cap:** never exceed the platform's subagent cap in one batch.
3. **Pass state by reference:** give every subagent the file paths to `progress.md` and `cheatsheet.md` plus one short unit delta (target surface, layer, pass goal, and finding-handling rule). Instruct each subagent to read `cheatsheet.md` first, append any newly discovered repo quirk back to `cheatsheet.md`, persist detailed logs to `units/<unit-id>.md`, and return a compact structured status (pass/fail, planted-bug proof result, replay tokens, files touched).
4. **Orchestrator stays lean:** check `date +%s` before every batch, never ingest raw verbose command dumps into orchestrator context, and enforce the verification gate (planted-bug proof + exact replay verification on every claimed finding: `--replay --twice` for MBT, scoped `PBT_REPLAY` without `FlakyFailure` for PBT) before flipping a target to `done` in `progress.md`.
