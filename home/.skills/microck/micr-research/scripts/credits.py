"""Read provider account balances so rankings can spend expiring credits first.

The rules live here and in references/rankings.md#credit-aware-ranking:
- Credits that expire at the end of a billing period cost nothing extra until
  they run out, so extraction prices them at $0 while more than 5% remains.
- A provider that reports nothing left to spend moves to the end of a list.
- An unknown or failed balance never counts as free or empty. The provider
  keeps its published price and position.

Each provider has exactly one balance source: its own CLI when the CLI has a
balance command (the CLI already holds the auth), otherwise its HTTP endpoint
with the same API key the search route uses. Every call here is read-only and
free. Results are cached for an hour so a busy task checks each account once.
"""
import concurrent.futures
from datetime import timedelta
from http.client import HTTPException
import json
import os
import subprocess
import urllib.request

from state import CACHE, now, parse_time, read_json, store

BALANCES = CACHE / "credits.json"
TTL = timedelta(hours=1)
# Kagi has no balance endpoint. search_api.py records the balance that every
# Kagi search response carries, so that value is as fresh as the last search.
PASSIVE_TTL = timedelta(days=1)
FREE_BUFFER = 0.05
FETCH_ERRORS = (OSError, ValueError, KeyError, TypeError, IndexError, HTTPException, subprocess.SubprocessError)


def _cli(path, *args):
    output = subprocess.run([path, *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            stdin=subprocess.DEVNULL, timeout=30, check=True).stdout
    return json.loads(output)


def _http(url, env, header, prefix=""):
    request = urllib.request.Request(url, headers={header: prefix + os.environ[env].strip(), "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=10) as response:
        raw = response.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError("Oversized balance response")
    return json.loads(raw)


def _record(spendable, unit, free=None, allowance=None, resets_at=None):
    return {"spendable": spendable, "unit": unit, "free": free, "allowance": allowance, "resets_at": resets_at}


def _firecrawl(path):
    # remainingCredits includes coupon and pay-as-you-go credits; planCredits is
    # the monthly allowance that expires at billingPeriodEnd.
    data = _cli(path, "credit-usage", "--json")["data"]
    remaining, plan = data["remainingCredits"], data["planCredits"]
    return _record(remaining, "credits", min(remaining, plan), plan, data.get("billingPeriodEnd"))


def _tavily(_):
    account = _http("https://api.tavily.com/usage", "TAVILY_API_KEY", "Authorization", "Bearer ")["account"]
    limit = account.get("plan_limit") or 0
    free = max(limit - account.get("plan_usage", 0), 0)
    paygo_limit = account.get("paygo_limit")
    if paygo_limit is not None:
        spendable = free + max(paygo_limit - account.get("paygo_usage", 0), 0)
    else:
        # A null paygo_limit can mean "no pay-as-you-go" or "no cap", so an
        # empty plan alone does not prove the account is out of credits.
        spendable = free or None
    return _record(spendable, "credits", free, limit or None)


def _keenable(path):
    # One USD balance that mixes the monthly allowance with prepaid money, so
    # the free part is unknown.
    return _record(float(_cli(path, "status", "--json")["balance"]["available"]), "usd")


def _context_dev(_):
    data = _http("https://api.context.dev/v1/org/usage", "CONTEXT_DEV_API_KEY", "Authorization", "Bearer ")
    remaining = data["credits_remaining"]
    refill = data.get("next_refill") or {}
    plan = refill.get("credits")
    # Unused credits reset to the plan amount at the refill, so everything up
    # to that amount expires then.
    return _record(remaining, "credits", min(remaining, plan) if plan else None, plan, refill.get("at"))


def _parallel(path):
    data = _cli(path, "balance", "--json", "get")
    if data.get("will_invoice"):
        return _record(None, "usd")  # Invoiced accounts keep working at zero balance.
    return _record((data["credit_balance_cents"] - data.get("pending_debit_balance_cents", 0)) / 100, "usd")


def _linkup(_):
    return _record(float(_http("https://api.linkup.so/v1/credits/balance", "LINKUP_API_KEY",
                               "Authorization", "Bearer ")["balance"]), "usd")


def _you(_):
    data = _http("https://api.you.com/v1/billing/account_balance", "YOU_API_KEY", "X-API-Key")
    return _record(data["data"]["attributes"]["balance"] / 100, "usd")


def _searchapi(_):
    data = _http("https://www.searchapi.io/api/v1/me", "SEARCHAPI_API_KEY", "Authorization", "Bearer ")
    fields = {**data, **(data.get("account") or {}), **(data.get("subscription") or {})}
    allowance = fields.get("monthly_allowance")
    free = max(allowance - fields.get("current_month_usage", 0), 0) if allowance else None
    return _record(fields.get("remaining_searches"), "searches", free, allowance, fields.get("period_end"))


def _serper(_):
    # Not in Serper's public docs; several independent clients use it.
    return _record(_http("https://google.serper.dev/account", "SERPER_API_KEY", "X-API-KEY")["balance"], "credits")


def _exa(_):
    # Needs a Team Management service key, which Exa enables on request. The
    # search key is rejected with 401.
    data = _http("https://admin-api.exa.ai/team-management/credits", "EXA_SERVICE_KEY", "x-api-key")
    expiring = [item for item in data.get("expiring_credits") or []
                if (parse_time(item.get("expires_at")) or now()) > now()]
    soonest = min((item["expires_at"] for item in expiring), default=None)
    return _record(data["credits_usd"], "usd", sum(item["amount_usd"] for item in expiring) or None, None, soonest)


# provider -> (cache key, required environment variable or None for a CLI, fetcher)
SOURCES = {
    "firecrawl": ("firecrawl", None, _firecrawl),
    "tvly": ("tavily", "TAVILY_API_KEY", _tavily),
    "keenable": ("keenable", None, _keenable),
    "context-dev": ("context-dev", "CONTEXT_DEV_API_KEY", _context_dev),
    "parallel-cli": ("parallel", None, _parallel),
    "linkup": ("linkup", "LINKUP_API_KEY", _linkup),
    "you": ("you", "YOU_API_KEY", _you),
    "bing": ("searchapi", "SEARCHAPI_API_KEY", _searchapi),
    "google": ("serper", "SERPER_API_KEY", _serper),
    "exa": ("exa", "EXA_SERVICE_KEY", _exa),
    "exa-lite": ("exa", "EXA_SERVICE_KEY", _exa),
}
PASSIVE = {"kagi": "kagi"}


def _fresh(record, ttl):
    stamp = parse_time(record.get("fetched_at"))
    return stamp is not None and now() - stamp < ttl


def record_passive(provider, spendable, unit):
    """Save a balance seen in an ordinary response (no extra request)."""
    cache = read_json(BALANCES) or {}
    cache[PASSIVE[provider]] = {**_record(spendable, unit), "fetched_at": now().isoformat()}
    store(BALANCES, cache)


def balances(installed, offline):
    """Return {provider: record} for installed providers with a known balance.

    `installed` maps provider names to executable paths, as rankings.py builds
    it. Stale entries are refreshed in parallel unless `offline` is set.
    """
    cache = read_json(BALANCES) or {}
    result, due = {}, {}
    for provider, path in installed.items():
        if provider in PASSIVE:
            saved = cache.get(PASSIVE[provider])
            if saved and _fresh(saved, PASSIVE_TTL):
                result[provider] = saved
            continue
        if provider not in SOURCES:
            continue
        key, env, fetch = SOURCES[provider]
        if env and not os.environ.get(env, "").strip():
            continue
        saved = cache.get(key)
        if saved and (offline or _fresh(saved, TTL)):
            result[provider] = saved
        elif not offline:
            due.setdefault(key, (fetch, path, []))[2].append(provider)
    if due:
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(due)) as pool:
            futures = {key: pool.submit(fetch, path) for key, (fetch, path, _) in due.items()}
            for key, future in futures.items():
                try:
                    saved = future.result()
                except FETCH_ERRORS as error:
                    # Cache the failure too, so an outage costs one attempt per hour.
                    saved = {"error": type(error).__name__}
                saved["fetched_at"] = now().isoformat()
                cache[key] = saved
                for provider in due[key][2]:
                    result[provider] = saved
        try:
            store(BALANCES, cache)
        except OSError:
            pass
    return {provider: saved for provider, saved in result.items() if "error" not in saved}


def is_free(record):
    """True while expiring credits remain above the buffer and before reset."""
    free, allowance = record.get("free"), record.get("allowance")
    if not free or free <= 0 or (allowance and free <= allowance * FREE_BUFFER):
        return False
    resets = parse_time(record.get("resets_at"))
    return resets is None or resets > now()


def is_exhausted(record):
    spendable = record.get("spendable")
    return spendable is not None and spendable <= 0


def free_share(record):
    """Fraction of the allowance still free, used to spread work across accounts."""
    allowance = record.get("allowance")
    return record["free"] / allowance if allowance else 0.0


def describe(record):
    unit = record.get("unit")
    if is_exhausted(record):
        return "balance check: nothing left to spend"
    if is_free(record):
        amount = f"${record['free']:,.2f}" if unit == "usd" else f"{record['free']:,g}"
        total = f"/{record['allowance']:,g}" if record.get("allowance") else ""
        until = f" until {record['resets_at'][:10]}" if record.get("resets_at") else ""
        return f"expiring credits {amount}{total} {unit if unit != 'usd' else ''}{until}".replace("  ", " ")
    spendable = record.get("spendable")
    if spendable is None:
        return "balance unknown"
    return f"balance ${spendable:,.2f}" if unit == "usd" else f"balance {spendable:,g} {unit}"
