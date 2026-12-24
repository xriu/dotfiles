# Deep and Ultra research

For a supplied run ID, go straight to [Existing runs](#existing-runs). For an explicit [Ultra research](ultra-research.md) request, start with that guide before gathering evidence. Otherwise follow [Deep research](#starting-deep-research) when warranted. Both workflows can use direct sources alone. A hosted report can supply leads for either one.

## Starting deep research

Use **Deep** when asked, or when interdependent questions, many primary sources or a material contradiction require sustained investigation. Briefly explain the scope and proceed within the user's limits. Keep ordinary lookup for a specific fact, a known page or a simple comparison. A bounded index query like `research search-papers`, a provider outage or the word “comprehensive” alone doesn't call for a research job.

1. **Define the finish line.** List the questions, date range, evidence needed for each and requested output. Respect instructions such as “quick answer”, “no deep research” and “these sources only”. Track time, calls, sources and spend against any limits across all workers and pending work. Reserve enough to check the answer. A maximum is a ceiling.
2. **Gather evidence.** Follow the specialist and ranked routes in [SKILL.md](../SKILL.md). For tools, real-world reliability, pricing gotchas, or fast-moving events, actively include relevant specialist routes (GitHub issues, `reddit` CLI, `x.md`/`x-cli`) alongside web search; skip social routes for pure statutory, academic, or primary-filing tasks. Use a [hosted job](#hosted-research) only if it fits. On interruption, resume from checked findings, pending IDs and remaining gaps. Keep those together in private task notes for long runs.
3. **Check each answer.** Keep the claim with its original URL, supporting or contrary passage, date or version, and whether it was reported, observed or inferred. Follow copied claims back to the same origin. Resolve material disagreements against the records. For dates missing from an extract, check the same article's original header, `<time datetime>`, `article:published_time` or `datePublished`. Exclude sidebar dates, URL guesses and modification times. If verification fails, name the gap.
4. **Review coverage.** Match every original question to a supported answer or an explicit gap. For Deep, [deliver](#deliver) when the evidence covers the questions or no permitted check can close the remaining gaps.

For either workflow, track elapsed time if the user requests a minimum duration. Pursue useful in-scope checks throughout that window. Report any shortfall if further work is impossible. Never pad with repeated calls.

### Optional multi-agent Deep research

For Deep, use one researcher when they can cover the scope. Delegate only when permitted and at least two substantial questions can be checked independently. Around a hosted job, assign only named gaps.

- Share the brief, comparison criteria, allowed sources and tools, stopping rule and each worker's share of the budget. The same provider restrictions apply to everyone.
- Before repeating an assignment, inspect one representative result and its source passages. Fix any loss of evidence or confusion between failed retrieval and a negative finding.
- Collect claim-level evidence as above, including unresolved checks. If a criterion changes, reassess all affected findings. The coordinator verifies decisive passages, reconciles conflicts and delivers one answer. Count independent origins, regardless of how many workers agree.

## Hosted research

From the skill directory, run `python3 scripts/rankings.py deep-research` with the user's selections. For a Gemini-only request use `python3 scripts/rankings.py deep-research --only deep-research=gemini-api`. This lists commands. Run only the first eligible one, preserving its options. See [rankings](rankings.md) for saved restrictions. A disabled or empty selection stops this operation. Continue with permitted direct research unless the user requires that provider.

- Before submitting, check account access, privacy, allowed sources, storage, time and available allowance. Use the least costly adequate tier. A hard spending limit requires an enforceable cap or known upper bound covering pending requests and retries. Estimates and client timeouts don't impose caps. Never buy credits, enable billing or send private material without authorization.
- “No hosted jobs” excludes synchronous research services too. “No background jobs” excludes Parallel and Gemini even when a client waits in the foreground.
- Record provider, tier, task label, submission time and pending cost in private task notes before dispatch. Save IDs immediately and update status and cost when known. A submission interrupted before receiving an ID has unknown status. [Recover before replacing](#recover-before-replacing).

### Gemini Deep Research

[Google's agent](https://aistudio.google.com/docs/deep-research.md) requires [background execution and server storage](https://aistudio.google.com/docs/background-execution.md). Google Search is on by default. Skip incompatible requests. Check [pricing](https://aistudio.google.com/docs/pricing.md) and quota before launch. The ranked command uses the standard preview agent. Ultra does not authorize upgrading to Max.

```bash
gemini-api agent run "QUESTION" --agent deep-research-preview-04-2026 --background --stream=false -o json
```

Record `.id` and follow [Existing runs](#existing-runs). Confirm the current preview ID and installed `gemini-api agent run --help` if the command is rejected.

The agent needs a key from a project with billing enabled. On a free key, submission fails with HTTP 429 and `limit: 0`. Waiting does not help, even though the CLI suggests a retry. Treat the provider as unavailable and tell the user it needs a paid key.

### Parallel

Inspect `parallel-cli research processors` and `parallel-cli research run --help`. Keep the query within 15,000 characters to avoid truncation. For example, the ranked lightweight command is:

```bash
parallel-cli research run "QUESTION" --processor lite-fast --text --no-wait --json
```

Save `run_id` and `interaction_id`. Check [processor suitability](https://docs.parallel.ai/task-api/guides/choose-a-processor.md) for current events. Non-fast tiers favor freshness. Verify source dates and use a different tier only where requested and authorized. Omitting the processor can select a more expensive default.

For an authorized follow-up on a specific gap, use an adequate light tier and the prior interaction ID, for example `parallel-cli research run "FOLLOW_UP" --processor lite-fast --text --no-wait --json --previous-interaction-id INTERACTION_ID`. Leave persistent memory settings alone.

### Context.dev

Use the single command printed for the installed CLI. `context-dev answer "QUESTION" --mode ultra --json` and `context-dev web answers --task "QUESTION" --mode ultra --format json` target the same service. Defaults and retry behavior vary by version.

The [Answers contract](https://docs.context.dev/answers/overview.md) limits the task to 2,000 characters and gives ultra up to 50 seconds. Shorten input without dropping constraints. For clients exposing `--json-format`, supply an example answer object. Check [partial results and source limits](https://docs.context.dev/answers/sources-and-deadlines.md). A source list alone doesn't identify the support for each claim.

On timeout, inspect `context-dev logs --help`. Filter by endpoint and submission time. Use `logs get ID` or `logs retrieve --request-id ID` as supported to check only the matching request, usage and any retained result. [Logs](https://docs.context.dev/optimization/usage-and-logs.md) can lag or omit bodies. A missing entry doesn't prove the request failed.

### Other installed deep-research CLIs

For a provider the user names explicitly, check restrictions, installed help and access first. Never use these to bypass an exhausted ranking or a saved restriction.

- **Kagi Assistant:** Load the `kagi-assistant` and `kagi-ai` skills for account and model selection. Verify current research assistants before use.
- **Tavily:** `tvly research` requires authentication and returns a cited report.
- **Brave:** `bx answers "QUESTION" --enable-research` performs iterative search and synthesis.

## Existing runs

Check only the supplied or saved ID. A request using `--previous-interaction-id` starts new work. Follow the host's waiting policy, without manual sleep loops. A local timeout leaves remote status unresolved.

**Gemini.** Run `gemini-api agent status INTERACTION_ID -o json`. Inspect `.status` and `.errors` even on exit zero. The [CLI can succeed on incomplete results](https://github.com/google-gemini/gemini-api-cli/blob/6f2da79f0590acb39f3414ed8502f49859d75e4a/internal/cli/agent/status.go#L51).

- For `queued` or `in_progress`, keep the same ID. For `requires_action` or `requires_continuation`, pause polling. [Continuation requires another request](https://aistudio.google.com/api-reference/interactions-api.md). Check authorization before taking that step.
- Match `.id` to the request. Accept only `completed` with a readable final report. A planning interaction can also complete with text. Check that the trailing `model_output` steps in `steps[]` answer the question. Keep the full JSON with `content[]` text and citation annotations while verifying the original sources.
- Treat `failed`, `cancelled`, `incomplete` and `budget_exceeded` as unfinished. Preserve verified partial findings. Never raise a limit automatically.

**Parallel.** Check status, then retrieve into a fresh private output path:

```bash
parallel-cli research status RUN_ID --json
parallel-cli research poll RUN_ID -o PRIVATE_BASE --timeout 540
```

Polling saves JSON and, for text output, Markdown. Avoid overwriting existing results. A [result timeout (408)](https://docs.parallel.ai/api-reference/tasks/retrieve-task-run-result.md) means the run is still active. Inspect any required action before continuing. For FindAll IDs use [Entity discovery](entities.md).

## Recover before replacing

Use this procedure for long-running or billable jobs, including FindAll and batch jobs. For simple search and extraction, follow [SKILL.md](../SKILL.md).

1. Inspect the response, request ID, elapsed time, automatic retries and matching provider logs. Distinguish invalid input, client timeout, service deadline, authentication, rate limit and quota errors.
2. Retrieve existing work first. Check current help and primary docs for a correction. Extend a local deadline only if the service can still finish. For a service deadline, narrow to the unresolved question only after checking prior status and cost.
3. Attempt a bounded recovery within the original constraints. Never repeat an unchanged failure. If previous cost or outcome is unknown, stop new billable attempts unless the user authorizes the risk of duplicate work.
4. Switch only after recovery fails or explain why it cannot proceed. Preserve the original questions, restrictions and stop rules, including CAPTCHA and YouTube limits. Report the failure, attempted correction, replacement and any remaining gap.

## Deliver

Answer in the requested format. Cite the original passages behind decisive claims, including any challenge that changed the answer. Identify unresolved contradictions, missing checks, pending jobs and limits that cut work short. For a hosted job include the result location or ID and read the report before relying on it.
