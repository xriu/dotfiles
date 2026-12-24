#!/usr/bin/env python3
"""Report what micr-research can use on this machine and how to set up the rest.

    python3 scripts/configure.py                 JSON report for the agent
    python3 scripts/configure.py save [--skip AREA,...|all]
    python3 scripts/configure.py notice      at most one notice for the user

The report only states facts the script can learn cheaply and safely: which
executables are on PATH, which environment variables are set and which
accounts already returned a balance. It never runs a login and never reads a
credential. The agent does the rest, following references/setup.md: it runs
the install commands itself, runs each tool's `verify` command when sign-in is
unknown, and asks the user only for what needs a person (a sign-in or a key).

`save` records that setup ran, plus the areas the user chose to skip, so the
setup notice stops. It stores no secrets. `notice` is the one place notices
come from. SKILL.md has agents run it when the skill loads, and
rankings.py calls show_notices too, because agents that ran a ranking command
sometimes forget the final step. The ledger in state.notice keeps it to one.
"""
import argparse
import json
import os
import platform
from pathlib import Path
import re
import shutil
import sys

import credits
from search_api import MODES as API_MODES, credential_for
from state import CACHE, load_config, notice, now, update_config
import transcription
import webxtract

UV = "uv tool install"
NPM = "npm install -g"


def npm_binary(package):
    """Install command for a package that downloads its binary after install.

    Recent npm skips those scripts unless the package is named, which leaves a
    command that is on PATH but can't run. Older npm ignores the flag.
    """
    return f"{NPM} --allow-scripts={package} {package}"


# One entry per tool. `install` is a command, or a {platform: command} map
# keyed by "darwin", "linux" and "windows". `account` is None when the tool
# works without one, else how to sign in. `env` names the API key variable the
# tool also accepts. `verify` prints the sign-in state without changing it;
# the agent runs it when the report can't tell.
TOOLS = {
    "keenable": dict(install={"darwin": "brew install keenableai/tap/keenable-cli",
                              "linux": "curl --proto '=https' --tlsv1.2 -LsSf https://github.com/keenableai/keenable-cli/releases/latest/download/keenable-cli-installer.sh | sh",
                              "windows": 'powershell -c "irm https://github.com/keenableai/keenable-cli/releases/latest/download/keenable-cli-installer.ps1 | iex"'},
                     account=None, verify="keenable status --json", signup="https://app.keenable.ai",
                     note="Searches and fetches pages without an account; `keenable login` raises the rate limit."),
    "scrapling": dict(install=f"{UV} 'scrapling[fetchers,shell]' && scrapling install", account=None,
                      verify="scrapling --help", signup=None, note="Local extraction, no account."),
    "webxtract": dict(install="python3 scripts/webxtract.py --update", account=None,
                      verify="python3 scripts/webxtract.py https://www.iana.org/domains/reserved", signup=None,
                      note="Local extraction, no account. Needs Node.js 22.13 or later and keeps itself up to date."),
    "firecrawl": dict(install=f"{NPM} firecrawl-cli", account="firecrawl login", env="FIRECRAWL_API_KEY",
                      verify="firecrawl view-config", signup="https://www.firecrawl.dev/app/api-keys"),
    "tvly": dict(install=f"{NPM} @tavily/cli", account="tvly login", env="TAVILY_API_KEY", verify="tvly auth",
                 signup="https://app.tavily.com"),
    "parallel-cli": dict(install={"darwin": "curl -fsSL https://parallel.ai/install.sh | bash",
                                  "linux": "curl -fsSL https://parallel.ai/install.sh | bash",
                                  "windows": npm_binary("parallel-web-cli")}, account="parallel-cli login", env="PARALLEL_API_KEY",
                         verify="parallel-cli auth --json", signup="https://platform.parallel.ai"),
    "linkup": dict(install=f"{NPM} linkup-search-cli", account="linkup setup", verify="linkup config",
                   signup="https://app.linkup.so"),
    "bx": dict(install=f"{NPM} @brave/brave-search-cli", account="bx config set-key KEY",
               verify="bx config show-key", signup="https://api-dashboard.search.brave.com"),
    "octen": dict(install=f"{NPM} @octen.ai/cli", account="octen login", verify="octen whoami",
                  signup="https://octen.ai"),
    "kagi": dict(install=npm_binary("kagi-cli"), account="kagi auth set --session-token TOKEN_URL",
                 verify="kagi auth status", signup="https://kagi.com/api/keys", env="KAGI_API_KEY"),
    "markit": dict(install=f"{NPM} @shiftlabs/markit", account=None, verify="markit --help", signup=None,
                   note="PDF, Office and other documents to Markdown."),
    "gh": dict(install={"darwin": "brew install gh", "linux": "see https://github.com/cli/cli/blob/trunk/docs/install_linux.md",
                        "windows": "winget install --id GitHub.cli"},
               account="gh auth login", verify="gh auth status", signup="https://github.com/signup", env="GH_TOKEN"),
    "gitquarry": dict(install=npm_binary("gitquarry"), account="gh auth token | gitquarry auth login --token-stdin", env="GITQUARRY_TOKEN",
                      verify="gitquarry auth status", signup=None,
                      note="Uses a GitHub token; `gh auth token` can supply it."),
    "reddit": dict(install=npm_binary("@microck/reddit-cli"), account=None, verify="reddit auth status",
                   signup="https://www.reddit.com/prefs/apps",
                   note="Works without an account through the Arctic Shift archive; "
                        "`reddit auth login --client-id ID --client-secret-stdin` adds live Reddit search."),
    "hf": dict(install=f"{UV} huggingface_hub", account=None, verify="hf models ls --help", signup=None,
               note="Public Hub searches need no login. A connected Hugging Face MCP may already cover them."),
    "yt-dlp": dict(install=f"{UV} 'yt-dlp[default]'", account=None, verify="yt-dlp --version", signup=None),
    "ffmpeg": dict(install={"darwin": "brew install ffmpeg", "linux": "sudo apt-get install -y ffmpeg",
                            "windows": "winget install --id Gyan.FFmpeg"},
                   account=None, verify="ffmpeg -version", signup=None),
    "gemini-api": dict(install={"darwin": "curl -fsSL https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.sh | bash", "linux": "curl -fsSL https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.sh | bash",
                                "windows": 'powershell -c "iwr -useb https://raw.githubusercontent.com/google-gemini/gemini-api-cli/main/scripts/install.ps1 | iex"'},
                       account="gemini-api configure", env="GEMINI_API_KEY", verify="gemini-api whoami",
                       signup="https://aistudio.google.com/apikey",
                       note="Check Deep Research access, storage permission and budget separately."),
    "context-dev": dict(install="go install github.com/context-dot-dev/context-dev-cli/cmd/context-dev@latest", account="set CONTEXT_DEV_API_KEY", env="CONTEXT_DEV_API_KEY",
                        verify="context-dev --help", signup="https://context.dev/signup",
                        note="Search and page reads work without a key; deep research needs one."),
}

# Everyday names, because a new user can't guess that `bx` is Brave. The user
# guide lists the same tools; tests/test-routing.py checks that none is missing.
LABELS = {
    "keenable": "Keenable", "scrapling": "Scrapling", "webxtract": "Webxtract", "firecrawl": "Firecrawl", "tvly": "Tavily",
    "parallel-cli": "Parallel", "linkup": "Linkup", "bx": "Brave", "octen": "Octen", "kagi": "Kagi",
    "markit": "markit", "gh": "GitHub CLI", "gitquarry": "gitquarry", "reddit": "reddit-cli",
    "hf": "Hugging Face", "yt-dlp": "yt-dlp", "ffmpeg": "FFmpeg", "gemini-api": "Gemini",
    "context-dev": "Context.dev", "transcribe-cpp": "transcribe.cpp",
    "exa API": "Exa", "perplexity-fast API": "Perplexity", "webiq API": "WebIQ", "you API": "You.com",
    "deepseek API": "DeepSeek", "seltz API": "Seltz", "kagi API": "Kagi", "google API": "Google via Serper",
    "bing API": "Bing via SearchAPI", "model": "Transcription model",
}


def display_names(names):
    """Everyday names plus what the user types, such as Brave (`bx`). API-only tools share one label."""
    shown = ["a transcription model" if name == "model" else f"{LABELS[name]} (`{name}`)"
             for name in names if not name.endswith(" API")]
    keyed = [LABELS[name] for name in names if name.endswith(" API")]
    if keyed:
        shown.append(f"with an API key: {', '.join(keyed)}")
    return ", ".join(shown)


# Areas group tools by what the user gets. An area is usable when any one of
# its tools is; `without` says what research loses while it is missing.
AREAS = (
    ("web-search", "Web search", ("keenable", "firecrawl", "tvly", "parallel-cli", "linkup", "bx", "octen", "kagi", "context-dev"),
     "General web discovery may be unavailable. Known sources and specialist tools can still work."),
    ("extraction", "Pages and PDFs", ("keenable", "webxtract", "scrapling", "firecrawl", "tvly", "markit", "context-dev", "parallel-cli"),
     "Pages behind scripts or bot checks and PDFs can't be read."),
    ("github", "GitHub", ("gh", "gitquarry"),
     "Code search, repository discovery and issue checks are skipped."),
    ("huggingface", "AI models", ("hf",),
     "Hub search needs a connected Hugging Face MCP or the public Hub API."),
    ("reddit", "Reddit", ("reddit",), "Practitioner opinions from Reddit are skipped."),
    ("video", "Video captions", ("yt-dlp",), "What someone said in a video can't be checked."),
    ("transcription", "Transcription", ("ffmpeg", "transcribe-cpp", "model"),
     "Audio without captions can't be transcribed on this machine."),
    ("visual-video", "On-screen video", ("gemini-api",),
     "Slides, charts and demos in videos can't be inspected."),
    ("deep-research", "Hosted research", ("parallel-cli", "context-dev", "gemini-api"),
     "Long multi-source investigations run by hand, one search at a time."),
)
# Transcription needs all three parts; every other area needs any one tool.
NEEDS_ALL = {"transcription"}
PREREQUISITES = {
    "npm": "install Node.js LTS from https://nodejs.org (or `brew install node`)",
    "uv": {"windows": 'powershell -c "irm https://astral.sh/uv/install.ps1 | iex"',
           "default": "curl -LsSf https://astral.sh/uv/install.sh | sh"},
    "go": {"darwin": "brew install go", "default": "see https://go.dev/doc/install"},
}


def _platform():
    return {"Darwin": "darwin", "Windows": "windows"}.get(platform.system(), "linux")


def _for_platform(command, system):
    if isinstance(command, dict):
        return command.get(system) or command.get("default")
    return command


def _transcription_parts(config):
    """The runtime and the default model are files, not executables."""
    runtime = transcription.runtime_python()
    model_path = (config.get("transcription") or {}).get("path")
    venv = transcription.shlex_path(transcription.VENV)
    return {
        "transcribe-cpp": dict(installed=runtime.exists(), signed_in=True, account=None, verify=None,
                               install=f"python3 -m venv {venv} && {transcription.shlex_path(runtime)}"
                                       " -m pip install --upgrade 'transcribe-cpp>=0.6'"),
        "model": dict(installed=bool(model_path and os.path.exists(os.path.expanduser(model_path))),
                      signed_in=True, account=None, verify=None,
                      install="python3 scripts/rankings.py transcribe, run the top model's install: line, "
                              "then save it with --default MODEL"),
    }


def report(config):
    system = _platform()
    on_path = {name: bool(shutil.which(name)) for name in TOOLS}
    on_path["webxtract"] = bool(webxtract.installed())  # A library the skill keeps, not a command.
    # A cached balance proves the account works without running anything.
    known = credits.balances({name: name for name, found in on_path.items() if found}, offline=True)
    tools = {}
    for name, spec in TOOLS.items():
        # True when no account is needed, a key is set or a balance came back.
        # Otherwise None, never False: credentials can live where the script
        # doesn't look, so the agent runs `verify` to find out.
        env = spec.get("env")
        if spec["account"] is None or name in known or (env and os.environ.get(env, "").strip()):
            signed_in = True
        else:
            signed_in = None
        tools[name] = dict(spec, installed=on_path[name], signed_in=signed_in,
                           install=_for_platform(spec["install"], system))
    tools.update(_transcription_parts(config))
    # API-only search modes need no install: setting the key is the setup.
    api_tools = []
    for mode, (env_var, *_) in API_MODES.items():
        name = f"{mode} API"
        if any(tools.get(other, {}).get("env") == env_var for other in api_tools):
            continue  # exa and exa-lite share one key.
        tools[name] = dict(installed=bool(credential_for(mode)), signed_in=True, install=None,
                           account=f"set {env_var}", env=env_var, verify=None, signup=None)
        api_tools.append(name)

    skipped = set((config.get("setup") or {}).get("skipped", []))
    areas = []
    for area_id, title, members, without in AREAS:
        if area_id == "web-search":
            members = (*members, *api_tools)
        rows = [dict(tools[name], name=name) for name in members]
        usable = [row for row in rows if row["installed"]]
        complete = len(usable) == len(rows) if area_id in NEEDS_ALL else bool(usable)
        if not complete:
            status = "missing"
        elif all(row["signed_in"] is None for row in usable):
            status = "verify"
        else:
            status = "ready"
        areas.append(dict(id=area_id, title=title, status=status, skipped=area_id in skipped,
                          without=without, tools=rows))
    return dict(platform=system, providers=config.get("providers", {}),
                prerequisites={name: dict(installed=bool(shutil.which(name)), install=_for_platform(cmd, system))
                               for name, cmd in PREREQUISITES.items()},
                areas=areas)


def tool_table(areas):
    """Every tool by purpose, split into what this machine has and what it could add."""
    lines = ["| For | You have | You can add |", "| --- | --- | --- |"]
    for area in areas:
        have, add = (display_names([row["name"] for row in area["tools"] if row["installed"] is state]) or "-"
                     for state in (True, False))
        lines.append(f"| {area['title']} | {have} | {add} |")
    return "\n".join(lines)


def write_page(areas):
    """Save the introduction as one HTML file, for hosts that can show HTML in the chat.

    Tools reached only through an API key get their own row, because they have
    no command to install.
    """
    rows = []
    for area in areas:
        for title, keyed in ((area["title"], False), ("Search by API key", True)):
            tools = []
            for row in area["tools"]:
                name = row["name"]
                if name.endswith(" API") is not keyed:
                    continue
                label = LABELS[name]
                # Show the command only when it isn't just the name again.
                same = re.sub(r"\W", "", name) == re.sub(r"\W", "", label.lower())
                command = None if keyed or same or name == "model" else name
                tools.append(dict(name=name, label=label, command=command, installed=row["installed"],
                                  free=row["account"] is None))
            if tools:
                rows.append(dict(title=title, tools=tools))
    template = Path(__file__).resolve().parents[1] / "assets" / "introduction.html"
    page = CACHE / "introduction.html"
    page.write_text(template.read_text(encoding="utf-8").replace("AREAS=TOOL_DATA", f"AREAS={json.dumps(rows)}"),
                    encoding="utf-8")
    return page


# Part of every introduction, so a new user learns what to ask for even when
# every tool is already installed. README.md explains the same three depths in
# full, and assets/introduction.html draws them; keep all three in step.
USAGE = """You can ask in plain English:
- Quick lookup is the default: "When does Python 3.12 stop getting security fixes?"
- Deep starts when you ask or when a question needs multi-source work: "Deep research how heat pumps perform below freezing."
- Ultra runs parallel researchers only when you ask and is much slower: "Ultra research whether self-hosting Sentry pays off for a five-person team."

Tell me which providers to use or avoid, and I'll remember it."""


def setup_notice(config):
    """Introduce the skill and every tool it can use, once, and offer setup."""
    if "setup" in config:
        return
    areas = report(config)["areas"]
    if any(area["status"] == "missing" for area in areas):
        opening = "some research tools aren't set up yet, so this answer used fallbacks where it could."
        offer = "Want me to set up the missing tools? I install what I can and only ask when a sign-in is needed."
    else:
        opening = "your research tools are installed on this machine."
        offer = "Want to add another tool? Name it and I'll set it up."
    # The last two lines cover tools the report doesn't track: extra search CLIs
    # whose names other programs share, and X, which works with nothing installed.
    shown = notice("setup", f"""{opening}

{tool_table(areas)}

News and research papers use the web search tools. Image search needs Firecrawl, Tavily, Linkup or Brave.
Web search also works with Perplexity (`pplx`), Jina (`jina`), TinyFish (`tinyfish`), OpenAI (`openai`) and Anthropic (`ant`).
X posts need no setup. x-cli (`x`) and the official X CLI (`xurl`) are optional.

{USAGE}

{offer} Ask "how do I use micr-research?" any time.""")
    if shown:
        # The agent shows this page instead of the text when its host can. The
        # height fits a desktop chat; hosts that measure the page ignore it.
        print(f"PAGE {write_page(areas)} (height 918)", file=sys.stderr)


def show_notices(config, offline=False):
    """Print at most one pending notice. Both share one daily slot, so setup goes first."""
    setup_notice(config)
    transcription.upgrade_notice(config, offline)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", nargs="?", choices=["report", "save", "notice"], default="report")
    parser.add_argument("--skip", default="", metavar="AREA,...",
                        help="save: areas the user chose to skip, or `all` for every missing area")
    args = parser.parse_args()
    config = load_config()
    if args.action == "notice":
        show_notices(config)
        return 0
    if args.action == "save":
        valid = {area[0] for area in AREAS}
        skipped = [name.strip() for name in args.skip.split(",") if name.strip()]
        if skipped == ["all"]:  # The user declined setup outright.
            skipped = [area["id"] for area in report(config)["areas"] if area["status"] == "missing"]
        unknown = set(skipped) - valid
        if unknown:
            parser.error(f"Unknown area {', '.join(sorted(unknown))}. Choose from {', '.join(sorted(valid))}.")
        update_config("setup", {"completed_at": now().isoformat(), "skipped": skipped})
        print("Saved setup state.")
        return 0
    json.dump(report(config), sys.stdout, indent=1)
    print()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
