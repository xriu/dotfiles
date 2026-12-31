---
name: terminal-browser
description: A real browser running inside the terminal. It splits the human's terminal pane automatically, so you can show a website side by side with the conversation, render HTML to visualize something, and drive whatever tab is open — snapshot, click, fill, eval — with the `terminal-browser action` subcommand.
---

`terminal-browser open <url>` puts a browser in a terminal pane. On its own it
takes over the current pane. `--split right` (or `down`, `left`, `up`) opens a
new pane beside the human, which is how you show a page next to the
conversation. A path to a local html file works the same as a url, so writing a
page and opening it is a way to show something you built.

`terminal-browser --headless <url>` runs the same browser without showing it
anywhere. It works in every terminal and without one, and shares the human's
profile, so they are signed in to the same sites. Choose by who needs to see
the page:

- The human should see it: `terminal-browser open <url> --split right`.
- Only you need it, to test, read or fill something in: `--headless`.

The human cannot see a headless browser. Never tell them to look at one. If
they need to see it, or to do something only they can, like signing in or
solving a captcha, run `terminal-browser attach <id> --split right` first.
When they close that pane the browser goes back to headless with its tabs, and
you can carry on. If plain `open` says the terminal is unsupported, use
`--headless` only for work the human does not need to see, and tell them it is
not visible.

`--headless` prints the browser's id. Pass it to every later command
(`terminal-browser action --browser <id> -- snapshot`), so you never act on a
browser the human has open. Run `terminal-browser close <id>` when you are done.
`terminal-browser action close` does not close it, it only disconnects.
Permission prompts are denied while nobody can see the browser.

`terminal-browser ls` shows the browsers and tabs in this terminal tab, with the
tab ids the other commands take.

`terminal-browser action -- <command>` is an agent-browser compatible CLI for a
tab that is already open. It targets this terminal tab's browser and its active
tab unless you select another one.

When you use the terminal-browser action sub command, the user will visually
see in the browser tab an indication that you are acting on the browser tab. This
will automatically hide after a preset duration, where the countdown resets
everytime terminal-browser action is used. But its a much better experience
for the user if after the last time you plan to use terminal-browser action you
run terminal-browser action done, which immediately clears the indication
that you are using the browser tab

Some pages publish WebMCP tools: named actions with a JSON schema that the
page runs itself. agent-browser announces them when a page has them, and
`terminal-browser action -- webmcp list --json` shows the full schemas. Prefer
`terminal-browser action -- webmcp invoke <tool> --params '<json>'` over
snapshot, click and fill when a tool covers what you need; it is faster and
does not break when the layout changes. Tools can carry annotations. Treat
`readOnly: false` as a change to the user's data and `consequential: true` as
something to confirm with the user before invoking.

## Command reference

```
$ terminal-browser help
Usage: terminal-browser [url] [options]
       terminal-browser <command> [args]

  open                 Open the browser in a terminal pane
  attach               Show a headless browser in a terminal pane
  close                Close a browser instance
  ls                   List running browsers and their tabs
  cdp                  Connect your own tools to the browser over the Chrome DevTools Protocol
  setup                Configure terminals and agents so terminal-browser works best
  upgrade              Upgrade to the latest release
  new-tab              Open a tab here, and a browser too if there is none
  clear-browsing-data  Clear recent sites, cookies, site data and cache, like a browser's Clear browsing data
  shutdown             Stop the daemon
  config               Get and set settings and shortcuts
  extensions           Install and manage Chrome extensions
  action               Use the open browser through the agent-browser CLI

terminal-browser <command> --help for one command's options
terminal-browser --version prints the installed version
```

```
$ terminal-browser open --help
Usage: terminal-browser open [url] [options]

Opens the browser in the current pane. Pass --split to open it in a new
split pane instead.

The url can be a normal url, a localhost port, or a path to an html file.

Options:
  --split <direction>   Open in a new pane: right, left, down, up
  --size <fraction>     How much of the space the split takes (0.2 to 0.95)
  --ssh <user@host>     Perform all network requests through a remote server, then
                        proxy the result back to the local terminal-browser instance
  --load-extension <dir>
                        Load an unpacked extension in this browser only, until
                        it closes. Can be repeated
  --allow-clipboard-read
                        Lets websites read from clipboard.
  --transparent         Draw websites with no background colors as transparent pixels
  --headless            Run the browser without displaying its content to the terminal.
                        Automatically closes after 30 minutes of inactivity
  --viewport <w>x<h>    The page size of a --headless browser, in CSS pixels (default 1440x900)

Examples:
  terminal-browser open localhost:3000
  terminal-browser open ./report.html --split right
  terminal-browser open github.com/zenbu-labs --split down --size 0.4
  terminal-browser open --ssh dev@build-box localhost:8080
  terminal-browser open localhost:3000 --load-extension ./my-extension
  terminal-browser --headless localhost:3000
```

```
$ terminal-browser attach --help
Usage: terminal-browser attach [id] [options]

Start displaying a headless browser instance in this terminal pane. If closed,
the browser instance will continue running in the background headlessly

Options:
  --split <direction>   Show it in a new pane: right, left, down, up
  --size <fraction>     How much of the space the split takes (0.2 to 0.95)

Examples:
  terminal-browser attach
  terminal-browser attach 90107-1 --split right
```

```
$ terminal-browser close --help
Usage: terminal-browser close <id>

Close a browser instance

Examples:
  terminal-browser close 90107-1
```

```
$ terminal-browser ls --help
Usage: terminal-browser ls [options]

Lists the browsers running in this terminal tab, each with its tabs. The tab
ids it prints are what --tab takes in terminal-browser action.

Options:
  --all               Every browser, not just this terminal tab
  --json              Machine readable, including pane ids
```

```
$ terminal-browser cdp --help
Usage: terminal-browser cdp [options]

Prints a WebSocket address that Puppeteer, Playwright and other DevTools
Protocol clients can connect to. The address contains a secret and works until
the browser quits, so treat it like a password.

Options:
  --json              Print the WebSocket address and the http address, which
                      serves /json/version and /json/list
  --port <number>     Open a plain debugging port without a secret, for tools that
                      only take a port. Any program on this computer, including
                      browser extensions, can control the browser while it is open.
                      Closes when this command stops

Examples:
  terminal-browser cdp
  terminal-browser cdp --json
  terminal-browser cdp --port 9222
```

```
$ terminal-browser setup --help
Usage: terminal-browser setup

Sets up configuration to make terminal-browser work best, this includes:
- installing agent skills
```

```
$ terminal-browser upgrade --help
Usage: terminal-browser upgrade

Checks this install's release channel and installs the latest version. Does
nothing when already up to date.
```

```
$ terminal-browser new-tab --help
Usage: terminal-browser new-tab [url] [options]

Opens a tab in a browser already open. By default, if there is a single
browser open in the current terminal tab, it will open a tab in that browser.
If there are no browsers, a new browser will be opened with the specified tab
as the initial (if ran from a shell without a TTY, it will open in a split to
the right). If there are multiple browsers, new-tab will error and a
--browser <id> is a required argument (<id> can be found by running
terminal-browser ls)

Options:
  --browser <id>      A browser id from terminal-browser ls

Examples:
  terminal-browser new-tab github.com
  terminal-browser new-tab --browser 90107-1 localhost:3000
```

```
$ terminal-browser clear-browsing-data --help
Usage: terminal-browser clear-browsing-data [options]

Clears recently visited sites, cookies and site data, and cached images and
files, for every site in every terminal-browser window, signing you out. Asks first when run in a
terminal; otherwise needs --yes. Reload open pages to see the change.

Options:
  -y, --yes           Clear without asking
  --history           Only clear recently visited sites
  --cookies           Only clear cookies and site data
  --cache             Only clear cached images and files
  --browser <id>      A browser id from terminal-browser ls

Examples:
  terminal-browser clear-browsing-data
  terminal-browser clear-browsing-data --yes --cookies
```

```
$ terminal-browser shutdown --help
Usage: terminal-browser shutdown

Every browser in a terminal pane shares one browser process as an optimization. To
fully quit terminal-browser operations, you can use this shutdown command. This will
close all open browsers.
```

```
$ terminal-browser config --help
Usage: terminal-browser config <list|get|set|unset|path> [key] [value]

Reads and writes the settings.json and shortcuts.json files.

Settings are addressed by their settings.json key. Shortcuts are addressed as
shortcuts.<command> and take a comma separated list of key chords, or none to
unbind. unset restores the default.

Commands:
  list                 List every setting and shortcut with its current value
  get <key>            Print the value of one key
  set <key> <value>    Set a key
  unset <key>          Restore a key to its default
  path                 Print the paths of the config files

Examples:
  terminal-browser config list
  terminal-browser config get search.engine
  terminal-browser config set telemetry.usage off
  terminal-browser config set updates.check off
  terminal-browser config set shortcuts.tab.new "cmd+t,ctrl+t"
  terminal-browser config set shortcuts.record.toggle none
  terminal-browser config unset render.fps
  terminal-browser config path
```

```
$ terminal-browser extensions --help
Usage: terminal-browser extensions <command> [args]

Works whether or not a browser is open. Changes show up in open browsers right
away. install, import and remove ask first when run in a terminal; otherwise
they need --yes.

Commands:
  list [--json]              Installed extensions and their errors
  install <id|url|file.crx>  Install from the Chrome Web Store or a .crx file
  import                     Add another Chromium browser's extensions
  load <dir>                 Load an unpacked extension (reloads on change)
  remove <id>                Remove an extension
  enable <id>                Turn an extension on
  disable <id>               Turn an extension off
  update [<id>]              Update Chrome Web Store extensions now
  reload [<id>]              Reload unpacked extensions
  pin <id>, unpin <id>       Show or hide the toolbar icon

Options:
  -y, --yes                  Do not ask first

Import options:
  --from <browser>           Browser to import from
  --profile <name>           Profile to import from
  --all                      Every browser and profile

Examples:
  terminal-browser extensions install https://chromewebstore.google.com/detail/json-formatter/bcjindcccaagfpapjjmafapmmgkkhgoa
  terminal-browser extensions import --from chrome
  terminal-browser extensions load ./my-extension
  terminal-browser extensions list --json
  terminal-browser extensions remove <id> --yes
```

```
$ terminal-browser action --help
Usage: terminal-browser action [selectors] -- <command>

An agent-browser compatible CLI for the browser you already have open.
Everything after -- is an agent-browser command. With no selectors it targets
the browser in this terminal tab and that browser's active tab.

Selectors:
  --browser <id>      A browser id from terminal-browser ls
  --tab <id>          A tab id from terminal-browser ls
  --target <id>       A CDP target id
  --follow            Bring the tab to the front before running the command

Examples:
  terminal-browser action -- snapshot
  terminal-browser action -- click @e14
  terminal-browser action -- eval "document.title"
  terminal-browser action --browser 90107-1 --tab 2 -- fill @e3 "hello"
  terminal-browser action done
```
