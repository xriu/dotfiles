"""Rank local speech-to-text models for this machine and the user's languages.

Two sources, each doing the job it is good at:
- transcribe.cpp's release catalog (catalog.db) is the candidate list. Every
  model in it runs on the one local runtime (`pip install transcribe-cpp`), and
  every model was measured the same way: FLEURS word error rate per language on
  the Q8_0 GGUF, plus speed on four reference machines. Ranking uses the
  FLEURS mean over the user's languages because it is the only score that is
  comparable across all candidates and covers every language.
- The Open ASR Leaderboard is an independent check on harder English and
  multilingual audio (meetings, earnings calls, accents). It covers fewer of
  the catalog's models, so it does not order the list. It gates the upgrade
  notice instead: a model is only announced as better when no leaderboard
  number contradicts the catalog.
"""
from datetime import timedelta
import hashlib
from http.client import HTTPException
import html
import json
import os
import platform
import re
import shlex
import shutil
import sqlite3
import subprocess
import sys
import urllib.request

from state import CACHE, DATA_DIR, notice, permit_refresh, read_json, recently_written, store

CATALOG_URL = "https://github.com/handy-computer/transcribe.cpp/releases/latest/download/catalog.db"
LEADERBOARD_URL = "https://hf-audio-open-asr-leaderboard.hf.space/config"
CATALOG = CACHE / "stt-catalog.db"
LEADERBOARD = CACHE / "open-asr.json"
WEEK = timedelta(days=7)
MODELS_DIR = DATA_DIR / "models"
VENV = DATA_DIR / "venv"
REFERENCE_NAMES = {"m1": "an Apple M1", "m4": "an Apple M4", "m4-max": "an Apple M4 Max", "ryzen-4750u": "a Ryzen 7 4750U laptop"}
LANGUAGE_NAMES = {
    "Arabic": "ar", "Chinese": "zh", "Dutch": "nl", "English": "en", "French": "fr", "German": "de", "Greek": "el",
    "Hindi": "hi", "Italian": "it", "Japanese": "ja", "Korean": "ko", "Polish": "pl", "Portuguese": "pt",
    "Russian": "ru", "Spanish": "es", "Swedish": "sv", "Turkish": "tr", "Ukrainian": "uk", "Vietnamese": "vi",
}
CODE_NAMES = {code: name for name, code in LANGUAGE_NAMES.items()}
# A model must make at least this many fewer errors (relative) to be announced.
UPGRADE_MARGIN = 0.05
# Slower than playback on the reference machine: an hour of audio would take
# more than an hour, so the model is left out.
MIN_REAL_TIME = 1.0
NETWORK_ERRORS = (OSError, ValueError, HTTPException)


def _download(url, limit):
    request = urllib.request.Request(url, headers={"User-Agent": "micr-research"})
    with urllib.request.urlopen(request, timeout=20) as response:
        raw = response.read(limit + 1)
    if len(raw) > limit:
        raise ValueError(f"Oversized download from {url}")
    return raw


def refresh(offline):
    """Refresh the catalog and leaderboard at most weekly. Failures keep old data."""
    if offline:
        return
    if not recently_written(CATALOG, WEEK) and permit_refresh(CATALOG):
        try:
            raw = _download(CATALOG_URL, 32 << 20)
            expected = _download(CATALOG_URL + ".sha256", 1024).decode().split()[0]
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError("catalog.db checksum mismatch")
            CATALOG.parent.mkdir(parents=True, exist_ok=True)
            temporary = CATALOG.with_suffix(".tmp")
            temporary.write_bytes(raw)
            temporary.replace(CATALOG)
        except NETWORK_ERRORS as error:
            print(f"Model catalog refresh unavailable ({type(error).__name__}); using saved data.", file=sys.stderr)
    if not recently_written(LEADERBOARD, WEEK) and permit_refresh(LEADERBOARD):
        try:
            store(LEADERBOARD, parse_leaderboard(json.loads(_download(LEADERBOARD_URL, 64 << 20))))
        except (*NETWORK_ERRORS, KeyError, TypeError) as error:
            print(f"Open ASR Leaderboard refresh unavailable ({type(error).__name__}); using saved data.", file=sys.stderr)


def _repo(cell):
    # Model cells are links such as <a href="https://huggingface.co/ORG/NAME">;
    # commercial APIs link elsewhere and cannot match a catalog model.
    text = str(cell)
    match = re.search(r'href="https://huggingface\.co/([^"/]+/[^"/?#]+)"', text)
    if match:
        return match.group(1)
    # Otherwise use the first text node; badges such as NEW sit in later tags.
    label = re.search(r"^(?:<[^>]+>)*([^<]+)", text)
    first = html.unescape(label.group(1)).split() if label else []
    return first[0] if first and "/" in first[0] else None


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_leaderboard(config):
    """Pull the English and multilingual tables out of the Space's Gradio config.

    The results dataset behind the Space is private, but the Space embeds its
    current tables in this public config. If the layout changes, parsing fails
    loudly and the saved copy stays in use.
    """
    english, languages = {}, {}
    for component in config["components"]:
        value = component.get("props", {}).get("value")
        if component.get("type") != "dataframe" or not isinstance(value, dict):
            continue
        headers, rows = value.get("headers") or [], value.get("data") or []
        if "Rank Δ" in headers and "Average WER ⬇️" in headers:
            model, score = headers.index("model"), headers.index("Average WER ⬇️")
            for row in rows:
                if (repo := _repo(row[model])) and (wer := _number(row[score])) is not None:
                    english[repo] = wer
        elif "Average ER ⬇️" in headers and "Coverage" in headers:
            model = headers.index("Model")
            columns = {index: LANGUAGE_NAMES.get(header.split()[-1]) for index, header in enumerate(headers)}
            for row in rows:
                if not (repo := _repo(row[model])):
                    continue
                scores = {code: _number(row[index]) for index, code in columns.items() if code}
                languages[repo] = {code: score for code, score in scores.items() if score is not None}
    if not english:
        raise ValueError("Open ASR Leaderboard layout changed")
    return {"english": english, "languages": languages}


def machine():
    """Describe this machine by the catalog reference machine closest to it."""
    try:
        ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (ValueError, OSError, AttributeError):
        ram = 8 << 30
    if sys.platform == "darwin" and platform.machine() == "arm64":
        try:
            chip = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True,
                                  text=True, timeout=5).stdout
        except (OSError, subprocess.SubprocessError):
            chip = ""
        reference = "m1" if "M1" in chip and "Max" not in chip else "m4-max" if re.search(r"Max|Ultra", chip) else "m4"
        return {"ram": ram, "reference": reference, "backend": "metal"}
    nvidia = shutil.which("nvidia-smi")
    if nvidia and subprocess.run([nvidia, "-L"], capture_output=True, timeout=10).returncode == 0:
        # The catalog publishes no CUDA speed, so speed is not shown for CUDA.
        return {"ram": ram, "reference": None, "backend": "cuda"}
    return {"ram": ram, "reference": "ryzen-4750u", "backend": "cpu"}


def default_languages():
    locale = (os.environ.get("LC_ALL") or os.environ.get("LANG") or "").split(".")[0].split("_")[0].lower()
    return ["en"] if locale in ("", "c", "posix", "en") else ["en", locale]


def runtime_python():
    """The interpreter of the micr-research venv that has transcribe-cpp."""
    return VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def rank(languages):
    """Return candidate models for these languages, best first, or raise ValueError."""
    if not CATALOG.exists():
        raise ValueError("No model catalog yet. Run `python3 scripts/rankings.py transcribe` with network access.")
    board = read_json(LEADERBOARD) or {"english": {}, "languages": {}}
    host = machine()
    db = sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)
    try:
        placeholders = ",".join("?" * len(languages))
        rows = db.execute(f"""
            SELECT m.variant, m.display_name, m.upstream_repo, m.published_repo, d.language, a.err_pct
            FROM models m
            JOIN capabilities c ON c.variant = m.variant AND c.capability = 'transcribe' AND c.supported = 1
            JOIN accuracy a ON a.variant = m.variant AND a.quant = 'Q8_0' AND a.metric = 'wer'
            JOIN datasets d ON d.dataset_id = a.dataset_id AND d.dataset = 'fleurs' AND d.language IN ({placeholders})
            WHERE m.published_repo IS NOT NULL""", languages).fetchall()
        downloads = db.execute("SELECT variant, quant, filename, size_bytes FROM downloads").fetchall()
        speeds = db.execute("""SELECT variant, machine, backend, quant, xrt_wall FROM speed
                               WHERE sample = 'dots' AND xrt_wall IS NOT NULL""").fetchall()
    finally:
        db.close()
    models = {}
    for variant, display, upstream, published, language, err in rows:
        model = models.setdefault(variant, {"variant": variant, "display": display, "upstream": upstream,
                                            "published": published, "fleurs": {}})
        model["fleurs"][language] = err
    files = {}
    for variant, quant, filename, size in downloads:
        files.setdefault(variant, {})[quant] = (filename, size)
    speed = {(variant, where, backend, quant): xrt for variant, where, backend, quant, xrt in speeds}
    ranked = []
    for model in models.values():
        if set(model["fleurs"]) != set(languages):
            continue  # Unmeasured in one of the user's languages.
        # Q8_0 matches the measured quant; Q4_K_M is the fallback for small RAM.
        quant = next((q for q in ("Q8_0", "Q4_K_M") if q in files.get(model["variant"], {})
                      and files[model["variant"]][q][1] <= host["ram"] / 4), None)
        if not quant:
            continue
        filename, size = files[model["variant"]][quant]
        xrt = speed.get((model["variant"], host["reference"], host["backend"], quant))
        if xrt is not None and xrt < MIN_REAL_TIME:
            continue
        path = MODELS_DIR / filename
        open_asr = {}
        if "en" in languages and model["upstream"] in board["english"]:
            open_asr["en"] = board["english"][model["upstream"]]
        for language in languages:
            score = board["languages"].get(model["upstream"], {}).get(language)
            if language != "en" and score is not None:
                open_asr[language] = score
        ranked.append({
            **model, "quant": quant, "filename": filename, "size": size, "path": str(path),
            "installed": path.exists(), "url": f"https://huggingface.co/{model['published']}/resolve/main/{filename}",
            "score": sum(model["fleurs"].values()) / len(languages), "open_asr": open_asr,
            "speed": xrt,
            "reference": host["reference"], "backend": host["backend"],
        })
    ranked.sort(key=lambda item: item["score"])
    return ranked


def describe(model):
    fleurs = ", ".join(f"{code} {err:.2f}%" for code, err in model["fleurs"].items())
    parts = [f"FLEURS {fleurs} (transcribe.cpp, Q8_0)"]
    if model["open_asr"]:
        parts.append("Open ASR " + ", ".join(f"{code} {err:.2f}%" for code, err in model["open_asr"].items()))
    if model["speed"]:
        parts.append(f"{model['speed']:.1f}x real time on {REFERENCE_NAMES[model['reference']]} ({model['backend']})")
    return "; ".join(parts)


def _size(size):
    return f"{size / 1e9:.1f} GB" if size >= 1e9 else f"{size / 1e6:.0f} MB"


def print_ranking(languages, default, limit=8):
    ranked = rank(languages)
    if not ranked:
        raise ValueError(f"No catalog model fits this machine for {', '.join(languages)}.")
    python = runtime_python()
    if not python.exists():
        print(f"runtime: python3 -m venv {shlex_path(VENV)} && {shlex_path(python)} -m pip install --upgrade 'transcribe-cpp>=0.6'")
    for position, model in enumerate(ranked[:limit], start=1):
        tags = [model["quant"], _size(model["size"])]
        tags += ["installed"] * model["installed"] + ["your default"] * (model["variant"] == default)
        print(f"{position}. {model['variant']} ({', '.join(tags)})  [{describe(model)}]")
        print(f"   run: {shlex_path(python)} scripts/transcribe.py --model {shlex_path(model['path'])} "
              f"--language {languages[0]} --format txt AUDIO")
        if not model["installed"]:
            print(f"   install: curl -fL --create-dirs -o {shlex_path(model['path'])} {model['url']}")


def shlex_path(path):
    """Quote a path for the printed shell command, keeping ~ readable."""
    text = str(path)
    home = os.path.expanduser("~")
    if text.startswith(home + os.sep):
        rest = text[len(home):]
        return "~" + (rest if shlex.quote(rest) == rest else shlex.quote(rest))
    return shlex.quote(text)


def _contradicted(candidate, current):
    # Lower is better everywhere. Any leaderboard language where the candidate
    # is worse vetoes the claim, even if FLEURS favours it.
    shared = candidate["open_asr"].keys() & current["open_asr"].keys()
    return any(candidate["open_asr"][code] > current["open_asr"][code] for code in shared)


def upgrade_notice(config, offline):
    """Announce a better model than the saved default, at most once per model."""
    settings = config.get("transcription") or {}
    current_variant = settings.get("model")
    if not current_variant or settings.get("check_updates") is False:
        return
    refresh(offline)
    languages = settings.get("languages") or default_languages()
    try:
        ranked = rank(languages)
    except (ValueError, sqlite3.Error):
        return
    current = next((model for model in ranked if model["variant"] == current_variant), None)
    if not ranked or current is None or ranked[0]["variant"] == current_variant:
        return
    best = ranked[0]
    reduction = 1 - best["score"] / current["score"]
    if reduction < UPGRADE_MARGIN or _contradicted(best, current):
        return
    names = [CODE_NAMES.get(code, code) for code in languages]
    where = "" if names == ["English"] else " in " + " and ".join(names)
    lines = [f"{best['display']} now ranks above your transcription model, {current['display']}.",
             f"- **Accuracy:** {reduction:.0%} fewer errors{where}"]
    if best["speed"] and current["speed"]:
        ratio = best["speed"] / current["speed"]
        reference = REFERENCE_NAMES[best["reference"]]
        if ratio >= 1.1:
            lines.append(f"- **Speed:** {ratio:.1f}x faster on {reference}")
        elif ratio <= 0.9:
            lines.append(f"- **Speed:** {1 / ratio:.1f}x slower on {reference}")
        else:
            lines.append(f"- **Speed:** about the same on {reference}")
    lines += [f"- **Download:** {_size(best['size'])}", "", "Install it and make it your default?"]
    text = "\n".join(lines)
    notice(f"stt:{best['variant']}", text)
