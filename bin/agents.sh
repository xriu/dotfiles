#!/usr/bin/env bash
# Standalone agents setup (not part of setup.sh): links skills and config,
# then copies pi subagent roles.
set -euo pipefail

readonly DOTFILES="$HOME/dotfiles"

# The terminal-browser cask owns the source of its skill. Copy an updated
# SKILL.md into the dotfiles so the vendored copy stays in step with the
# installed version.
sync_terminal_browser_skill() {
    local skill_dst="$DOTFILES/home/.skills/zenbu-labs/terminal-browser"
    local bin target root skill

    command -v terminal-browser >/dev/null || return 0
    bin="$(command -v terminal-browser)"
    # /opt/homebrew/bin/terminal-browser links into the versioned Caskroom dir.
    while [[ -L "$bin" ]]; do
        target="$(readlink "$bin")"
        [[ "$target" == /* ]] || target="$(dirname "$bin")/$target"
        bin="$target"
    done
    root="${bin%/bin/terminal-browser}"
    skill="$root/skills/default/terminal-browser"
    [[ -f "$skill/SKILL.md" ]] || return 0
    if cmp -s "$skill/SKILL.md" "$skill_dst/SKILL.md"; then
        return 0
    fi
    mkdir -p "$skill_dst"
    cp "$skill/SKILL.md" "$skill_dst/SKILL.md"
    printf 'Synced terminal-browser skill into: %s\n' "$skill_dst"
    printf 'Commit the change in %s\n' "$DOTFILES"
}

sync_terminal_browser_skill

# Config runs first: it records the terminal-browser skill opt-out so that
# link_skills can publish the dotfiles copy of that skill name.
"$DOTFILES/scripts/link-agents.sh" config skills

# The subagent manager rejects symlinks, so roles and settings are copied.
readonly SUBAGENT_SRC="$DOTFILES/home/.pi/agent/subagent-manager"
readonly SUBAGENT_DST="$HOME/.pi/agent/subagent-manager"
test -d "$SUBAGENT_SRC/agents"
rm -rf "$SUBAGENT_DST/agents"
mkdir -p "$SUBAGENT_DST/agents"
cp -R "$SUBAGENT_SRC/agents/." "$SUBAGENT_DST/agents/"
cp "$SUBAGENT_SRC/settings.json" "$SUBAGENT_DST/settings.json"
printf 'Copied pi subagent roles and settings\n'
