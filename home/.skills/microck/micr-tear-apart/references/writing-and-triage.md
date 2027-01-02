# Writing high-signal tear tests and triaging failures

Use this reference in Step 4 and Step 5 to avoid common tear mistakes, write clean tests without shadow models, debug nondeterminism, and turn shrunk failures into permanent regressions.

## 1. Non-negotiable authoring rules

- **No shadow models:** never re-implement the code under test inside the test to compare outputs. Read the real app via `w.snapshots` and `w.apps`; keep optional `state()` tiny (a few JSON fields the app cannot tell you, such as created IDs or already-claimed tasks). If `state()` starts mirroring business logic, cut it down.
- **Name every assertion:** always pass a short stable name to `expect(actual, "name")` and `assert(cond, "name", message)`. Tear derives failure identities (`assert:<name>`) from that name and uses it to group `--keep-going` buckets and keep shrinking on the same symptom.
- **Keep `choices` and `check` read-only, and `choices` synchronous:** read `w.snapshots`, `w.apps`, `w.calls`, and `w.state`; never mutate `w.state` or `await` the app inside `choices` or `check`. Update `w.state` only in `act` and `reply`.
- **Keep test code deterministic:** never call wall-clock `Date.now()`, `Math.random()`, or live external networks inside test hooks. Use tear's choice tape (`choice`, `generated("name", g.*)`) and virtual clock (`clock: "virtual"` or `env` advance).
- **Use `import.meta.url` for paths:** tear runs `*.tear.ts` and `*.system.ts` with the test file's folder as working directory, not the caller's cwd. Resolve paths with `fileURLToPath(new URL("../...", import.meta.url))`.
- **Keep input domains small:** use small integer ranges (0..10), 2 to 4 distinct keys/users, and short arrays so boundary collisions, races, and wrap-arounds trigger quickly instead of hiding in a giant space.
- **System routing rule (`*.system.ts`):** route actions by the shape `choices()` returns, never by imperative `w.hosts` calls: return `{ <node>: action }`, `service(name, call, part)`, or an `env.*` action. Any other shape fails with `unknown-route`.
- **Rust PBT discard gotcha:** in Rust `tear-pbt`, use the macro `assume!(cond)` (a bare `cx.assume(cond);` compiles with only an unused-`Result` warning and discards nothing). In Swift `TearPBT`, use `try cx.assume(cond)`.

## 2. Concurrency, scheduling, and coverage

- **Concurrent rounds:** `concurrency: 2` (or `3`) runs multiple actions in the same tick through the host's `round`. Offer racing actions multiple times in `choices()` (such as two workers claiming) so both halves of a round can pick the racing operation. Override `round: (app, actions) => Promise.all(actions.map(...))` when true concurrent fan-out is required.
- **Reply order in a round:** replies in a concurrent round arrive in arbitrary order. Assert global conservation and consistency in `check` at quiet; assert on an individual `reply` only when that reply is wrong regardless of order (such as double-claiming the same ID).
- **Task and DB schedules:** pass `--schedule pct` (prioritizes low-depth bug-inducing preemptions) or `--schedule random` whenever the host exposes a scheduler (`EffectHostScheduler`, `StepScheduler`, `DbGates`/`mysqlServer`) or when running a `*.system.ts` (per-stream example: `--schedule switch=pct,runtime:server=pct,db:server=pct`).
- **Coverage verification:** call `w.collect(tag, category?)` inside `check` (up to 64 distinct labels per check) and declare `cover: { "label": 5 }` on `test({...})` (`0` means at least once) to catch vacuous tests that never reach interesting states. In PBT, use `cx.collect(label)` + `.cover(label, minPercent)` and inspect `PBT_STATS=1`. Always check `actions never chosen:` in `tear test` output.

## 3. Triaging failures, determinism checks, and masking

1. **Always replay and check determinism:**
   ```sh
   tear test <target> --test <id> --replay <tpbt1_token> --twice
   ```
   - Exit 1 with identical exchanges confirms a genuine deterministic failure.
   - If `--twice` reports `diverged across replays`, it prints the exact first step and field that differed. Fix the leak (inject a virtual clock/ID source, strip wall-clock timestamps from `observe`/replies, or enable Ring 1 with `TEAR_DET=1`) before trusting the test.
   - For PBT, rerun the printed `PBT_REPLAY=tpbt2_...` command scoped to that single property (tokens bind to the property identity and fail if applied to another property).
   - If a container rejects Linux namespaces, rerun with `--no-namespaces` (or `TEAR_NO_NAMESPACES=1`).
2. **Collect multiple bugs in one batch:** use `--keep-going` (plus `--quiet-runs N` on single-host tests) so tear shrinks and reports every distinct failure identity instead of stopping on the first one.
3. **Mask filed bugs to keep hunting:** once a real bug is confirmed and recorded (or pinned), throw `knownBug("short-name", { issue: "ISSUE-123" })` when that known condition triggers. Default `--masks skip` ends those trials cleanly so remaining runs explore past the known bug; `--masks run` turns them back into failures.
4. **Pending sends:** uncompleted sends at trial end fail as `pending-act:<host>:<tag>` unless `allowPending: true` is intentional.

## 4. Recording, viewing, pinning, and exporting regressions

- **Record and inspect a shrunk failure:**
  ```sh
  tear test <target> --test <id> --replay <token> --record ./rec
  tear view ./rec --info --json
  tear view ./rec                     # interactive offline player
  tear view ./rec --video bug.mp4     # H.264 video (requires ffmpeg)
  ```
- **Walk reachable states interactively while writing a test:**
  ```sh
  tear view --explore <target> --depth 20 --branches 2
  ```
- **Pin tokens and export static Vitest / Jest / Bun regression tests:**
  ```sh
  tear pin <target> <tpbt1_token> --id <stable-id>
  # or from a recording: tear pin --from ./rec
  tear export --pins --runner vitest   # or jest | bun
  tear export --pins --check           # CI drift check
  ```
  For PBT fixes, pin the minimal counterexample directly in the property with `.example([...])` (TS), `.example(val)` (Rust), or `examples: [.case(val)]` (Swift).
