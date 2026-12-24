# Provider rankings

From the skill directory run `python3 scripts/rankings.py CATEGORY` (on Windows, `py -3 scripts/rankings.py CATEGORY`). Requires Python 3.9+ and a matching CLI on PATH or a configured API search credential. Each line names the actual executable, native arguments and the evidence behind its position. Substitute the user's input as an argument. The preflight may inspect CLI help to distinguish programs with the same executable name. It checks whether the required environment variables are set. Only the actual provider request verifies account access. Skip accounts without authorized access or budget.

- `search`, `news` and `papers` use NEEDLE's seven-day Overall, News and Scholar scores respectively. Higher share of the benchmark ceiling ranks first. Output shows the benchmark date for that metric. Only matching web search modes receive a score. When the request explicitly requires a publisher's news feed or a dedicated paper index, use the corresponding native vertical directly. [NEEDLE results](https://keenableai.github.io/needle/results/) · [Search adapters](https://github.com/keenableai/needle/tree/main/src/needle/shared/search)
- `deep-search` uses [Artificial Analysis DeepSearchQA](https://artificialanalysis.ai/agents/search-api) to rank multi-step searches. `deep-research` covers finished research jobs. Images, extraction and finished jobs use their own measurements and defaults.
- The first relevant lookup checks NEEDLE daily (after 24 hours) and Artificial Analysis weekly (after seven days). Failed refreshes retain the last usable snapshot and retry after an hour. `--offline` uses the bundled or cached data. Cache files live under `$XDG_CACHE_HOME/research-skill` or `~/.cache/research-skill`.
- Bundled NEEDLE scores come from the [results feed](https://keenableai.github.io/needle/results.json) by Styskin, Petri and Gusev, distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The command selects the matching metric and displays its share as a percentage.

## Codex sessions using ranked web providers

For a session where web lookups must go through the skill’s providers, start Codex CLI with its built-in web search disabled:

```sh
codex -c 'web_search="disabled"'
```

The same override works with `codex exec`. It applies to that invocation. Provider CLIs still run in the shell when the session permits network access. MCP servers and other integrations have their own permissions. A skill can guide choices in an existing session; the runtime controls which tools the agent can call.

## Save provider choices

Use `providers` with no arguments to inspect saved limits. To change them, name only the categories the user wants to update. For example, limit web search to two providers, use local extraction and disable new hosted research jobs:

```sh
python3 scripts/rankings.py providers
python3 scripts/rankings.py providers --only search=brave,tavily --only extract=scrapling --only deep-research=none
```

Each list replaces that category’s previous selection. Ranking decides the order. The report shows exact mode IDs such as `bx` and `tvly`. An empty list means disabled. An absent category uses defaults. To restore defaults for hosted jobs alone, run `python3 scripts/rankings.py providers --only deep-research=default`.

The categories are `search`, `news`, `papers`, `images`, `extract`, `deep-search` and `deep-research`. Disabling hosted jobs leaves multi-step searches and [direct research](deep-research.md#starting-deep-research) available. A broader request such as “no outside services” also applies to direct reads, specialist tools and delegated work. Provider settings alone cannot enforce that limit.

Preferences live in `$XDG_CONFIG_HOME/micr-research/config.json` or `~/.config/micr-research/config.json`. If a ranking reports a damaged file or invalid selection, correct the reported entry before retrying. Deleting the file would remove every saved restriction.

## Choose providers for a task

For “use only Brave for search and Scrapling for extraction,” run both lookups from the skill directory.

```sh
python3 scripts/rankings.py search --only search=brave --only extract=scrapling
python3 scripts/rankings.py extract --only search=brave --only extract=scrapling
```

On a lookup or benchmark, `--only` narrows saved choices for that invocation. Repeat the same flags on each lookup. With the saved example above, asking for `--only extract=firecrawl` would fail because only Scrapling is allowed. Use `--only deep-research=none` to rule out new hosted jobs for one task. Reserve `=default` for the `providers` command.

Use a supported executable name or an alias such as Brave (`bx`), Tavily (`tvly`), Parallel (`parallel-cli`), Context.dev (`context-dev`) or Gemini (`gemini-api`). Provider names are case-insensitive. An unsupported choice reports the supported names for that category.

### When a provider fails

For ordinary lookups, try the next eligible row and exclude the failed provider’s aliases for the task. If none remain, stop that operation. A known publisher URL can still go through an allowed extractor. Report gaps before asking to widen a selection. For a submitted job, [check its status and cost](deep-research.md#recover-before-replacing) before considering a replacement. A timeout can leave the original job running.

### Official search CLI coverage

Search, news and paper discovery accept the verified search commands below in addition to Brave, Tavily, Linkup, Keenable, Parallel, Context.dev and Firecrawl. Users install and authenticate each provider's own CLI. NEEDLE's seven-day feed supplies scores for the matching modes.

| Provider | Executable and search operation |
| --- | --- |
| Perplexity | [pplx search web](https://github.com/perplexityai/perplexity-cli), standard search with low context |
| Octen | [octen search](https://github.com/Octen-Team/octen-cli), standard English results with highlights |
| Jina | [jina search](https://github.com/jina-ai/cli), from the jina-cli package |
| TinyFish | [tinyfish search query](https://docs.tinyfish.ai/cli/commands), its web search operation |
| OpenAI | [openai responses create](https://github.com/openai/openai-cli), GPT-5.5 with web search |
| Anthropic | [ant messages create](https://github.com/anthropics/anthropic-cli), Claude Sonnet 5 with one web search |

For model-backed searches, confirm the user's budget covers model tokens and web search. Preserve each query as one argument and JSON-encode it when inserting it into a structured argument. If an older or unrelated program shares the executable name, check its subcommand help and skip it if the required operation is missing.

API modes in the November 23 snapshot include Exa (Auto and Lite), Perplexity Fast, WebIQ, You.com, DeepSeek, Seltz, Kagi, Google via Serper and Bing via SearchAPI. They use the bundled Python search command. Only configured modes enter the rankings. A key enables a route locally; account entitlements and quotas determine whether a live request succeeds. [NEEDLE adapters](https://github.com/keenableai/needle/tree/main/src/needle/shared/search)

| Selection | Credential environment variable |
| --- | --- |
| `exa` (highest ranked of Auto and Lite), `exa-auto`, `exa-lite` | `EXA_API_KEY` |
| `perplexity-fast` | `PERPLEXITY_API_KEY` |
| `webiq` | `WEBIQ_API_TOKEN` |
| `you` | `YOU_API_KEY` |
| `deepseek` | `DEEPSEEK_API_KEY` |
| `seltz` | `SELTZ_API_KEY` |
| `kagi` | `KAGI_API_KEY` |
| `google` (Serper) | `SERPER_API_KEY` |
| `bing` (SearchAPI) | `SEARCHAPI_API_KEY` |

Use `--only search=perplexity` to rank both the native standard mode and the keyed Fast mode. Use `pplx` to select only the CLI. A provider appears once at its highest eligible score. The same selection rules apply to news and papers. Enter credentials through your shell or secret manager. The helper sends one request to the selected service and prints its JSON response for source inspection (up to 8 MiB).

## Extraction costs

`extract` lists installed hosted CLIs first. A hosted provider qualifies for price-first ranking after at least three completed benchmark cases and an 80% passage-retrieval rate. Among qualifying providers, the lowest estimated USD per 1,000 usable pages wins. Divide the rate per 1,000 one-page requests by the observed pass rate. This estimate assumes the listed rate for each attempt. Equal estimates favor preserving the highest-ranked installed search provider for search. Reliable hosts with unknown prices come next, followed by other hosted options. Webxtract and then Scrapling come last. Both are free and run on this machine, but they fetch pages from your own connection without a browser, so some sites refuse them. To use a free one first, limit extraction to it, for example `--only extract=webxtract`.

The bundled rates use ordinary single-page Markdown extraction, checked November 23, 2026. Monthly plan estimates assume full use of the included credits. Unused free allowances, overages and negotiated rates can change the order.

| Official CLI | USD / 1,000 requests | Price basis |
| --- | ---: | --- |
| firecrawl | 3.80 | Hobby monthly, $19 for 5,000 standard pages. [Pricing](https://www.firecrawl.dev/pricing) |
| keenable | 4.00 | Standard rate after the free shared allowance. [Billing](https://docs.keenable.ai/credits.md) |
| context-dev | 2.00 | Developer monthly, $20 for 10,000 one-page crawls. [Pricing](https://context.dev/pricing) |
| parallel-cli | 1.00 | Extract per 1,000 URLs. [Pricing](https://docs.parallel.ai/resources/pricing.md) |
| tvly | Unknown | Basic extraction is quoted per five successful URLs. Set the effective rate for your single-URL requests. [Billing](https://docs.tavily.com/documentation/api-credits.md) |

For account-specific rates, add an `extract_usd_per_1000` map to `~/.config/micr-research/config.json` (or `$XDG_CONFIG_HOME/micr-research/config.json`), for example `{"extract_usd_per_1000": {"firecrawl": 0.99}}`. Keys are hosted CLI names. Omitted keys keep published rates. The config holds no credentials. A publisher can update the public estimates with the optional `extract_usd_per_1000` map in its rankings feed.

## Credit-aware ranking

Before ranking, the preflight reads the account balance of each installed provider that offers a free, read-only balance check. Results are cached for an hour in `credits.json`, so only the first lookup of the hour waits for them. The check uses the provider's own CLI login or the same API key as its search route.

- **Expiring credits cost nothing extra.** When a provider reports credits that expire at the end of a billing period, extraction prices it at $0 while more than 5% of the allowance remains and the reset date has not passed. Among several accounts at $0, the one with the largest share left goes first, which spreads parallel work across them. The benchmark rule still applies: an unbenchmarked provider with free credits stays below reliable ones.
- **Empty accounts go last** in every category, because their requests would fail. Search, news and papers otherwise keep their quality order.
- **Unknown is never free or empty.** A failed or missing balance check leaves the published price and position unchanged, and a failure is retried after an hour.

| Provider | Balance source | Expiring part reported |
| --- | --- | --- |
| firecrawl | `firecrawl credit-usage --json` | Yes: `planCredits` until `billingPeriodEnd` |
| tvly | `GET https://api.tavily.com/usage` (`TAVILY_API_KEY`) | Yes: `plan_limit - plan_usage` |
| context-dev | `GET https://api.context.dev/v1/org/usage` (`CONTEXT_DEV_API_KEY`) | Yes: credits until `next_refill` |
| bing (SearchAPI) | `GET https://www.searchapi.io/api/v1/me` (`SEARCHAPI_API_KEY`) | Yes: `monthly_allowance - current_month_usage` |
| exa | `GET https://admin-api.exa.ai/team-management/credits` (`EXA_SERVICE_KEY`, a service key Exa enables on request) | Yes: `expiring_credits` |
| keenable | `keenable status --json` | No, one USD balance |
| parallel-cli | `parallel-cli balance --json get` (needs `parallel-cli login`) | No, one USD balance |
| linkup | `GET https://api.linkup.so/v1/credits/balance` (`LINKUP_API_KEY`) | No, one USD balance |
| you | `GET https://api.you.com/v1/billing/account_balance` (`YOU_API_KEY`) | No, one USD balance |
| google (Serper) | `GET https://google.serper.dev/account` (`SERPER_API_KEY`, undocumented) | No, one credit balance |
| kagi | `meta.api_balance` saved from each search the bundled helper runs | No, one USD balance |

Brave reports usage only with a separate admin key, and TinyFish's wallet rates price Hobby searches at $0 whatever the balance, so neither is checked. Perplexity, Octen, Seltz and Jina publish no balance endpoint.

## Local transcription models

`python3 scripts/rankings.py transcribe [--languages en,es]` ranks local speech-to-text models from [transcribe.cpp's release catalog](https://github.com/handy-computer/transcribe.cpp/releases/latest/download/catalog.db) by FLEURS word error rate in the requested languages, and shows independent [Open ASR Leaderboard](https://huggingface.co/spaces/hf-audio/open_asr_leaderboard) results beside it. Languages default to the saved ones, then the system locale plus English. `--default MODEL` saves an installed model as the user's default. Both sources refresh weekly; [Media](media.md#local-transcription-preferred) explains how to use the output.

## Notices

`python3 scripts/configure.py notice` and every ranking command print at most one pending notice to stderr, as Markdown between two marker lines. SKILL.md has agents run `configure.py notice` when the skill loads:

```text
NOTICE [id]
**micr-research:** <message for the user>
END NOTICE
PAGE <file> (height <pixels>)
```

Only the `setup` notice prints `PAGE`. The file is the same introduction as one HTML page, filled from [the template](../assets/introduction.html) with this machine's tools, for hosts that can show HTML in the chat.

- `setup`: the introduction, shown until the user has run or declined setup. It lists every tool by purpose with the ones already installed, explains quick, Deep and Ultra requests, and offers setup.
- `stt:MODEL`: the user has saved a default transcription model, a ranked model makes at least 5% fewer errors in their languages, and no Open ASR Leaderboard number shared by both models says otherwise. Set `"check_updates": false` in the config's `transcription` section to stop this check.

Each notice ID appears once, and no notice follows another within 24 hours. The ledger is `notices.json` in the cache directory.

## Check installed tools

`python3 scripts/configure.py` reports installed tools, setup options and saved provider choices as JSON. It checks for configured keys without printing them or making network requests. [Setup](setup.md) explains how to act on it.

## Reproduce a comparison

```sh
python3 scripts/rankings.py benchmark extract
python3 scripts/rankings.py benchmark images
```

These optional commands make live requests using the installed official CLIs and their normal account configuration. Each eligible tool receives the same public cases. Extraction checks expected passages. Image search checks relevant words and image URLs in the top results, and reports source-page availability separately; it does not assess visual similarity or licensing. Only providers completing every case get a local ranking. Errors and incomplete runs are reported separately. Local results for a provider override published measurements. Run again after changing tools or accounts.

## Distribute updated measurements

A publisher can host [provider-scores.json](provider-scores.json) over HTTPS and set its public URL in the bundled file's optional `update_url` field, or users can set `RESEARCH_RANKINGS_URL`. The preflight checks that feed at most weekly after a successful refresh. Publish a dated, complete snapshot with numeric scores for the same tasks across providers. For example, an extraction score goes under `categories.extract`, keyed by executable name, with integer `passed` and `total` fields. Downloads supply data only. Commands stay in the installed script. NEEDLE and AA refresh independently of this optional feed.

The initial November 23 extraction snapshot scored Keenable, Firecrawl and Scrapling on three public pages. The image snapshot scored Firecrawl on two searches. The fresh test machine had no Tavily credentials and received no scorable Tavily responses. A small perfect score on these cases establishes coverage of these examples only.
