# Ant_test

This repo has the full [ECC](https://github.com/affaan-m/ECC) setup for Claude Code (v2.2.3, `full` profile), installed at project scope in `.claude/`.

| Path | Contents |
|---|---|
| `.claude/agents/` | 72 subagents (architect, code-reviewer, security-reviewer, tdd-guide, language reviewers, and more) |
| `.claude/skills/` | 328 skills |
| `.claude/commands/` | 99 slash commands |
| `.claude/rules/ecc/` | Rule packs: common and every language/framework |
| `.claude/hooks/`, `.claude/scripts/` | Hook runtime (enabled through `.claude/settings.json`) |
| `.claude/mcp-configs/` | Reference MCP server configs (not active until you copy one into `.mcp.json`) |

## Hooks

The hooks are on. On each session they can auto-format files, block or rewrite tool calls (for example the "Fact-Forcing Gate" before your first Bash command), save session notes, and send transcript-derived text to an external LLM. Hook commands find their files through `$CLAUDE_PROJECT_DIR`, so the repo works wherever it is cloned. Requires Node.js 18+ and Python 3.

To turn the hooks off, delete the `hooks` block in `.claude/settings.json`.

## Updating

```bash
git clone https://github.com/affaan-m/ECC.git /tmp/ECC && cd /tmp/ECC && npm install --ignore-scripts
cd /path/to/Ant_test && node /tmp/ECC/scripts/install-apply.js --target claude-project --profile full --enable-hooks
```

The reinstall writes absolute paths back into `.claude/settings.json`. To keep the setup portable, replace them with `$CLAUDE_PROJECT_DIR` again before committing.
