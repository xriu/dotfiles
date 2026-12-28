local home = os.getenv("HOME") or ""
local rexPlugins = home .. "/Personal/rex-plugins"

-- rex-resume: bring `pi` back after a Rex restart (https://github.com/earendil-works/pi/blob/v1.7.0/packages/coding-agent/docs/terminal-setup.md#program-resume)
rex.set("resume.trust.pi_plain", { command = { "pi", "--session", rex.match.uuid } })

-- rex-github: the PR and issue panel (https://github.com/luongnv89/rex-extensions/tree/main/github)
dofile(rexPlugins .. "/extensions/github/rex-github.lua")
rex.bind("cmd+shift+g", "github_panel")

-- rex-sandbox: the sandbox VM panel
dofile(rexPlugins .. "/extensions/sandbox/rex-sandbox.lua")
rex.bind("cmd+shift+s", "sandbox_panel")

-- rex-worktrees: switch to or create git worktree tabs with wt
dofile(rexPlugins .. "/extensions/worktrees/rex-worktrees.lua")
rex.bind("cmd+shift+b", "worktree_switch")

-- rex-jira: Jira assigned issues panel
dofile(rexPlugins .. "/extensions/jira/rex-jira.lua")
rex.bind("cmd+shift+j", "jira_panel")

-- rex-factory: the factory control tower, in a side pane of Rex
dofile(rexPlugins .. "/extensions/factory/rex-factory.lua")
rex.bind("cmd+shift+f", "factory_panel")

-- rex-annotate: annotate terminal output and send notes to an agent
dofile(rexPlugins .. "/extensions/annotate/rex-annotate.lua")

-- rex-schedules: the schedule jobs panel
dofile(rexPlugins .. "/extensions/schedules/rex-schedules.lua")
rex.bind("cmd+shift+e", "schedules_panel")
