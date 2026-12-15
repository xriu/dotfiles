local home = os.getenv("HOME") or ""

-- rex-resume: bring `pi` back after a Rex restart (https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/terminal-setup.md#program-resume)
rex.set("resume.trust.pi_plain", { command = { "pi", "--session", rex.match.uuid } })

-- rex-github: the PR and issue panel (https://github.com/luongnv89/rex-extensions/tree/main/github)
dofile(home .. "/Personal/rex-plugins/extensions/github/rex-github.lua")
rex.bind("cmd+shift+g", "github_panel")
-- rex-github-always: a panel in every new tab of a checkout
dofile(home .. "/Personal/rex-plugins/extensions/github/rex-github-always.lua")

-- rex-sandbox: the sandbox VM panel
dofile(home .. "/Personal/rex-plugins/extensions/sandbox/rex-sandbox.lua")
rex.bind("cmd+shift+s", "sandbox_panel")

-- rex-worktrees: switch to or create git worktree tabs with wt
dofile(home .. "/Personal/rex-plugins/extensions/worktrees/rex-worktrees.lua")
rex.bind("cmd+shift+b", "worktree_switch")

-- rex-jira: Jira assigned issues panel
dofile(home .. "/Personal/rex-plugins/extensions/jira/rex-jira.lua")
rex.bind("cmd+shift+j", "jira_panel")

-- rex-factory: the factory control tower, in a side pane of Rex
dofile(home .. "/Personal/rex-plugins/extensions/factory/rex-factory.lua")
rex.bind("cmd+shift+f", "factory_panel")

-- rex-annotate: annotate terminal output and send notes to an agent
dofile(home .. "/Personal/rex-plugins/extensions/annotate/rex-annotate.lua")

-- rex-schedules: the schedule jobs panel
dofile("/Users/xavier.riu/Personal/rex-plugins/extensions/schedules/rex-schedules.lua")
rex.bind("cmd+shift+e", "schedules_panel")
