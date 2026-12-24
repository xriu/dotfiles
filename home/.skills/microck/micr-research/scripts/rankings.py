#!/usr/bin/env python3
"""Print native CLI routes; run providers only for an explicit benchmark."""
import argparse
import hashlib
import math
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shlex
import shutil
import sys
import subprocess
from urllib.parse import urlsplit
from http.client import HTTPException
import urllib.request

from search_api import MODES as API_MODES, credential_for
from aa_rankings import fetch_rankings
from provider_benchmarks import benchmark
import configure
import credits
from state import CACHE, CONFIG_PATH, load_config, permit_refresh, read_json, recently_written, store, update_config
import transcription
import webxtract

# Free extractors that run on this machine, best first. They follow the hosted
# ones, which can also read pages that need a browser or refuse simple requests.
LOCAL_EXTRACTORS = ("webxtract", "scrapling")
REFERENCES = Path(__file__).resolve().parents[1] / "references"
DAY = timedelta(days=1)
WEEK = timedelta(days=7)
# Templates are local code. Rankings downloads contain measurements only.
AA_SEARCH = [
    ("parallel-cli", 'search --mode advanced --max-results 10 --query "QUERY" "OBJECTIVE"', "Parallel Search (advanced, objective)"),
    ("parallel-cli", 'search --mode fast --max-results 10 --query "QUERY" "OBJECTIVE"', "Parallel Search (fast, objective)"),
    ("keenable", 'search --mode pro --max-results 10 "QUERY"', "Keenable Search (pro)"),
    ("keenable", 'search --mode realtime --max-results 10 "QUERY"', "Keenable Search (realtime)"),
    ("firecrawl", 'search "QUERY" --sources web --no-domain-tools --limit 10 --json', "Firecrawl Search"),
    ("tvly", 'search "QUERY" --depth basic --max-results 10 --json', "Tavily Search (basic)"),
    ("linkup", '--json search "QUERY" --depth fast --output search-results --max-results 10', "Linkup Search (fast)"),
    ("linkup", '--json search "QUERY" --depth standard --output search-results --max-results 10', "Linkup Search (standard)"),
    ("bx", 'context "QUERY" --count 10', "Brave Search (LLM context)"),
    ("bx", 'web "QUERY" --result-filter web --count 10', "Brave Search (web)"),
    ("linkup", '--json search "QUERY" --depth flash --output search-results --max-results 10', "Linkup Search (flash, alpha)"),
    ("parallel-cli", 'search --mode basic --max-results 10 --query "QUERY"', "Parallel Search (basic)"),
    ("parallel-cli", 'search --mode turbo --max-results 10 --query "QUERY"', "Parallel Search (turbo)"),
    ("context-dev", 'web search --query "QUERY"', None),
]
NEEDLE_URL = "https://keenableai.github.io/needle/results.json"
NEEDLE_METRICS = {"search": "overall", "news": "news", "papers": "scholar"}
# Engine IDs refer to NEEDLE's public search adapters. Parallel uses a query
# alone in this benchmark; AA also evaluates modes that take an objective.
# Retrieval instructions and tool budgets from NEEDLE's llmsearch adapters.
SEARCH_PROMPT = (
    "Call the web search tool exactly once, passing the user's message verbatim as the "
    "query: do not rewrite, shorten, or drop any part of it, including operators such as "
    "site: or after:. Then reply with only a JSON array, no prose and no code fence: one "
    "object per search result you received, in the order received, with keys url, title, "
    "snippet. Copy the snippet text verbatim from the search result; do not paraphrase or "
    "summarize."
)

NEEDLE_SEARCH = [
    *((mode, f'scripts/search_api.py {mode} -- "QUERY"', mode) for mode in API_MODES),
    ("pplx", 'search web "QUERY" -n 10 --search-context-size low', "perplexity"),
    ("jina", 'search "QUERY" -n 10 --json', "jina"),
    ("octen", 'search "QUERY" -n 10 --highlight --highlight-max-tokens 512 --language en --safesearch off --json', "octen"),
    ("tinyfish", 'search query "QUERY"', "tinyfish"),
    ("openai", 'responses create --model gpt-5.5 --reasoning.effort low --max-output-tokens 32000 '
     """--tool '{"type":"web_search","search_context_size":"low"}' --tool-choice '{"type":"web_search"}' """
     """--include '["web_search_call.action.sources"]' """
     f'--instructions "{SEARCH_PROMPT}" --input "QUERY"', "chatgpt-search"),
    ("ant", 'messages create --model claude-sonnet-5 --max-tokens 32000 '
     """--tool '{"type":"web_search_20250305","name":"web_search","max_uses":1}' """
     f'--system {shlex.quote(json.dumps(SEARCH_PROMPT))} '
     """--message '{"role":"user","content":"QUERY"}'""", "claude-search"),
    ("keenable", 'search --mode realtime --max-results 10 "QUERY"', "keenable-realtime"),
    ("keenable", 'search --mode pro --max-results 10 "QUERY"', "keenable"),
    ("context-dev", 'web search --query "QUERY" --country us --num-results 10', "context"),
    ("parallel-cli", 'search --mode advanced --max-results 10 --query "QUERY"', "parallel"),
    ("parallel-cli", 'search --mode fast --max-results 10 --query "QUERY"', "parallel-fast"),
    ("parallel-cli", 'search --mode turbo --max-results 10 --query "QUERY"', "parallel-turbo"),
    ("firecrawl", 'search "QUERY" --sources web --no-domain-tools --limit 10 --json', "firecrawl"),
    ("tvly", 'search "QUERY" --depth basic --max-results 10 --json', "tavily"),
    ("bx", 'context "QUERY" --count 10', "brave-llmcontext"),
    ("bx", 'web "QUERY" --result-filter web --count 10', "brave"),
    ("linkup", '--json search "QUERY" --depth standard --output search-results --max-results 10', "linkup"),
]
ROUTES = {
    "search": NEEDLE_SEARCH,
    "deep-search": AA_SEARCH,
    "extract": [
        ("keenable", 'fetch "URL" --live'), ("context-dev", 'web web-crawl-md --url "URL" --max-depth 0 --max-pages 1 --use-main-content-only --wait-for-ms 0'),
        ("firecrawl", 'scrape "URL" --only-main-content'), ("parallel-cli", 'extract "URL" --full-content'),
        ("tvly", 'extract "URL" --format markdown --json'),
        ("webxtract", 'scripts/webxtract.py "URL"'),
        ("scrapling", 'extract get "URL" page.txt --no-stealthy-headers'),
    ],
    "news": [("firecrawl", 'search "QUERY" --sources news', None), ("tvly", 'search "QUERY" --topic news --json', None), *NEEDLE_SEARCH],
    "images": [("firecrawl", 'search "QUERY" --sources images --limit 5 --json'),
               ("tvly", 'search "QUERY" --depth basic --max-results 5 --include-images --include-image-descriptions --json'),
               ("linkup", '--json search "QUERY" --depth fast --output search-results --include-images --max-results 5'),
               ("bx", 'images "QUERY" --count 5')],
    "papers": [("firecrawl", 'research search-papers "QUERY" --limit 5 --json', None), *NEEDLE_SEARCH],
    "deep-research": [
        ("parallel-cli", 'research run "QUESTION" --processor lite-fast --text --no-wait --json'),
        ("context-dev", 'answer "QUESTION" --mode ultra --json'),
        ("gemini-api", 'agent run "QUESTION" --agent deep-research-preview-04-2026 --background --stream=false -o json'),
    ],
}


def observation_date(record):
    return date.fromisoformat(record["as_of"])


def valid_aa(data):
    try:
        observation_date(data)
        return bool(data["rows"]) and all(
            isinstance(row, dict) and all(
                type(row.get(k)) in (int, float) and math.isfinite(row[k]) and row[k] >= 0
                for k in ("quality", "deepsearchqa", "latency"))
            for row in data["rows"].values())
    except (TypeError, ValueError, KeyError, AttributeError):
        return False


def needle_table(feed):
    vertical_metrics = (NEEDLE_METRICS["news"], NEEDLE_METRICS["papers"])
    dates = {"overall": date.fromisoformat(feed["updated"][:10])}
    for vertical in feed["verticals"]:
        if vertical["id"] in vertical_metrics and vertical["runs"] > 0:
            dates[vertical["id"]] = date.fromisoformat(vertical["last_run"][:10])
    if dates.keys() != set(NEEDLE_METRICS.values()):
        raise ValueError("Missing NEEDLE run dates")
    rows = {}
    for engine in feed["engines"]:
        engine_id = engine["engine_id"]
        if not isinstance(engine_id, str) or not engine_id or engine_id in rows:
            raise ValueError("Invalid NEEDLE engine ID")
        scores = {"overall": engine["overall"]}
        for metric in vertical_metrics:
            scores[metric] = (engine["verticals"].get(metric) or {}).get("share")
        for score in scores.values():
            if score is not None and (type(score) not in (int, float) or not 0 <= score <= 1):
                raise ValueError("Invalid NEEDLE share")
        rows[engine_id] = scores
    for metric in dates:
        if not any(rows.get(engine_id, {}).get(metric) is not None for _, _, engine_id in NEEDLE_SEARCH):
            raise ValueError(f"Missing supported NEEDLE scores for {metric}")
    return {"as_of": dates["overall"].isoformat(), "dates": dates, "rows": rows}


def fetch_needle():
    with urllib.request.urlopen(NEEDLE_URL, timeout=8) as response:
        raw = response.read(512001)
    if len(raw) > 512000:
        raise ValueError("Oversized NEEDLE feed")
    return json.loads(raw)


def aa_table(raw):
    if not valid_aa(raw):
        raise ValueError("Invalid AA snapshot")
    return raw


def benchmark_snapshot(offline, needle):
    if needle:
        source, filename, parse, fetch, interval = "NEEDLE", "needle-results.json", needle_table, fetch_needle, DAY
    else:
        source, filename, parse, fetch, interval = "AA", "search-rankings.json", aa_table, fetch_rankings, WEEK
    cache = CACHE / (source.lower() + ".json")

    candidates = []
    for path in (REFERENCES / filename, cache):
        try:
            table = parse(read_json(path))
        except (TypeError, ValueError, KeyError, AttributeError):
            continue
        candidates.append((observation_date(table), path == cache, table))
    if not candidates:
        raise ValueError(f"No readable {source} rankings. Reinstall the bundled snapshot.")
    as_of, cached, table = max(candidates, key=lambda item: item[:2])
    if (offline or datetime.now(timezone.utc).date() - as_of < interval
            or (cached and recently_written(cache, interval)) or not permit_refresh(cache)):
        return table
    try:
        raw = fetch()
        fresh = parse(raw) if needle else raw
        if observation_date(fresh) >= as_of:
            store(cache, raw)
            return fresh
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, HTTPException) as error:
        print(f"{source} refresh unavailable ({type(error).__name__}); using {as_of}.", file=sys.stderr)
    return table


def published_scores(offline):
    """A publisher can distribute updated measurements without shipping new code."""
    bundled = read_json(REFERENCES / "provider-scores.json") or {}
    url = os.environ.get("RESEARCH_RANKINGS_URL") or bundled.get("update_url")
    if not url:
        return bundled
    if urlsplit(url).scheme != "https":
        raise ValueError("RESEARCH_RANKINGS_URL must be an HTTPS URL.")
    cache = CACHE / ("published-" + hashlib.sha256(url.encode()).hexdigest()[:16] + ".json")
    saved = read_json(cache) or {}
    try:
        validate_scores(saved)
        if observation_date(saved) < observation_date(bundled):
            saved = {}
    except (TypeError, ValueError, KeyError):
        saved = {}
    if not offline and not (saved and recently_written(cache, WEEK)) and permit_refresh(cache):
        try:
            with urllib.request.urlopen(url, timeout=8) as response:
                if urlsplit(response.geturl()).scheme != "https":
                    raise ValueError("Expected HTTPS")
                raw = response.read(131073)
            if len(raw) > 131072:
                raise ValueError("Oversized rankings")
            fresh = json.loads(raw)
            validate_scores(fresh)
            if observation_date(fresh) >= observation_date(saved or bundled):
                store(cache, fresh)
                saved = fresh
        except (OSError, ValueError, TypeError, KeyError, HTTPException) as error:
            print(f"Published rankings unavailable ({type(error).__name__}); using saved data.", file=sys.stderr)
    return {**bundled, **saved}


def validate_extract_prices(prices):
    hosted = {provider for provider, _ in ROUTES["extract"]} - set(LOCAL_EXTRACTORS)
    if not isinstance(prices, dict) or prices.keys() - hosted:
        raise ValueError("Extraction prices must map supported hosted CLI names to USD per 1,000 requests.")
    for provider, price in prices.items():
        if type(price) not in (int, float) or not 0 <= price < math.inf:
            raise ValueError(f"Expected a finite, nonnegative extraction price for {provider}.")


def extract_prices(public):
    """Published rates, plus account-specific rates saved in the user config."""
    overrides = load_config().get("extract_usd_per_1000", {})
    validate_extract_prices(overrides)
    return public.get("extract_usd_per_1000", {}), overrides


def validate_scores(data):
    observation_date(data)
    if data["schema"] != 1 or not isinstance(data["categories"], dict):
        raise ValueError("Unknown ranking format")
    validate_extract_prices(data.get("extract_usd_per_1000", {}))
    for category, scores in data["categories"].items():
        if category not in ROUTES or not isinstance(scores, dict):
            raise ValueError("Invalid category")
        for row in scores.values():
            if not isinstance(row, dict) or any(type(row.get(k)) is not int for k in ("passed", "total")):
                raise ValueError("Invalid benchmark score")
            if not 0 <= row["passed"] <= row["total"] or not row["total"]:
                raise ValueError("Invalid benchmark counts")


def local_scores(category):
    data = read_json(CACHE / f"{category}.json")
    if not data:
        return {}
    try:
        validate_scores(data)
        scores = data["categories"][category]
        for row in scores.values():
            observation_date(row)
        return scores
    except (ValueError, TypeError, KeyError):
        return {}


def provider_names(category):
    return dict.fromkeys(row[0] for row in ROUTES[category])


SEARCH_FAMILIES = {"exa": ("exa", "exa-lite"), "perplexity": ("pplx", "perplexity-fast")}
MODE_FAMILY = {mode: modes[0] for modes in SEARCH_FAMILIES.values() for mode in modes}


def provider_selections(options, saving=False):
    aliases = {"perplexity": "pplx", "chatgpt": "openai", "anthropic": "ant", "claude": "ant",
               "brave": "bx", "tavily": "tvly", "parallel": "parallel-cli", "context.dev": "context-dev",
               "gemini": "gemini-api"}
    selections = {}
    for option in options:
        category, sep, names = option.partition("=")
        if not sep or category not in ROUTES:
            raise ValueError(f"Use --only CATEGORY=PROVIDER,... with a category from {', '.join(ROUTES)}.")
        if category in selections:
            raise ValueError(f"Give one --only list for {category}.")
        names = names.strip().lower()
        if saving and names == "default":
            selections[category] = None
            continue
        if names == "none":
            selections[category] = set()
            continue
        supported = provider_names(category)
        selected = set()
        for name in names.split(","):
            name = name.strip()
            if category in NEEDLE_METRICS and name in SEARCH_FAMILIES:
                selected.update(SEARCH_FAMILIES[name])
                continue
            name = {"exa-auto": "exa", "you.com": "you", "serper": "google", "searchapi": "bing"}.get(name, name)
            provider = aliases.get(name, name)
            if provider not in supported:
                raise ValueError(f"Unsupported {category} provider {name!r}. Choose from {', '.join(sorted(supported))}.")
            selected.add(provider)
        selections[category] = selected
    return selections


def saved_selections(config):
    # Stored IDs are exact modes. Re-parsing "exa" as a family would enable Lite
    # for a user who saved only exa-auto.
    saved = config.get("providers", {})
    if not isinstance(saved, dict):
        raise ValueError(f"Expected a providers object in {CONFIG_PATH}.")
    for category, names in saved.items():
        supported = provider_names(category) if category in ROUTES else None
        if (not supported or not isinstance(names, list)
                or any(not isinstance(name, str) or name not in supported for name in names)):
            raise ValueError(f"Invalid provider list for {category} in {CONFIG_PATH}.")
    return {category: set(names) for category, names in saved.items()}


def configure_providers(config, selections, requested):
    for category, names in requested.items():
        if names is None:
            selections.pop(category, None)
        else:
            selections[category] = names
    config["providers"] = {key: sorted(names) for key, names in selections.items()}
    if requested:
        store(CONFIG_PATH, config)
    print(json.dumps(config["providers"], indent=2))


# Apache Ant, the older Python OpenAI CLI and Jina's neural-search server
# can occupy these names. Verify the matching command before offering a route.
CLI_HELP = {
    "ant": (("messages", "create", "--help"), "--max-tokens"),
    "openai": (("responses", "create", "--help"), "--input"),
    "jina": (("search", "--help"), "--ssrn"),
}


def supports(path, args, *markers):
    try:
        help_text = subprocess.run([path, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   stdin=subprocess.DEVNULL, timeout=5, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return all(marker.encode() in help_text for marker in markers)


def installed_routes(category, selections):
    names = selections.get(category, provider_names(category))
    available = {}
    for name in names:
        if name in API_MODES:
            if credential_for(name):
                available[name] = sys.executable
        elif name == "webxtract":
            if webxtract.installed():
                available[name] = sys.executable
        elif (path := shutil.which(name)) and (name not in CLI_HELP or supports(path, *CLI_HELP[name])):
            available[name] = os.path.abspath(path)
    return available


def compatible_routes(category, installed):
    for route in ROUTES[category]:
        name = route[0]
        if name not in installed:
            continue
        if category != "deep-research":
            yield route
            continue
        path = installed[name]
        if name == "parallel-cli" and not supports(path, ("research", "run", "--help"), "--no-wait", "--json"):
            continue
        if name == "context-dev" and not supports(path, ("answer", "--help"), "--mode"):
            if not supports(path, ("web", "answers", "--help"), "--task"):
                continue
            route = (name, 'web answers --task "QUESTION" --mode ultra --format json')
        if name == "gemini-api":
            if not supports(path, ("agent", "run", "--help"), "--agent", "--background", "--stream"):
                continue
            if not supports(path, ("agent", "status", "--help"), "--id"):
                continue
        yield route


def preferred_search_provider(selections):
    # Only consult saved rankings. Extraction can still run without search data.
    installed = installed_routes("search", selections)
    if not installed:
        return None
    try:
        first = next(ranked_routes("search", installed, True, selections), None)
    except ValueError:
        return None
    return first[1] if first and first[0][0] == 0 else None


def extract_priority(provider, row, price, price_basis, free_share=0.0):
    if provider in LOCAL_EXTRACTORS:
        return (3, LOCAL_EXTRACTORS.index(provider)), "free, runs locally"
    passed, total = (row["passed"], row["total"]) if row else (0, 0)
    rate = passed / total if total else 0
    price_note = "price unknown" if price is None else f"{price_basis} ${price:g}/1k requests"
    if total >= 3 and rate >= 0.8:
        if price is None:
            return (1, -rate), price_note
        cost = price / rate
        # Among equal costs (in practice, several accounts with expiring credits
        # at $0), the account with the largest share left goes first.
        return (0, cost, -free_share), f"{price_note}, est. ${cost:g}/1k usable pages"
    return (2, -rate), f"{price_note}, limited reliability evidence"


def ranked_routes(category, installed, offline, selections):
    routes = list(compatible_routes(category, installed))
    if not routes:
        raise ValueError(f"No installed CLI supports the selected {category} commands.")
    accounts = credits.balances({route[0]: installed[route[0]] for route in routes}, offline)
    ranked = []
    if category in NEEDLE_METRICS:
        data = benchmark_snapshot(offline, needle=True)
        metric = NEEDLE_METRICS[category]
        for provider, command, engine_id in routes:
            score = data["rows"].get(engine_id, {}).get(metric)
            if score is None:
                key, evidence = (1, 0), "unscored; default order"
            else:
                key = (0, -score)
                evidence = f"NEEDLE {metric} {score:.2%}, {data['dates'][metric]}"
            ranked.append((key, provider, command, evidence))
    elif category == "deep-search":
        data = benchmark_snapshot(offline, needle=False)
        metric = "deepsearchqa"
        for provider, command, label in routes:
            row = data["rows"].get(label, {})
            if row.get(metric) is None:
                key, evidence = (1, 0, 0), "unscored"
            else:
                key = (0, -row[metric], row["latency"])
                evidence = f"AA {metric} {row[metric]:.2f}/100, {data['as_of']}"
            ranked.append((key, provider, command, evidence))
    else:
        public = published_scores(offline)
        local = local_scores(category)
        published = public["categories"].get(category, {})
        if category == "extract":
            prices, overrides = extract_prices(public)
        for provider, command in routes:
            if provider in local:
                row = local[provider]
                origin, stamp = "local", row["as_of"]
            else:
                row = published.get(provider)
                origin, stamp = "published", public["as_of"]
            evidence = f"{origin} benchmark {row['passed']}/{row['total']}, {stamp}" if row else "unscored"
            if category == "extract":
                price = overrides.get(provider, prices.get(provider))
                basis = "account" if provider in overrides else "published"
                balance, share = accounts.get(provider), 0.0
                if balance and credits.is_free(balance):
                    # Credits that expire unused cost nothing extra to spend now.
                    price, basis, share = 0, "expiring-credit", credits.free_share(balance)
                key, note = extract_priority(provider, row, price, basis, share)
                evidence = f"{evidence}, {note}"
                if balance:
                    evidence = f"{evidence}, {credits.describe(balance)}"
            elif row:
                key = (0, -row["passed"] / row["total"])
            else:
                key, evidence = (1, 0), "unscored; default order"
            ranked.append((key, provider, command, evidence))
        if category == "extract":
            costs = [key[1:] for key, *_ in ranked if key[0] == 0]
            if len(costs) != len(set(costs)):
                reserved = preferred_search_provider(selections)
                # The stable price sort below retains this order on an exact tie.
                ranked.sort(key=lambda item: item[0][0] == 0 and item[1] == reserved)
    def exhausted(provider):
        return provider in accounts and credits.is_exhausted(accounts[provider])

    seen = set()
    # An account with nothing left to spend would fail, so it goes last in every
    # category. Quality and price order the rest unchanged.
    for key, provider, command, evidence in sorted(ranked, key=lambda item: (exhausted(item[1]), item[0])):
        family = MODE_FAMILY.get(provider, provider)
        if family not in seen:
            seen.add(family)
            if exhausted(provider) and category != "extract":
                evidence = f"{evidence}, {credits.describe(accounts[provider])}"
            yield key, provider, command, evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Use saved rankings without checking public feeds.")
    parser.add_argument("--only", metavar="CATEGORY=NAME,...", action="append", default=[],
                        help="Narrow this task to these providers or none. Repeat for other categories. "
                             "Use the providers action to save, or CATEGORY=default to reset.")
    parser.add_argument("--languages", metavar="CODES",
                        help="transcribe: comma-separated language codes such as en,es (default: saved, else locale)")
    parser.add_argument("--default", metavar="MODEL", help="transcribe: save MODEL as your default local model")
    parser.add_argument("action", choices=[*ROUTES, "providers", "transcribe", "benchmark"])
    parser.add_argument("category", nargs="?", choices=["extract", "images"])
    args = parser.parse_args()
    if (args.languages or args.default) and args.action != "transcribe":
        parser.error("--languages and --default apply to `transcribe` only.")
    config = load_config()
    if args.action == "transcribe":
        if args.category or args.only:
            parser.error("`transcribe` takes no category or --only filters.")
        return transcribe_models(args, config)
    if (args.action == "benchmark") != bool(args.category):
        parser.error("Use a category alone, or benchmark extract / benchmark images.")
    category = args.category or args.action
    selections = saved_selections(config)
    requested = provider_selections(args.only, saving=args.action == "providers")
    if args.action == "providers":
        configure_providers(config, selections, requested)
        return 0
    for key, names in requested.items():
        allowed = selections.get(key, names)
        if key == category and allowed and names and allowed.isdisjoint(names):
            raise ValueError(f"Your selection has no overlap with the saved providers for {category}.")
        selections[key] = allowed & names
    selected = selections.get(category)
    if selected == set():
        raise ValueError(f"Ranked providers are disabled for {category}.")
    installed = installed_routes(category, selections)
    if selected:
        missing = selected - installed.keys()
        if missing:
            for name in sorted(missing):
                reason = f"set {API_MODES[name][0]}" if name in API_MODES else "CLI missing or incompatible"
                print(f"{name} unavailable for {category}: {reason}.", file=sys.stderr)
    if not installed:
        qualifier = "selected" if selected else "supported"
        print(f"No {qualifier} provider available for {category}.", file=sys.stderr)
        configure.show_notices(config, args.offline)  # The users who most need setup land here.
        return 1
    if args.action == "benchmark":
        if args.offline:
            parser.error("Benchmarks need network access.")
        scores = benchmark(category, installed, selected)
        complete = {p:r for p,r in scores.items() if r.get("cases") and r["cases"] == r["total"]}
        if not complete:
            print("No complete measurement; previous rankings retained.", file=sys.stderr)
            return 1
        today = datetime.now(timezone.utc).date().isoformat()
        saved = local_scores(category)
        saved.update({name: dict(row, as_of=today) for name, row in complete.items()})
        store(CACHE / f"{category}.json", {"schema": 1, "as_of": today, "categories": {category: saved}})
    for rank, (_, provider, command, evidence) in enumerate(ranked_routes(category, installed, args.offline, selections), start=1):
        executable = shlex.quote(installed[provider]) if provider in API_MODES or provider == "webxtract" else provider
        print(f"{rank}. {executable} {command}  [{evidence}]")
    sys.stdout.flush()  # Keep the notice after the list when both streams share a terminal.
    configure.show_notices(config, args.offline)
    return 0


def transcribe_models(args, config):
    """Rank local transcription models, or save one as the default."""
    transcription.refresh(args.offline)
    settings = config.get("transcription") or {}
    if args.languages:
        languages = [code.strip().lower() for code in args.languages.split(",") if code.strip()]
    else:
        languages = settings.get("languages") or transcription.default_languages()
    if not args.default:
        transcription.print_ranking(languages, settings.get("model"))
        return 0
    chosen = next((m for m in transcription.rank(languages) if m["variant"] == args.default), None)
    if chosen is None:
        raise ValueError(f"{args.default} is not a ranked model for {', '.join(languages)} on this machine.")
    if not chosen["installed"]:
        raise ValueError(f"Install {args.default} first:\n  curl -fL --create-dirs -o {chosen['path']} {chosen['url']}")
    update_config("transcription", {"model": chosen["variant"], "quant": chosen["quant"],
                                    "path": chosen["path"], "languages": languages})
    print(f"Saved {chosen['variant']} ({chosen['quant']}) as your default transcription model.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
