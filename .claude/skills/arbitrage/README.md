# Arbitrage

A skill for Claude Code that exploits the price gap between your premium model and your idle codex quota.

Frontier-model tokens are expensive, and most of them get spent typing code — the one part of the job a cheaper agent already does fine. Meanwhile your codex subscription sits there barely touched. This skill makes the expensive model act like it knows that: it keeps the judgment work (planning, specs, architecture, visual validation, diff review) and dispatches every line of implementation to codex running in the background.

Token arbitrage for agentic coding.

## Install

**Claude Code**

```bash
git clone https://github.com/blader/arbitrage.git ~/.claude/skills/arbitrage
```

**Codex**

```bash
git clone https://github.com/blader/arbitrage.git ~/.codex/skills/arbitrage
```

Requires the codex CLI (`codex exec`) on your PATH.

## How it works

1. Before any code gets written, the agent writes a spec: objective, constraints, acceptance criteria (the exact test command that must pass), and what not to touch. For frontend work the spec carries the design intent.
2. It dispatches implementation to codex in the background and keeps planning or validating in parallel instead of sitting and waiting.
3. The diff comes back. The agent reviews it, commits, and opens PRs from the main session. codex never touches git.
4. Frontend gets a visual validation loop: codex types the UI, the premium model runs the app, screenshots it, judges it against the design intent, and re-dispatches with concrete feedback until it looks right.

## The escape hatch

The skill forbids predicting that codex will fail ("this is too hard for it"). Struggle has to be observed. But two strikes and it's over: if a re-dispatch with corrective feedback still misses the acceptance criteria, the premium model writes the code itself and salvages what it can from codex's diff.

## License

MIT
