# Keep agent history for 6 months

Do once per machine. Agents delete old sessions by default, and deleted sessions can't be recovered.

| Agent | File | Default | Set |
| ----- | ---- | ------- | --- |
| Claude Code | `~/.claude/settings.json` | 30 days | `"cleanupPeriodDays": 180` |
| Gemini CLI | `~/.gemini/settings.json` | 30 days | `"general": { "sessionRetention": { "enabled": true, "maxAge": "180d" } }` |
| Codex | `~/.codex/config.toml` | No documented auto-delete of sessions | Nothing, but check `history.persistence` isn't `"none"` |

- Merge the key into the existing file, don't replace the file.
- Gemini: a `maxCount` also deletes sessions. Remove it or raise it.
- Check disk space first: `du -sh ~/.claude/projects ~/.codex/sessions ~/.gemini/tmp`. Six months can take about 6x what one month does.
- Transcripts can hold secrets from tool output. Keeping them longer keeps those longer too.

Docs: [Claude Code](https://code.claude.com/docs/en/claude-directory) · [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/session-management.md) · [Codex](https://learn.chatgpt.com/docs/config-file/config-reference)

## Or paste this

> Set every coding agent on this machine to keep session history for at least 180 days. Show me the current value, the new value and the disk space used now for each one before you edit. Merge into the existing config files and change nothing else.
