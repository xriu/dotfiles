# Setup

Use this guide when the user asks to set up micr-research, accepts the setup notice, or accepts an offer to install one missing tool. You do the work. The user should only have to say yes once, sign in where an account is needed, and paste a key when a tool asks for one.

## 1. Read the report

From the skill directory:

```sh
python3 scripts/configure.py
```

It prints JSON and changes nothing. `areas` lists what research can do, each with:

- `status`: `ready`, `verify` (installed, but sign-in unknown) or `missing`
- `skipped`: the user declined this area in an earlier setup
- `without`: what research loses while the area is missing
- `tools`: alternatives for the area. Any one usable tool makes the area ready, except `transcription`, which needs all three parts.

Each tool lists `installed`, `signed_in` (`true`, or `null` when unknown), `install` (for this platform), `account` (null when none is needed), `env`, `verify` and `signup`. `prerequisites` lists npm, uv and go, which several installs need.

`providers` shows saved limits on ranked lookups. A tool can be ready and still be excluded. If the user asked about one area, work on that area only. For a provider preference alone, use [saved choices](rankings.md#save-provider-choices) without installing anything or marking setup complete.

## 2. Make one plan and ask once

Offer to keep existing tools, fill specific gaps or set up all requested areas. Also ask whether to always use, or never use, particular providers, and save the answer as [provider choices](rankings.md#save-provider-choices). Leave disabled categories off unless the user asks to change them.

- **Hugging Face.** The `huggingface` area checks for the [`hf` CLI](https://huggingface.co/docs/huggingface_hub/v2.8.0/guides/cli). A connected Hugging Face MCP or the public Hub API can already cover public searches. Skip installation when those suffice.
- **Other search CLIs.** The report omits Perplexity (`pplx`), Jina (`jina`), TinyFish (`tinyfish`), OpenAI (`openai`) and Anthropic (`ant`). If the user asks for one, follow the official page linked from [search CLI coverage](rankings.md#official-search-cli-coverage).
- **X.** Public reads through [x.md](https://mdfromx.com) need no installation. For [x-cli](x.md#x-cli), check for an existing `x` command before installing [tamnd/x-cli](https://github.com/tamnd/x-cli/releases/tag/v0.5.0). Keep any unrelated executable intact. After setup approval, use `go install github.com/tamnd/x-cli/cmd/x@v0.5.0` if Go is present. Otherwise download the archive for this platform and `checksums.txt` from that release, check the archive with `sha256sum -c --ignore-missing checksums.txt` (`shasum -a 256` on macOS), and put `x` in `~/.local/bin`. Public reads need no account. Verify the offline example in the guide. Offer [official xurl](x.md#official-x-cli) only on request and check API costs before use.
- **Research depth.** [Deep research](deep-research.md#starting-deep-research) can start when a question warrants it. Request [Ultra research](ultra-research.md) explicitly for independent parallel investigations, clean-reset refinement waves and a separate evaluator. For example, “Ultra research whether the migration still pays off if usage doubles. Use only the supplied invoices and pricing tables.” Both workflows can use direct evidence alone. Neither authorizes extra spending.

For optional hosted jobs, check storage, account access and spending limits before submitting anything. [Gemini Deep Research](deep-research.md#gemini-deep-research) requires server storage. Preview its command without starting a job using `python3 scripts/rankings.py deep-research --only deep-research=gemini --offline`.

Build the install plan only for the remaining gaps:

1. **Installs.** For each requested area, consider only tools the user's provider choices allow. Prefer a tool whose `account` is null. Include any prerequisites. Keenable, Webxtract and Scrapling can cover web search and page reading without accounts.
2. **Sign-ins.** Areas that need an account to work at all (GitHub, visual video), plus optional accounts that add coverage, such as a second search provider. List optional accounts as optional.
3. **Downloads.** For local transcription, run `python3 scripts/rankings.py transcribe` and name the top model that fits, with its size.

Show the plan in one short message: what you'll install, what needs the user to sign in, and the download size. Ask one question: go ahead with all of it, part of it, or skip setup. If your host has a multiple-choice question tool, use it so the user can pick areas. Don't re-ask for each step once they agree.

Don't skip areas or accounts on the user's behalf because they cost money. Name the tool and let the user decide.

## 3. Install

Run the approved install commands yourself, in parallel when they don't share a package manager. Install prerequisites first. When an `install` value starts with `see`, open that page, find the official command for this platform and run it.

`scrapling install` needs root on Linux to add browser libraries. Without it, download only the browsers with `~/.local/share/uv/tools/scrapling/bin/python -m patchright install chromium` and the same command with `playwright`, then test one page with `scrapling extract fetch`.

Webxtract is a library that the skill downloads and runs itself, so there is no `webxtract` command on PATH. Its install command also updates it, and each use checks npm for a newer version at most once an hour.

Some installers put tools in `~/.local/bin` or `~/.cargo/bin` and add those folders to PATH only for new shells. Prefix later commands in this session with `export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH";` so the checks below can find them.

When a command needs `sudo` and `sudo -n true` fails, ask the user for their password through your host's secret prompt if it has one. Otherwise give them the one command to run, and continue with the rest.

For transcription, run the `runtime:` line and the chosen model's `install:` line, then save the model:

```sh
python3 scripts/rankings.py transcribe --default MODEL
```

## 4. Sign in

Run each approved `account` command yourself:

- **Browser sign-in** (`firecrawl login`, `tvly login`, `octen login`, `parallel-cli login`, `gh auth login`, `keenable login`): start it, give the user the URL or device code it prints, and wait for it to finish. Prefer the browser flow when the tool offers one.
- **API key**: open the `signup` page for the user, then ask them to paste the key. Use your host's secret prompt when it has one, so the key stays out of the chat. Pass it to the tool's own command (for example `bx config set-key`, or `firecrawl login --api-key`) without echoing it.
- **Key in an environment variable only** (`env` set and no command that stores it): ask where the user keeps secrets. With their consent, add `export NAME=...` to their shell profile, or use their secret manager.

Never write a key to `~/.config/micr-research/config.json`, a log or the reply. If a sign-in fails, report the tool's error and move on to the next one.

## 5. Check and save

1. Run the `verify` command of every tool you installed or signed in to, and read the result. A tool that is installed but fails to run is not ready.
2. Run `python3 scripts/configure.py` again, with the PATH prefix above, and take the final status of each area from this run and step 1, not from memory.
3. Record the outcome so the setup notice stops. For example, if the user declined only hosted research jobs and the Hub CLI, run the following command.

```sh
python3 scripts/configure.py save --skip deep-research,huggingface
```

Use area IDs from the report. Each save replaces the skip list, so include earlier declines that still apply. Omit `--skip` to clear the list. Skipping an area suppresses setup offers. To prevent new hosted research jobs, save `deep-research=none` through [provider choices](rankings.md#save-provider-choices).

4. Reply with a table of areas and their final status, then the three depths from the [user guide](../README.md#choosing-a-depth) with one example request each, and any provider choices you saved. Name anything that failed and the one command or step that would fix it. If PATH changed, tell the user to start a new agent session so research can find the new tools.

## Missing tool during a task

When a task needed a tool from a `missing` area, finish the task with what you have. Then offer once, in one sentence, to set up that area, and follow this guide for that area only if the user agrees. Don't offer again for an area the user skipped.
