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

## Third-party skill packs

These sit next to ECC in `.claude/skills/` (567 skills in total).

**[Jakeschincariol](https://github.com/Jakeschincariol): 206 skills from 22 repos.** Instagram, LinkedIn, X and YouTube agents; trading (`trader-*`, `day-trader-*`); founder, seed, whale and closer sales packs; job hunting (`hunter-*`); app cloning (`replica-*`); PS2 porting (`console-*`); Pokémon cards (`card-*`); video production (`hyperframes-*`, `media-*`); arena, duel, promptmaster, master-skills; and the `claude-illegal-codes` and `unhinged-claude-skills` modes.
- Renamed: the 11 `day-trader-skill` skills are now `day-trader-*` so they don't clash with `trader-skill`'s `trader-*`. References inside the pack were rewritten. `whale-skill/follow-up` is now `whale-follow-up` so it doesn't clash with closer's `follow-up`.
- Influencer-Clone's skill installs as `transcribe`.
- Skipped: `chatgpt-youtube-agent-skill` (ChatGPT duplicates of `youtube-agent-skill`), `muesli` (a macOS app), and two empty repos.

**[blader](https://github.com/blader): 16 skills.** humanizer, napkin, taskmaster, schematic, theorist, arbitrage, baton, adversarial-execution, razor, cto-review, first-responder, cartographer, turborazor, clean-pr, turboreview, smoke-test.
- Not skills, so not installed: MiraViewer, Project-Euler, ream, warp-autocontinue.
- **taskmaster's Stop hook is not wired in.** It blocks every session from ending until the agent prints `TASKMASTER_DONE::<session_id>`, with no limit by default. Its `install.sh` writes to `~/.claude`. Run it yourself if you want that behaviour.

**[Sellbird](https://github.com/ethanplusai/sellbird): 17 skills (`sellbird-*`).** Sellbird is an outreach app, not a skill pack. Its `skills/*.md` sales playbooks were converted into Claude skills: cold email frameworks, signal-based personalization, lead qualification, objection handling, offer strategy, prospecting, LinkedIn outreach, selling to startups, and five social-post playbooks. The text is unchanged apart from a header. License: AGPL-3.0, with a copy in `.claude/vendor/sellbird/`.
- `sellbird-posting-to-social` and `sellbird-brand-mentions` call the app's MCP tools, so they only work with the app connected.
- The app itself (prospect discovery, email verification, sending from your mailbox, reply handling) is not installed here. It needs Python 3.11+, a sending mailbox and an email verifier, and runs on your own machine. To connect it to Claude: `git clone https://github.com/ethanplusai/sellbird && cd sellbird && pip install -e . && sellbird connect`. Nothing sends until you approve it in its dashboard.

Some packs ship Python or Node helper scripts that fetch public data (SEC EDGAR, Yahoo Finance, TCGdex and others). Trading and purchasing skills say they never place an order without your explicit yes.

## Hooks

The hooks are on. On each session they can auto-format files, block or rewrite tool calls (for example the "Fact-Forcing Gate" before your first Bash command), save session notes, and send transcript-derived text to an external LLM. Hook commands find their files through `$CLAUDE_PROJECT_DIR`, so the repo works wherever it is cloned. Requires Node.js 18+ and Python 3.

To turn the hooks off, delete the `hooks` block in `.claude/settings.json`.

## Updating

```bash
git clone https://github.com/affaan-m/ECC.git /tmp/ECC && cd /tmp/ECC && npm install --ignore-scripts
cd /path/to/Ant_test && node /tmp/ECC/scripts/install-apply.js --target claude-project --profile full --enable-hooks
```

The reinstall writes absolute paths back into `.claude/settings.json`. To keep the setup portable, replace them with `$CLAUDE_PROJECT_DIR` again before committing.
