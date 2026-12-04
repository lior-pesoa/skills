# Agency: the always-on rules

A skill only loads when it's triggered, but these rules should apply to every task. There are two ways to get them:

- **Install the plugin.** Its session-start hook loads [`hooks/rules.md`](hooks/rules.md) into every session. Nothing else to set up.
- **Paste them yourself.** Copy `hooks/rules.md` into your `CLAUDE.md` or `AGENTS.md`. This works in any agent, not just Claude Code.

Use `/agency` when you or the agent are stuck, and `/agency review` for a debrief.
