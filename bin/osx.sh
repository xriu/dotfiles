#!/bin/bash

# Return 0 when the current user is root or in the macOS admin group.
function is_admin() {
    [[ $EUID -eq 0 ]] || id -Gn | tr ' ' '\n' | grep -qx 'admin'
}

# Install packages
function install_osx_packages() {

    # Load Homebrew from /opt/homebrew when present, or install it when permitted.
    if ! command -v brew >/dev/null 2>&1; then
        if [[ -x /opt/homebrew/bin/brew ]]; then
            eval "$(/opt/homebrew/bin/brew shellenv)"
        elif [[ -d /opt/homebrew && -w /opt/homebrew ]] || is_admin; then
            echo "Installing homebrew"
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
            eval "$(/opt/homebrew/bin/brew shellenv)"
        else
            echo "Cannot install Homebrew without admin privileges. Ask IT to create a user-owned /opt/homebrew and install Xcode CLT." >&2
            return 1
        fi
    fi

    # Update
    brew update

    brew_setup || return 1
    mise_setup || return 1
    agents_setup || return 1
    fish_setup || return 1
    rex_setup || return 1

    # Cleanup
    brew cleanup

}

# Brew install
function brew_setup() {

    echo "Brew install packages"

    local brewfile_src="$HOME/dotfiles/home/.homebrew/Brewfile"
    local brewfile_dst="$HOME/.homebrew/Brewfile"

    link_dotfile "$brewfile_src" "$brewfile_dst" || return 1

    # Install Rosetta when missing; warn and continue if a standard user cannot install it.
    if [[ ! -f /Library/Apple/usr/share/rosetta/rosetta ]]; then
        if ! softwareupdate --install-rosetta --agree-to-license; then
            echo "Warning: could not install Rosetta 2. Ask IT to install it if needed." >&2
        fi
    fi

    # Trust every third-party tap declared in Brewfile before brew bundle loads it.
    local tap
    local -a taps=()
    while IFS= read -r tap; do
        [[ -n "$tap" ]] && taps+=("$tap")
    done < <(HOMEBREW_NO_AUTO_UPDATE=1 brew bundle list --tap --file="$brewfile_dst")

    if [[ ${#taps[@]} -gt 0 ]]; then
        brew trust --tap "${taps[@]}"
    fi

    brew bundle --file="$brewfile_dst"

}

# Link a dotfiles path into $HOME without overwriting unmanaged paths.
function link_dotfile() {

    local src="$1"
    local dst="$2"

    if [[ ! -e "$src" ]]; then
        echo "Missing dotfile source: $src" >&2
        return 1
    fi

    mkdir -p "$(dirname "$dst")"

    # A link may carry a trailing slash; compare the paths without one.
    local current
    current="$(readlink "$dst" || true)"

    if [[ -L "$dst" && "${current%/}" == "${src%/}" ]]; then
        return 0
    elif [[ -e "$dst" || -L "$dst" ]]; then
        # Keep an unmanaged path instead of overwriting it.
        echo "Existing path found at $dst; preserve or remove it before setup." >&2
        return 1
    fi

    ln -s "$src" "$dst"

}

function mise_setup() {

    echo "Mise setup"

    link_dotfile \
        "$HOME/dotfiles/home/.config/mise/config.toml" \
        "$HOME/.config/mise/config.toml" || return 1

    # Install every tool configured in ~/.config/mise/config.toml.
    mise --cd "$HOME" install

    # mise does not create macOS app entries, so link each app bundle from Applications.
    local installs="$HOME/.local/share/mise/installs"
    local rel
    mkdir -p "$HOME/Applications"
    for rel in \
        "github-huacnlee-disktree/latest/Disktree.app" \
        "github-huacnlee-brewman/latest/Brewman.app"; do
        if [[ -d "$installs/$rel" ]]; then
            ln -sfn "$installs/$rel" "$HOME/Applications/${rel##*/}"
        fi
    done

}

# Publish the agent skills, so the AGENTS.md pointer to a skill resolves.
function agents_setup() {

    echo "Agents setup"

    # link-agents.sh publishes into ~/.agents/skills, so ~/.agents must be the
    # repo link first. Otherwise the published skills make ~/.agents a real
    # directory, and the link can no longer replace it.
    link_dotfile "$HOME/dotfiles/home/.agents" "$HOME/.agents" || return 1

    "$HOME/dotfiles/scripts/link-agents.sh" skills

}

function rex_setup() {

    echo "Rex setup"

    # Rex reads one init.lua from its config folder, so the repo file is the source.
    link_dotfile \
        "$HOME/dotfiles/home/.config/rex/init.lua" \
        "$HOME/.config/rex/init.lua" || return 1

    # The panel profiles and the factory policy live in the repo, so their edits stay tracked.
    link_dotfile \
        "$HOME/dotfiles/home/.config/rex-plugins/github/profiles.json" \
        "$HOME/.config/rex-plugins/github/profiles.json" || return 1

    link_dotfile \
        "$HOME/dotfiles/home/.config/rex-plugins/factory/policy.json" \
        "$HOME/.config/rex-plugins/factory/policy.json" || return 1

}

function fish_setup() {

    echo "Fish install"

    local fish_src="$HOME/dotfiles/home/.config/fish"
    local fish_dst="$HOME/.config/fish"

    # Configure Fish
    link_dotfile "$fish_src/conf.d" "$fish_dst/conf.d" || return 1
    link_dotfile "$fish_src/functions" "$fish_dst/functions" || return 1
    link_dotfile "$fish_src/completions" "$fish_dst/completions" || return 1
    link_dotfile "$fish_src/config.fish" "$fish_dst/config.fish" || return 1
    link_dotfile "$HOME/dotfiles/home/.config/starship.toml" "$HOME/.config/starship.toml" || return 1

    # Add Fish to /etc/shells and set it as the default shell when permitted.
    local fish_bin
    fish_bin="$(command -v fish)"
    if ! grep -qxF "$fish_bin" /etc/shells; then
        if is_admin; then
            echo "$fish_bin" | sudo tee -a /etc/shells >/dev/null
        else
            echo "Skipping /etc/shells and chsh (no admin privileges). Ghostty launches Fish via config." >&2
        fi
    fi
    if grep -qxF "$fish_bin" /etc/shells && [[ "${SHELL:-}" != "$fish_bin" ]]; then
        chsh -s "$fish_bin" || echo "Warning: chsh failed. Set your terminal shell to $fish_bin directly." >&2
    fi

}

# Run setup when executed directly instead of sourced.
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    set -euo pipefail
    install_osx_packages
fi
