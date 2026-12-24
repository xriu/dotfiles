# anomalyco/tear complete capability map

Use this reference in Step 1 and Step 2 to select the lightest layer, right host adapter, and exact CLI workflow for any target repository. Always check `tear <command> --help` and `tear skill` when verifying flags in newer versions.

## 1. The three layers (pick the lightest that reaches the risk)

| Risk in the codebase | Layer | Tooling | Runs in |
| --- | --- | --- | --- |
| Single example, input validation, sequential CRUD, known regression | **Plain unit test** (skip tear) | Project's existing test framework | Project's test runner |
| Rule holding for **every input** with no history: parsers, encoders, serializers, reducers, data structure laws | **Property-based testing (PBT)** | `@anomaly/tear/pbt` (TS), `tear-pbt` (Rust), `TearPBT` (Swift) | `bun test`, Vitest, Jest, `node:test`, `cargo test`, Swift Testing, XCTest |
| **Sequences of actions** against stateful code or **overlapping concurrent calls** (queues, caches, locks, APIs, auth flows) | **Model-based testing (MBT)** | `test({...})` in `*.tear.ts`, Rust `tear-host`, Swift `TearHost`, Kotlin `tear-host` | `tear test` |
| Stateful UI component (debounce, stale fetch race, optimistic submit, focus trap) | **Single-file component test** | `*.tear.tsx` / `*.tear.jsx` with `browser()` + `export function mount()` | `tear test` (headless Chromium) |
| Multiple processes talking (client + server, browser + backend, Worker + Durable Objects, WS/SSE races) | **Deterministic system** | `*.system.ts` composing process hosts, `links`, fake `services`, and `env` | `tear test` |
| Shrunk `tear test` failure promoted to every-commit CI regression | **Static DST test** | `tear pin` + `tear export` into `@anomaly/tear/vitest`, `/jest`, or `/bun` | Vitest, Jest, or Bun (with Rings 0 to 3 determinism) |

## 2. All host and adapter shapes

| Host / Adapter | Import / Package | What it runs and controls |
| --- | --- | --- |
| **Local host** | `host({...})` from `@anomaly/tear/mbt` | Real app inside the test process. Hooks: `open`, `act`, `observe`, `settle`, `scheduler`, `close`, `clock: "virtual"`, `round`. Start here for single-process TS tests. |
| **JS / TS process host** | `js()` from `@anomaly/tear/host/js` | Bun or Node (`engine: "node"`) child process with in-band network, virtual timers, and Ring 0 to 2 native determinism. |
| **Effect host** | `effectHost()` from `@anomaly/tear/host/effect` | Effect 4 apps with `EffectHostScheduler` so `--schedule` controls fiber interleaving. |
| **Browser & component host** | `browser()` from `@anomaly/tear-browser` | Headless Chromium with CDP virtual time, seeded randomness, in-band `fetch`/`XHR`/`EventSource`/`WebSocket`, and automatic frame screenshots. Powers both `*.system.ts` web nodes and single-file `*.tear.tsx` component tests. |
| **Cloudflare Workers / DO host** | `cloudflare()` from `@anomaly/tear-cloudflare` | Emulates Worker, Durable Object input gates, alarms on virtual clock, D1, KV staleness, and Queues redelivery from `wrangler.toml`. |
| **MySQL wire-proxy host** | `mysqlServer()` / `DbGates` from `@anomaly/tear/host/db` | Puts a wire proxy in front of a real MySQL server (`TEAR_MYSQLD` / `TEAR_MYSQL_URL`) so every SQL statement across connections becomes a schedulable choice point (lost updates, lock waits, deadlocks). |
| **Rust native host** | `tear-host` crate (`Host`, `Test`, `serve_tests`, `StepScheduler`, `parallel_round`, `expect_eq!`) | Cargo crate passed directly to `tear test path/to/Cargo.toml`. Tear rebuilds automatically when inputs change. |
| **Swift / iOS host** | `TearHost` package (`TearHostApp`, `TearTest`, `MainActorTearHostApp`, `connectAndServe`) | Built binary passed via `--host`, or iOS Simulator/app dialing in via `tear test --listen 127.0.0.1:<port>`. |
| **Kotlin / Android host** | `hosts/kotlin` via Gradle `includeBuild` (`tear-host`, `tear-host-android`, `ComposeClockBridge`) | JVM binary via `--host`, or Android emulator/device dialing in via `adb reverse` + `tear test --listen`. |
| **Any external process** | `tear test --host '<cmd>'` or `--listen <PATH|HOST:PORT>` | Any language speaking JSON-lines host protocol v4 (spawned or dialing in with `TEAR_SOCKET` + per-run `TEAR_SOCKET_TOKEN`). |
| **Fake external services** | `services: ["llm", "payments"]` in `test({...})` | Local HTTP/1.1 stand-in servers at the network boundary. Open requests appear in `w.calls`; test answers each by id with whole responses, streamed SSE chunks (`reply.sseJson`), errors, or cut connections. |

## 3. Installation by language

- **TypeScript / JavaScript:** `npm i -D @anomaly/tear` (or `bun add -d` / `pnpm add -D` / `yarn add -D`). Ships the native `tear` binary plus subpaths `/pbt` (`/pbt/bun`, `/pbt/vitest`, `/pbt/jest`, `/pbt/node`), `/mbt`, `/host/*` (`js`, `effect`, `db`, `record`, `schedule`, `system`), `/dst`, and `/bun`, `/vitest`, `/jest`. Add `@anomaly/tear-browser` for browser/component hosts and `@anomaly/tear-cloudflare` for Workers/DOs. Note: npm's `tear` launcher needs Node 18+ on `PATH` (on Bun-only machines use `bunx --bun tear`), and `tear test` on `*.tear.ts`/`*.system.ts`/`*.tear.tsx` requires Bun on `PATH`.
- **Rust:** CLI via `cargo install --locked --git https://github.com/anomalyco/tear tear-cli`; library crates `tear-pbt` (PBT) and `tear-host` (MBT) via git dependency `{ git = "https://github.com/anomalyco/tear" }`.
- **Swift:** SwiftPM `.package(url: "https://github.com/anomalyco/tear", from: "<latest-tag>")` with products `TearPBT` and/or `TearHost`; install `tear` CLI via npm or cargo.
- **Kotlin:** requires a local checkout of `anomalyco/tear` with Gradle `includeBuild("<tear-checkout>/hosts/kotlin")` (JDK 17+, Gradle 8.11+).

## 4. Determinism rings (Rings 0 to 3)

- **Ring 0 (OS sandbox):** Linux namespaces (`unshare` for net/mount/PID/UTS/user), ASLR off, macOS Seatbelt, Windows Job Object, `TZ=UTC`, `LC_ALL=C`, `OPENSSL_ia32cap=0:0`. In containers whose seccomp profile blocks `unshare()`, pass `--no-namespaces` or set `TEAR_NO_NAMESPACES=1` (keeps Ring 1 shim and ASLR off).
- **Ring 1 (Native preload shim):** `libtear_det` reading shared memory `TEAR_SHM` (unified virtual clock `T`, seed `S`, virtual PIDs, deterministic `stat`/`readdir`, SQLite PRNG). Control with `TEAR_DET=0` (Ring 2 only) or `TEAR_DET=1` (force Ring 1 on local/custom hosts).
- **Ring 2 (Stock engine flags):** V8 `--predictable`, Bun JSC weak random seed, `SWIFT_DETERMINISTIC_HASHING=1`, Chromium CDP VirtualTime.
- **Ring 3 (In-host control):** `--schedule` choice points (`EffectHostScheduler`, `StepScheduler`, `DbGates`, DO gates), in-band network switch, JS timer queue, turn quiescence.

## 5. CLI command index

All commands support global `--json` and `--out <FILE>`. Exit codes are uniform: `0` pass, `1` fail/counterexample, `2` bounded/inconclusive, `3` usage/infrastructure error.

| Command | Purpose and high-value flags |
| --- | --- |
| `tear test [TARGET...] [TEST...]` | Run `*.tear.ts`, `*.system.ts`, `*.tear.tsx`, Rust crates, `--host '<cmd>'`, or `--listen <ADDR>`. Key flags: `--runs N`, `--time 30s|5m|1h`, `--progress`, `--seed N`, `--seeds A..B`, `--max-steps N`, `--weight KEY=N`, `--schedule random|pct|pct:<depth>|stream=strategy`, `--concurrency [N]`, `--masks skip|stop|run`, `--keep-going`, `--quiet-runs N`, `--no-shrink`, `--max-trials N`, `--max-stalls N`, `--plant-bug`, `--bug-name NAME`, `--fixed`, `--replay TOKEN`, `--shrink TOKEN`, `--twice`, `--record DIR`, `--jobs N`, `--host-stderr`, `--no-namespaces`, `--no-build`, `--conditions C`. |
| `tear pin` | Save `tpbt1_` tokens into `tear.pins.json` (`tear pin <FILE> <TOKEN>`, `tear pin --from <RECORD_DIR>`, `list`, `remove <ID>`). |
| `tear export` | Compile a `tpbt1_` token, recording (`--from-record`), or `--pins` into standalone Vitest, Jest, or Bun DST regression tests (`--runner vitest|jest|bun`, `--out`, `--out-dir`, `--check`, `--prune`). |
| `tear view` | Inspect a `--record <DIR>` trial: interactive player (`tear view <DIR>`), machine-readable summary (`--info --json`), H.264 video export (`--video out.mp4`, needs `ffmpeg`), or live state-tree explorer (`tear view --explore <FILE> --depth N --branches B`). |
| `tear det` | Inspect (`tear det env --engine <bun|node|native|rust|swift> --json`) or launch a process inside Rings 0 to 2 (`tear det exec -- <cmd>`). |
| `tear doctor` | Probe OS, arch, and toolchains (`cargo`, `rustc`, `bun`, `node`, `swift`, `java`, `adb`, `simctl`, `ffmpeg`) and report ready layers. |
| `tear pbt verify` | Run cross-language PBT conformance suite (mostly for tear contributors). |
| `tear init` | Scaffold standalone demo projects (`--kind test|pbt|host --lang typescript|rust|swift|kotlin`). Avoid running inside an existing app repo. |
| `tear skill` | Print the exact upstream `skills/tear/SKILL.md` bundled in the installed CLI binary. |

## 6. Key environment variables

- **MBT / runner:** `TEAR_CALL_TIMEOUT_MS` (default `10000`), `TEAR_OPEN_TIMEOUT_MS` (default `120000`), `TEAR_DET` (`0` or `1`), `TEAR_NO_NAMESPACES=1`, `TEAR_PASSTHROUGH_ENV`, `TEAR_NO_BUILD_CACHE=1`, `TEAR_MYSQLD` / `TEAR_MYSQL_URL`.
- **PBT (all languages: TS, Rust, Swift):** `PBT_PROFILE` (`pr`, `nightly`, `replay`, or custom), `PBT_SEED`, `PBT_REPLAY=tpbt2_...`, `PBT_MAX_RUNS`, `PBT_FAILURE_DIR` (path or `none` for hermetic/mutation runs), `PBT_STATS=1`, `PBT_MAX_VALUE_CHARS`.

## 7. Upstream book pointers (when a specialized host is chosen)

Fetch the matching page under `https://raw.githubusercontent.com/anomalyco/tear/dev/web/book/src/content/docs/` before writing an uncommon adapter from scratch:

- `start/choosing-a-layer.mdx`, `start/installation.mdx`
- `mbt/writing-tests.mdx`, `mbt/hosts.mdx`, `mbt/systems.mdx`, `mbt/concurrency.mdx`, `mbt/external-services.mdx`
- `mbt/browser.mdx`, `mbt/components.mdx`, `mbt/cloudflare.mdx`, `mbt/databases.mdx`, `mbt/mobile.mdx`, `mbt/dst-runners.mdx`
- `mbt/failures.mdx`, `mbt/guided-runs.mdx`, `mbt/visualizer.mdx`
- `pbt/typescript.mdx`, `pbt/rust.mdx`, `pbt/swift.mdx`, `pbt/data-generation.mdx`, `pbt/shrinking-and-replay.mdx`
- `reference/cli.mdx`, `reference/host-protocol.mdx`, `reference/rust-api.mdx`
