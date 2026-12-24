"""Local state shared by the research scripts: cache, user config and notices.

Three places, each with one job:
- CACHE holds re-downloadable data (rankings, balances, model catalog) and the
  notice ledger. Deleting it is always safe.
- CONFIG_PATH holds the user's saved preferences. It never stores secrets: API
  keys stay in each provider CLI's own auth or in environment variables.
- DATA_DIR holds downloaded local models and the transcription runtime venv.
"""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
import tempfile

_HOME = Path.home()
CACHE = Path(os.environ.get("XDG_CACHE_HOME") or _HOME / ".cache") / "research-skill"
CONFIG_PATH = Path(os.environ.get("XDG_CONFIG_HOME") or _HOME / ".config") / "micr-research" / "config.json"
DATA_DIR = Path(os.environ.get("XDG_DATA_HOME") or _HOME / ".local" / "share") / "micr-research"
NOTICE_LEDGER = CACHE / "notices.json"
# At most one notice per day across every script run, so a task that ranks
# search, then extract, then news never shows two notices.
NOTICE_COOLDOWN = timedelta(hours=24)


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None


def store(path, payload):
    """Write JSON atomically so parallel agents never read a half-written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as handle:
        temporary = Path(handle.name)
        try:
            json.dump(payload, handle, allow_nan=False, indent=2)
            handle.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def load_config():
    """Return the saved preferences, or {} when the user has not saved any."""
    # Unlike a disposable cache, an unreadable preference can hide a restriction.
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (ValueError, OSError) as exc:
        raise ValueError(f"Cannot read {CONFIG_PATH}. Fix the file before continuing. {exc}") from exc
    if not isinstance(config, dict):
        raise ValueError(f"{CONFIG_PATH} must contain a JSON object.")
    return config


def update_config(section, values):
    """Merge values into one top-level section of the config and save it."""
    config = load_config()
    config.setdefault(section, {}).update(values)
    store(CONFIG_PATH, config)
    return config


def parse_time(value):
    """Parse an ISO 8601 timestamp from a provider or the cache, or return None."""
    if not isinstance(value, str) or not value:
        return None
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)


def now():
    return datetime.now(timezone.utc)


def recently_written(path, interval):
    try:
        stamp = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
    except FileNotFoundError:
        return False
    return now() - stamp < interval


def permit_refresh(cache):
    # Avoid repeatedly delaying preflight on a network outage. The timestamp
    # records an attempt, independently of the last usable measurement.
    attempt = cache.with_suffix(".attempt")
    if recently_written(attempt, timedelta(hours=1)):
        return False
    try:
        attempt.parent.mkdir(parents=True, exist_ok=True)
        attempt.touch()
    except OSError:
        pass
    return True


def notice(notice_id, text):
    """Print one rate-limited notice for the agent to relay to the user.

    `text` is Markdown and may span lines. It goes to stderr between
    `NOTICE [id]` and `END NOTICE`. SKILL.md tells agents to paste the lines
    between the markers at the end of their reply. Each ID is shown once, and no notice follows another within
    NOTICE_COOLDOWN.
    """
    ledger = read_json(NOTICE_LEDGER) or {}
    shown = ledger.get("shown", {})
    last = parse_time(ledger.get("last_shown_at"))
    if notice_id in shown or (last and now() - last < NOTICE_COOLDOWN):
        return False
    stamp = now().isoformat()
    shown[notice_id] = stamp
    try:
        store(NOTICE_LEDGER, {"last_shown_at": stamp, "shown": shown})
    except OSError:
        return False  # Without a ledger the notice would repeat on every run.
    print(f"NOTICE [{notice_id}]\n**micr-research:** {text}\nEND NOTICE", file=sys.stderr)
    return True
