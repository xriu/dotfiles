#!/usr/bin/env bash
# Standalone agents setup (not part of setup.sh): links skills and config,
# then copies pi subagent roles.
set -euo pipefail

readonly DOTFILES="$HOME/dotfiles"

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
