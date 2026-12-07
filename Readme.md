# Dotfiles

## Installation

```
git clone https://github.com/xriu/dotfiles.git ~/dotfiles
cd ~/dotfiles
./setup.sh
```

## Mise

`./setup.sh` links `home/.config/mise/config.toml` to `~/.config/mise/config.toml` and runs `mise install`.

Rust tools need Rust and cargo-binstall, so that mise can use prebuilt binaries and does not compile:

```
mise use -g rust cargo-binstall
```

A Rust tool from crates.io, for example:

```
mise use -g cargo:deslop-please
```

## Ponytail

`./setup.sh` links `home/.config/ponytail` to `~/.config/ponytail`. The pi extension `@dietrichgebert/ponytail` reads this file at start:

```json
{ "quietStartup": true, "defaultMode": "full" }
```

`quietStartup` stops the start notice. `defaultMode` sets the level for each new session. Use `/ponytail off` for one session, or `/ponytail default off` to change the default.

## Jenv

```
jenv add $(/usr/libexec/java_home)
jenv add /Library/Java/JavaVirtualMachines/temurin-21.jdk/Contents/Home
jenv add /Library/Java/JavaVirtualMachines/temurin-22.jdk/Contents/Home
jenv add /Library/Java/JavaVirtualMachines/temurin-24.jdk/Contents/Home
```

## LM-Build

```
cd ~/.GIS-lm-build
rm -rf local
bin/lm install
```

## Others (no homebrew)

```
curl -fsSL https://teamwork-graph.atlassian.com/cli/install | bash
```

## YT Transcript

```
yt-dlp -x --audio-format wav -o demo "URL"
uvx --from mlx-whisper mlx_whisper demo.wav \
  --model mlx-community/whisper-large-v3-turbo \
  --output-dir tr --output-format all
```

## Hex (Catalan)

The `hex` binary is not on `PATH`. Use the app binary:

```
HEX="/Applications/Hex.app/Contents/MacOS/hex"
$HEX model install whisper_large_v3_turbo
$HEX model use whisper_large_v3_turbo --language ca
```
