---
name: micr-tear-apart
description: Adversarially test and tear apart a repository with anomalyco/tear across property-based tests, model-based tests, concurrent rounds, task and database schedulers, browser components, Cloudflare Workers and Durable Objects, mobile hosts, and multi-process deterministic systems. Use when hunting concurrency, state, or protocol bugs with tear, running iterative or timeboxed tear campaigns, writing tear tests, or replaying, shrinking, viewing, pinning, and exporting tear failures. Do not use for plain unit tests (sequential CRUD, validation, single-example checks), generic duration-boxed work (timeboxed-iterating), or non-tear exploratory QA and bug hunts (bughunt, bugbash, dogfood).
disable-model-invocation: true
---

# Tear apart a repository with tear

Find concurrency, state, and protocol bugs in real application code using `anomalyco/tear`. Run real code with no internal mocks (standing in only for external services at the network boundary), pick the **lightest layer** that reaches each risk, prove every test with a **planted-bug proof**, and confirm every real bug with **exact replay** (`--replay --twice` for MBT, scoped `PBT_REPLAY` without `FlakyFailure` for PBT).

## Live source rule

`anomalyco/tear` ships new flags, hosts, and adapters frequently. Sync with the installed or upstream tool before writing tests or invoking unfamiliar options:

1. **Toolchains and CLI flags:** run `tear --version`, `tear doctor`, and `tear <command> --help` (or `npx -y @anomaly/tear ...`) to verify what is installed and which flags exist in this version.
2. **Upstream agent skill and types:** run `tear skill` (or `npx -y @anomaly/tear skill`), inspect `node_modules/@anomaly/tear/package.json` and its `.d.ts` exports when installed, or read `https://raw.githubusercontent.com/anomalyco/tear/dev/skills/tear/SKILL.md` and `https://github.com/anomalyco/tear/tree/dev/web/book/src/content/docs` for host-specific details.

## Fast path: existing token or recording

When the user supplies an existing replay token (`tpbt1_` or `tpbt2_`) or a `--record` directory to replay, shrink, view, pin, or export, skip Steps 1 through 4 and run only the requested triage flow:

1. **Verify exact replay:** for MBT (`tpbt1_`), run `tear test <target> --test <id> --replay <token> --twice` (check exit codes and divergence per `## Failure modes`); for PBT (`tpbt2_`), run the single-test command with `PBT_REPLAY=<token>` and confirm it reproduces without `FlakyFailure`.
2. **Execute the requested action:** for MBT, run `--shrink <token>` to minimize an unshrunk token, `tear view <dir> --info --json` (or `--video`) to inspect a recording, or `tear pin` + `tear export --pins --runner <vitest|jest|bun>` for TypeScript `*.tear.ts`/`*.system.ts`/`*.tear.tsx` regressions; for PBT, pin the minimal counterexample directly on the property (`.example([...])` in TS, `.example(val)` in Rust, `examples: [.case(val)]` in Swift) rather than calling `tear pin`/`tear export`. If the user asked to fix the bug, fix the root cause, prove the exact replay command now passes, and keep the regression test.
3. **Report:** output the exact commands run, observed exit codes, determinism result, and any created pin or regression file, then stop.

## Step 1: Inspect the repository and toolchains

Before asking the user anything, scan the target repository and local environment:

- **Stack and test setup:** detect language(s) (TypeScript/JS, Rust, Swift, Kotlin), package manager (lockfile), test runner (`bun test`, Vitest, Jest, `node:test`, `cargo test`, Swift Testing/XCTest, Gradle), and existing test directories.
- **High-risk surfaces:** rank concrete bug-prone surfaces by layer:
  - Pure parsers, encoders, serializers, reducers, and data structures -> Property-based tests (PBT).
  - Stateful services, queues, caches, auth/session flows, locks, HTTP/CLI contracts, and async check-then-act paths -> Model-based tests (`*.tear.ts`, Rust/Swift/Kotlin hosts).
  - Multi-process client/server, WebSocket/SSE, Cloudflare Workers/Durable Objects, MySQL transactions, or browser UI components -> Deterministic systems (`*.system.ts`), `browser()` (`*.tear.tsx`), `cloudflare()`, or `mysqlServer()`.
  - iOS or Android app state -> Dial-in mobile hosts (`--listen`).
- **Environment check:** run `tear doctor` (if installed) and check whether you are in a container that blocks Linux `unshare()` (requiring `--no-namespaces` or `TEAR_NO_NAMESPACES=1`).

Read [references/capabilities.md](references/capabilities.md) to match every detected surface to the right `tear` layer, host adapter, and installation path.

**Done when:** you have a ranked shortlist of concrete target surfaces in this repository, the exact install and runner path, and any toolchain gaps identified.

## Step 2: Configure the campaign fields with the user

Read [references/campaign-modes.md](references/campaign-modes.md) for field definitions, defaults, and stop rules.

Extract any fields the user already gave in their prompt. For any unspecified fields, present **one compact configuration block** with concrete defaults derived from Step 1 and ask the user to confirm or change any field before starting:

- **Target scope:** which ranked surfaces, modules, or risk classes to test.
- **Stop rule and budget:**
  - **Iterations:** a fixed number of passes (for example `1` pass for a single test, `3` or `5` passes for a focused hunt).
  - **Timebox:** a wall-clock duration (for example `30m`, `2h`, `overnight` = `8h`), governed by a hard `date +%s` **brake check** before every pass and bounded `tear test --time` slices.
  - **Finite target list:** an explicit list of targets; stop as soon as every item passes verification (finishing early is correct).
- **Layers:** `auto` (lightest layer per target), or restrict to specific layers (`pbt`, `mbt`, `system`, `component`, `cloudflare`, `db`, `mobile`, `native-host`).
- **Intensity:** starting and escalated `--runs`, `--max-steps`, seed ranges (`--seeds`), and PBT profile (`pr` vs `nightly` / `PBT_MAX_RUNS`).
- **Concurrency and scheduling:** `--concurrency` width (default `2` on async/shared-state targets) and `--schedule` (`none`, `random`, `pct`, `pct:<depth>`, or per-stream system schedules), plus `--keep-going`.
- **Finding handling:** `report-only` (reproduce and report, leave app code untouched), `pin-and-export` (MBT: pin `tpbt1_` tokens in `tear.pins.json`, export Vitest/Jest/Bun static DST regressions for TS targets, and optionally mask filed bugs with `knownBug()`; PBT: pin minimal counterexamples with `.example(...)` / `examples:`), or `fix-and-verify` (reproduce, fix root cause, prove exact replay passes, keep regression).
- **Retention and evidence:** `keep-tests` (wire suite into project scripts) vs `ephemeral-hunt` (report and exported regressions only), plus whether to capture `--record` / `tear view` artifacts on failures.
- **Parallelism:** `single` (linear passes in one agent) or `fan-out` (parallel subagents over disjoint targets with on-disk shared state, for multi-surface or >= 1h timeboxed campaigns).

If the user already supplied their parameters or asked you to proceed with defaults, state the active configuration in five lines and begin immediately.

**Done when:** every campaign field has an explicit value and the stop law (iteration count, epoch deadline, or finite target list) is locked.

## Step 3: Install tear and initialize run state

1. **Install only what the chosen layers need:**
   - TypeScript/JS: install `@anomaly/tear` as a dev dependency with the repo's package manager (plus `@anomaly/tear-browser` or `@anomaly/tear-cloudflare` only when those hosts are in scope). Remember `tear test` requires Bun on `PATH` for `*.tear.ts`/`*.system.ts`/`*.tear.tsx`, while PBT runs inside the project's existing runner. Add `.tear-failures/` to `.gitignore` when keeping PBT tests.
   - Rust, Swift, Kotlin: follow the exact installation entries in [references/capabilities.md](references/capabilities.md). Never run `tear init` inside an existing project or point a committed manifest at a scratch checkout path.
2. **Create disposable campaign state (multi-iteration, timeboxed, or fan-out runs):** create a scratch directory outside git (for example `~/.tear-campaigns/<slug>/`) holding:
   - `progress.md`: single source of truth for active config, stop law/deadline epoch, target checklist, pass history, confirmed findings (identity, shrunk steps or minimal counterexample, `tpbt1_`/`tpbt2_` token, replay verification status), and queued next angles.
   - `cheatsheet.md`: working build/run commands, env flags (such as `--no-namespaces`), and project gotchas so later passes and subagents never re-pay discovery cost.

**Done when:** `tear doctor` confirms the needed toolchains work, the selected packages resolve, and (for multi-pass runs) `progress.md` and `cheatsheet.md` exist with the computed deadline or target list.

## Step 4: Execute the hunting loop

Use `tear skill` from the installed CLI for model and property test templates. Read [references/writing-and-triage.md](references/writing-and-triage.md) for campaign checks and failure triage. Follow this pass order for each target:

### Top-of-pass brake check

Before every pass, evaluate the locked stop law from [references/campaign-modes.md](references/campaign-modes.md):

- **Timebox:** run `date +%s` and compare against the deadline epoch. Stop if the deadline passed or the remaining time cannot fit one useful pass. Pass a bounded `--time <slice>` to `tear test` so one search batch never overruns the deadline. Never idle or sleep out the clock, and never stop an open-ended timebox early because progress "looks good".
- **Iterations:** stop once the configured iteration count completes.
- **Finite list:** stop as soon as every enumerated target is verified done. Never invent busywork.

### Pass 1 per target (small, fast, proven)

1. Pick the lightest layer for the target. Write one focused test beside the project's existing tests:
   - Model test: one host, 2 to 4 core actions, 1 to 2 named invariants, `maxSteps` around 10 to 12, and `concurrency: 2` whenever the target runs concurrently in production. Never build a shadow model.
   - Property test: small input ranges (integers 0..10, few distinct keys, short arrays) so boundaries collide often, checking the whole contract.
2. Run the baseline (`tear test <file> --runs 100` or the project's PBT runner).
   - If the baseline already fails, you may have found a real bug: verify with **exact replay** (`--replay <token> --twice` for MBT, or `PBT_REPLAY=<token>` on that single test for PBT). Handle it according to the user's **finding handling** rule.
3. **Planted-bug proof (mandatory):** prove every new test can catch a defect before trusting a green run. Temporarily plant one realistic fault (or declare `bug: "name"` with `--plant-bug`), watch the test fail with a shrunk trace and replay token, replay the token once, then revert the planted fault (or confirm `--fixed` passes) and verify baseline passes again. Never leave a planted bug in app code.

### Later passes (escalate systematically)

When Pass 1 is green and budget remains, escalate one dimension per pass (or dispatch disjoint targets in parallel in `fan-out` mode per [references/campaign-modes.md](references/campaign-modes.md)):

1. Add edge actions: cancellation, retries, timeouts, partial streams, invalid transitions, restarts, or eviction.
2. Widen concurrency and scheduling: `--concurrency 3`, host schedulers (`EffectHostScheduler`, `StepScheduler`, `DbGates` / `mysqlServer`), and `--schedule pct` or `--schedule random`.
3. Add external fault boundaries: fake `services` (chunked SSE, 429s, dropped connections, out-of-order replies) or lift into a multi-process `*.system.ts` or `*.tear.tsx` component test.
4. Push search depth and multi-bug collection: raise `--max-steps`, `--runs`, `--seeds A..B`, `--keep-going`, `--quiet-runs`, `--weight`, and verify reachability with `w.collect` + `cover` (check `actions never chosen` in output).
5. When a real bug blocks deeper exploration and **finding handling** is `pin-and-export` or `report-only`, pin/record it first, then mask it with `knownBug("name", { issue })` so `--masks skip` keeps hunting for additional distinct bug identities.

Update `progress.md` and `cheatsheet.md` after every pass.

**Done when:** the locked stop law triggers legally, every new test passed its planted-bug proof, and every claimed bug is confirmed by exact replay with zero unverified claims.

## Step 5: Preserve regressions, clean up, and report

1. **Apply finding handling:**
   - `report-only`: ensure app code has zero modifications; keep confirmed shrunk traces and replay commands.
   - `pin-and-export`: for MBT, run `tear pin` to record `tpbt1_` tokens in `tear.pins.json` and `tear export --pins --runner <vitest|jest|bun>` on TypeScript `*.tear.ts`/`*.system.ts`/`*.tear.tsx` targets (keep `tear test --replay` commands for Rust/Swift/Kotlin hosts); for PBT, pin the minimal counterexample directly on the property (`.example([...])` in TS, `.example(val)` in Rust, `examples: [.case(val)]` in Swift).
   - `fix-and-verify`: fix the root cause in app code, rerun the exact failing `--replay <token>` (MBT) or scoped `PBT_REPLAY=<token>` (PBT) to confirm it now passes, rerun the full batch (`--runs 200+` or full PBT suite), and preserve the regression using the layer's mechanism above.
2. **Capture visual evidence when useful:** for multi-host or browser failures, run `--record <dir>` and inspect with `tear view <dir> --info --json` (or export `--video` when requested).
3. **Wire or clean up:** if `keep-tests` is active, add a concise script (such as `"test:tear": "tear test ..."`) next to existing test scripts and verify all tests pass; if `ephemeral-hunt`, remove temporary scratch test files and planted artifacts while keeping the report and any requested exported regressions. Confirm `git status` contains no accidental planted bugs or scratch state.
4. **Deliver a grounded report** containing only commands you actually ran and output you observed:
   - Active configuration and stop reason (passes run, elapsed time, trials and steps executed).
   - **Confirmed bugs table (deterministic replay only: `--twice` pass for MBT, scoped `PBT_REPLAY` without `FlakyFailure` for PBT):** failure identity, layer/target, shrunk step count or minimal counterexample, status (reported / pinned+exported / fixed+verified), and exact copy-pasteable replay command. List any MBT trace that failed `--twice` or PBT failure reporting `FlakyFailure` in a separate `UNCONFIRMED (nondeterministic replay)` section.
   - **Tests added and planted-bug proofs:** each test file, assertions verified, planted bug caught, and final passing command.
   - **Coverage gaps and next angles:** any `actions never chosen`, unreached `cover` labels, missing toolchains, or untouched surfaces worth a follow-up run.

**Done when:** all temporary edits and planted bugs are gone, retained tests and exported regressions pass, and every finding in the report is backed by a verified command and replay token.

## Failure modes

| Failure mode                                                                                                    | Protection                                                                                                                                                                                                                                                                                |
| --------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Exit code `2` (inconclusive, zero trials, or passing token to `--shrink`) or `3` (usage, build, or infra error) | Never count exit `2` as pass and never report exit `3` as an app bug; fix the command, increase the time slice, or report the infrastructure blocker directly.                                                                                                                            |
| `--replay --twice` reports `diverged across replays` (MBT) or `PBT_REPLAY` reports `FlakyFailure` (PBT)         | Refuse to list the finding as a confirmed deterministic bug; isolate the clock/randomness/concurrency leak (virtual clock, strip timestamps from `observe`, `TEAR_DET=1`, or move async/stateful races from PBT into an MBT host) or label it `UNCONFIRMED (nondeterministic replay)`.    |
| Leftover planted bug or unauthorized app edit                                                                   | Check `git diff` before and after every planted-bug proof, restore app files immediately if a run aborts, and refuse any app-code edits outside `fix-and-verify` mode.                                                                                                                    |
| Container seccomp blocks Linux `unshare()`, or a required toolchain is missing in `tear doctor`                 | On `unshare()` permission failure, retry once with `--no-namespaces` (or `TEAR_NO_NAMESPACES=1`); when a toolchain is missing (such as Bun for TS model tests or Swift on Linux), stop and report or downgrade to a ready layer (such as PBT in the project's runner) instead of looping. |
| Stale `tpbt1_` token after test edits, or subagents unavailable in `fan-out` mode                               | When `--replay` prints `stale token`, rerun `tear test` to mint a fresh token rather than trusting the stale check; when subagents are unavailable, fall back to `single` linear passes and record the downgrade in `progress.md`.                                                        |

## References

- [references/capabilities.md](references/capabilities.md): complete `anomalyco/tear` feature map across all 3 layers, all 9 host/adapter types, deterministic systems, Rings 0 to 3, CLI commands, PBT environment variables, and live doc pointers.
- [references/campaign-modes.md](references/campaign-modes.md): campaign configuration fields, defaults, iteration vs timebox vs finite stop laws, escalation ladder, stall recovery, on-disk shared state, and parallel subagent fan-out protocol.
- [references/writing-and-triage.md](references/writing-and-triage.md): no-shadow-model rules, concurrency and scheduling, failure identity, `knownBug`/`--masks`, `w.collect`/`cover`, `--twice` debugging, `tear view`, and `tear pin`/`tear export`.
