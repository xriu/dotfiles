#!/usr/bin/env python3
"""Read a web page or saved HTML as Markdown on this machine with webxtract.

    python3 scripts/webxtract.py URL
    python3 scripts/webxtract.py page.html --url https://example.com/post
    python3 scripts/webxtract.py --update     install it, or update it now

webxtract (https://github.com/taehnkim/webxtract, MIT) is a JavaScript library
with no command of its own, so this script fetches the page and runs it. The
library is one file with no dependencies. This script takes that file from the
npm registry, checks npm's published hash and runs no install scripts.

Once installed it stays current: a run that finds the last check more than an
hour old asks npm for the latest version first. A new version replaces the old
one only after it extracts a sample page, because releases before 1.0 can
change the API. When npm is unreachable the installed version still works.
"""
import argparse
import base64
import hashlib
from http.client import HTTPException
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import urlsplit
import urllib.request

from state import DATA_DIR, permit_refresh, read_json, store

LATEST = "https://registry.npmjs.org/webxtract/latest"
FOLDER = DATA_DIR / "webxtract"
CURRENT = FOLDER / "current.json"
MAX_HTML = 10 * 1024 * 1024  # webxtract's own input limit.
NODE = "webxtract needs Node.js 22.13 or later. See https://nodejs.org."
SAMPLE = ("<html><head><title>Sample page</title></head><body><article><h1>Sample page</h1>"
          "<p>Our crawler used to write one row per request, and most of its time went into waiting.</p>"
          "<p>We grouped the rows into batches of <strong>100</strong>, which saved a round trip each time.</p>"
          "</article></body></html>")
RUNNER = """
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const {extract} = await import(pathToFileURL(process.argv[1]).href)
const page = await extract(readFileSync(0, 'utf8'), {url: process.argv[2] || undefined, formats: ['markdown']})
const {title, authors, publishedAt, markdown} = page
console.log(JSON.stringify({title, authors, publishedAt, markdown}))
"""


class PageError(Exception):
    """A failure to report to the agent in one line."""


def installed():
    """The current version's {version, file}, or None."""
    current = read_json(CURRENT)
    if isinstance(current, dict) and shutil.which("node") and (FOLDER / str(current.get("file"))).is_file():
        return current
    return None


def extract(module, page, url=""):
    """Run webxtract on HTML text. The page is untrusted and the library updates
    itself, so Node may read only the library's folder and can't write files or
    start programs."""
    node = shutil.which("node")
    if not node:
        raise PageError(NODE)
    folder = module.resolve().parent
    try:
        run = subprocess.run([node, "--permission", f"--allow-fs-read={folder}", "--input-type=module", "-e", RUNNER,
                              str(folder / module.name), url], input=page, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=60)
    except subprocess.TimeoutExpired:
        raise PageError("webxtract timed out on this page.") from None
    if run.returncode:
        if "bad option" in run.stderr:
            raise PageError(NODE)
        reason = next((line for line in run.stderr.splitlines() if "Error" in line), "unknown error")
        raise PageError(f"webxtract failed: {reason.strip()}")
    return json.loads(run.stdout)


def update():
    """Install the latest version if it isn't here. Return the current one."""
    with urllib.request.urlopen(LATEST, timeout=8) as response:
        release = json.load(response)
    version, dist = release["version"], release["dist"]
    if not re.fullmatch(r"[0-9A-Za-z.+-]+", version):  # It becomes part of a file name.
        raise ValueError("unexpected version")
    current = installed()
    if current and current["version"] == version:
        return current
    if urlsplit(dist["tarball"]).hostname != "registry.npmjs.org" or not dist["tarball"].startswith("https:"):
        raise ValueError("unexpected download address")
    with urllib.request.urlopen(dist["tarball"], timeout=30) as response:
        package = response.read(MAX_HTML)
    if "sha512-" + base64.b64encode(hashlib.sha512(package).digest()).decode() != dist["integrity"]:
        raise ValueError("the download doesn't match npm's hash")
    with tarfile.open(fileobj=io.BytesIO(package)) as archive:
        source = archive.extractfile("package/dist/index.js").read()
    FOLDER.mkdir(parents=True, exist_ok=True)
    # Write to a temporary name first, so parallel agents never load half a file.
    with tempfile.NamedTemporaryFile(dir=FOLDER, suffix=".mjs", delete=False) as handle:
        handle.write(source)
    candidate = Path(handle.name)
    try:
        sample = extract(candidate, SAMPLE)
        if sample["title"] != "Sample page" or "batches of **100**" not in sample["markdown"]:
            raise ValueError("it failed the sample page")
        name = f"webxtract-{version}.mjs"
        candidate.replace(FOLDER / name)
    finally:
        candidate.unlink(missing_ok=True)
    store(CURRENT, {"version": version, "file": name})
    for old in FOLDER.glob("webxtract-*.mjs"):
        if old.name not in (name, current and current["file"]):  # Another agent may still be loading the last one.
            old.unlink(missing_ok=True)
    return {"version": version, "file": name}


UPDATE_ERRORS = (PageError, OSError, HTTPException, ValueError, KeyError, TypeError, AttributeError, tarfile.TarError)


def ready():
    """The installed version, brought up to date when the last check is old."""
    current = installed()
    if not current:
        raise PageError("webxtract isn't installed. Run: python3 scripts/webxtract.py --update")
    if permit_refresh(CURRENT):
        try:
            current = update()
        except UPDATE_ERRORS as error:
            print(f"webxtract update failed ({error}); using {current['version']}.", file=sys.stderr)
    return current


def fetch(url):
    """Return the page's HTML and its final address."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; micr-research)",
                                                   "Accept": "text/html,application/xhtml+xml"})
    with urllib.request.urlopen(request, timeout=20) as response:
        kind = response.headers.get_content_type()
        if kind not in ("text/html", "application/xhtml+xml"):
            raise PageError(f"This address returns {kind}, not HTML. Use markit for documents or curl for raw files.")
        raw = response.read(MAX_HTML + 1)
        return decode(raw, response.headers.get_content_charset()), response.geturl()


def decode(raw, charset=None):
    if len(raw) > MAX_HTML:
        raise PageError("The page is larger than webxtract's 10 MiB limit.")
    if not charset:
        declared = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", raw[:4096], re.I)
        charset = declared[1].decode() if declared else "utf-8"
    try:
        return raw.decode(charset, errors="replace")
    except LookupError:
        return raw.decode("utf-8", errors="replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", nargs="?", help="a web address or an HTML file")
    parser.add_argument("--url", default="", help="the original address of an HTML file, to resolve its links")
    parser.add_argument("--update", action="store_true", help="install webxtract, or update it now")
    args = parser.parse_args()
    if args.update == bool(args.page):
        parser.error("Give one page, or --update alone.")
    if args.update:
        try:
            print(f"webxtract {update()['version']} is installed and current.")
        except UPDATE_ERRORS as error:
            raise PageError(f"Couldn't install webxtract: {error}") from None
        return 0
    current = ready()
    if urlsplit(args.page).scheme in ("http", "https"):
        try:
            page, url = fetch(args.page)
        except (OSError, HTTPException, ValueError) as error:
            raise PageError(f"Couldn't fetch the page: {error}") from None
    else:
        page, url = decode(Path(args.page).read_bytes()), args.url
    result = extract(FOLDER / current["file"], page, url)
    text = (result["markdown"] or "").strip()
    if not text:
        raise PageError("No readable text in the HTML. The page may need a browser; use another extractor.")
    if len(text.split()) < 50:
        print("Very little text found. Check for a login, bot check or a page that needs a browser.", file=sys.stderr)
    header = (("Title", result["title"]), ("Authors", ", ".join(result["authors"] or [])),
              ("Published", result["publishedAt"]), ("Source", url))
    lines = [f"{label}: {value}" for label, value in header if value]
    try:
        print("\n".join([*lines, "", text]), flush=True)
    except BrokenPipeError:  # The reader, such as `head`, has what it needs.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (PageError, OSError) as exc:
        sys.exit(str(exc))
