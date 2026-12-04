# first-responder

An AI agent skill that acts as the first responder for your oncall Slack channel: it watches for new incident threads, investigates them against your observability stack and your codebase, posts an evidence-backed assessment in the thread, and — when the evidence clears the bar you configure — opens a validated draft fix PR and follows it through review.

It runs inside an agent harness like [Claude Code](https://claude.com/claude-code) or Codex CLI. The skill is the process; your agent supplies the tools (Slack, observability, GitHub, a local checkout).

This is a genericized fork of a skill that has been running against a real production oncall channel for months. The bindings to that company were removed; the process — including the lessons it learned from getting things wrong — was kept.

## What it does

On each cycle, the agent:

1. **Monitors** the oncall channel for new alert and incident threads (default: every ten minutes, indefinitely).
2. **Investigates** each actionable thread: reads the full thread including screenshots and screen recordings, pulls logs and monitor data from your observability platform for the trigger window, and traces the implicated code path in your repo.
3. **Reproduces** the failure before touching code — replaying the failing request, writing a failing test, or standing up a production-shaped environment when the bug lives in the data. Reproduction is treated as a ladder: if an exact repro isn't possible, it steps down in fidelity and says so rather than overclaiming.
4. **Reports** in the thread: one short bridge message in the oncall channel, with the detailed investigation in a companion thread in a separate feed channel so the main channel stays readable.
5. **Fixes**, when the fix policy allows: fresh git worktree, smallest defensible fix, validation against the same repro that justified the diagnosis, draft PR, and follow-through on CI and review until the PR settles.
6. **Learns** when it gets something wrong: corrections trigger an explicit lesson-extraction step that persists to the agent's memory and, when the lesson is about process, back into the skill itself.

### The two-thread protocol

The skill's signature behavior is how it communicates. Automation that narrates every step into the incident thread trains humans to ignore the channel. So:

- **One bridge message per incident** in the oncall thread: a single line with a status, a link to the companion thread, and a `Last updated:` timestamp. As the investigation progresses, this message is *edited in place* — never followed up with more automation chatter.
- **A companion thread** in a dedicated feed channel (e.g. `#feed-oncall-automation`) carries everything else: investigation bullets, theory revisions, repro notes, PR links, CI status. Reading the detail is opt-in.
- **One solution reply** in the oncall thread when — and only when — the root cause is confirmed by evidence and a concrete resolution exists.

Humans in the oncall channel see at most three automation artifacts per incident: the bridge line, its edits, and a definitive solution. Everything else stays out of their way.

### What a run looks like

In `#oncall`, under a PagerDuty/Datadog/Sentry alert thread:

> **First responder:** investigating. Detailed updates in [thread](#). Last updated: 2:47 PM PT.

In the companion thread:

> **First responder:** initial investigation: export job crashes on orgs with >10k rows after yesterday's pagination change.
> - **Alert**: `export-worker` error-rate monitor, fired 14:32 PT.
> - **Observed**: 41 occurrences across 3 orgs since 14:30, all `IndexError` in `export/paginate.py:88`; no occurrences before today's 13:50 deploy.
> - **Likely path**: `paginate_rows()` off-by-one when `total % page_size == 0`, introduced in #4821.
> - **Repro**: exact — failing unit test with a 10,000-row fixture.
> - **Confidence**: high — the test fails on the deployed commit and passes on its parent.
> - **Next**: fix in a fresh worktree, draft PR.

Back in `#oncall`, once the PR is validated:

> **First responder:** root cause + solution: yesterday's pagination change (#4821) drops the final page for orgs whose row count is an exact multiple of the page size, crashing exports. Fix is up in #4830 (draft), validated against the failing test. Full trail in [thread](#).

## Requirements

- **An agent harness** with skill support: Claude Code, Codex CLI, or compatible.
- **Slack access** from the agent — an MCP server or connector that can read channels/threads, post messages, and ideally edit them in place. For screen-recording evidence, also export a bot/user token (with `files:read` scope) as `SLACK_TOKEN` so the agent can download file attachments.
- **Observability access** — whatever your team uses (Datadog, Grafana, Sentry, CloudWatch...), reachable from the agent via MCP server, CLI, or API. This is load-bearing: the skill's two-signal rule won't claim a root cause without a production signal, so without query access you get theories, not diagnoses.
- **GitHub access** — the `gh` CLI authenticated, or a GitHub connector, for draft PR creation.
- **A local checkout** of the repo the agent should investigate and fix — the skill binds to the checkout the agent runs from. Ideally a dedicated checkout parked on the base branch: the skill syncs it before each investigation and treats a checkout sitting on someone's feature branch as a blocker. Git worktree support (any modern git).
- Optional, for video evidence: `ffmpeg`, `yt-dlp`, and a transcription tool such as `whisper`.
- Optional, for data-dependent bugs: some way to stand up a production-shaped environment (database clone, staging snapshot restore) — documented in `CONFIG.md`'s "Your team's environment" section once you have one.

The skill degrades gracefully: if Slack writes are unavailable it drafts the exact reply text instead of posting; if GitHub is unavailable it stops before push and reports the blocker; if the feed channel can't be created it falls back to single-thread mode; if observability is unreachable it says what it tried, continues on thread and code evidence alone, and caps its claims at a labeled theory.

## Install

Clone into your skills directory under the name `first-responder`:

```bash
# Claude Code
git clone https://github.com/blader/first-responder ~/.claude/skills/first-responder

# Codex CLI
git clone https://github.com/blader/first-responder ~/.codex/skills/first-responder
```

## Setup

There is no required setup. The skill derives its bindings from the environment — the repo is the checkout you run the agent from, the base branch is the repo's default branch, timestamps use the system timezone, the Slack workspace comes from the connected Slack tooling — and everything else has a working default: it watches `#oncall`, narrates into `#feed-oncall-automation` (offering to create it if missing), posts as `First responder:`, and starts in `reply-only` mode. If that matches your team's reality, install it and run it.

To change anything, put your team's setup in `CONFIG.md` — never by editing `SKILL.md`, which should stay identical to upstream so updates apply cleanly (`CONFIG.md` is gitignored):

```bash
cd ~/.claude/skills/first-responder
cp CONFIG.example.md CONFIG.md
```

`CONFIG.md` has two parts:

- an **overrides table** for parameter-shaped settings — channels (point `feed_channel` at a dedicated channel, not a busy shared bot channel; the two-thread protocol works because the narration stays out of everyone's way), `fix_policy`, `automation_marker`, `repo_docs`, plus a pin for any derived value that resolves wrong (e.g. `base_branch` when `origin/HEAD` lies). Channel ids auto-resolve by name and get cached here.
- three **prose sections** for process-shaped knowledge, written in your own words:
  - **"Your team's observability stack"** — where production evidence lives and how the agent reaches it: platforms, query tools (MCP server, CLI, API), naming conventions, useful indexes/labels/saved views, internal guide links. This is the one piece with no useful generic default. Left untouched, the agent self-discovers what it can reach, verifies it with a real query, and offers to document its findings here — but filling it in deliberately is the highest-leverage setup you can do.
  - **"Your team's environment"** — how to get a production-shaped view for data-dependent bugs: commands or runbook, access requirements, provisioning time, data-handling rules, teardown. Not a single-command slot — describe the real process. If you have no such tooling, leave it; data-dependent failures then carry an explicit, stated fidelity gap.
  - **"Your team's post-PR process"** — labels, reviewer groups, merge-queue rules, or your own automation to run on the PR branch, layered onto the built-in follow-through (PR description, CI to green, review responses to closure).

The easiest way to fill it in: let the agent interview you. Open your agent and say:

> Read the first-responder skill's README and SKILL.md, then interview me for anything that should differ from the defaults — and for the three team sections — and write my answers into CONFIG.md.

The agent can look up channel ids, detect your default branch, and confirm which observability tools it can actually reach, so this is faster and less error-prone than editing by hand. It also maintains `CONFIG.md` as it runs: caching resolved ids, recording overrides you give it mid-run, and documenting observability access it discovered.

### Trust ramp

`fix_policy` is the dial that controls how much the automation does without you:

1. **`reply-only`** (the shipped default) — the agent investigates and posts findings, never touches code. Run here first. You're evaluating: are the investigations accurate? Is the Slack etiquette right? Do your teammates find the bridge/companion split useful?
2. **`confident-only`** — the agent opens draft PRs only for bounded, reproduced, medium-or-better-confidence bugs in the monitored repo. Everything else stops at the investigation reply with an explicit reason.
3. **`always`** — every actionable incident gets a fix attempt, with uncertainty carried in the PR text rather than used as a reason to stop. This is the high-trust end; it works best once the team treats draft PRs from the agent as cheap and disposable.

PRs are always created as **drafts** regardless of policy. A human decides what ships.

## Running it

Start your agent inside the repo you want monitored — the skill binds to the current checkout. Then invoke it:

- **Continuous monitoring** (the default): "Use first-responder to watch oncall." It polls every ten minutes until told to stop. Use whatever recurring mechanism your harness offers (scheduled wake-ups, a loop command, cron, or a supervised background session); the on-disk registry (`~/.first-responder/companion_threads.json`) keeps ticket state durable across restarts, so a killed session resumes without double-posting.
- **One thread**: paste a Slack thread URL — "Use first-responder on this thread: \<url\>."
- **Backlog sweep**: "Use first-responder to sweep the latest unhandled oncall threads."

## Updating

```bash
cd ~/.claude/skills/first-responder && git pull
```

Your `CONFIG.md` is untracked, so updates never touch your team's setup.

## Customization

Team setup belongs in `CONFIG.md` (see Setup). Editing `SKILL.md` or `references/` changes the process itself — that's a deliberate fork, and future `git pull` updates will conflict with it. Places teams commonly fork:

- **Reply templates and tone** — `references/investigation-checklist.md` holds the exact message formats and wording rules. Adjust to your team's voice; keep the structure (status line, evidence bullets, confidence label, next action).
- **Actionability criteria** — the "Identify actionable new threads" step says which thread types matter. Tune it if your channel mixes alerts with chatter, or if certain alert sources should be ignored.
- **Investigation depth** — the investigation workflow's required questions are a floor, not a ceiling. Add org-specific questions ("which tenant tier?", "is this in the EU region?") where your incidents demand them.
- **Branch naming** — `scripts/create_incident_worktree.py --branch-prefix` controls the branch prefix (default `first-responder`, producing branches like `first-responder/<slug>`).
- **Poll interval** — ten minutes is the default; say a different interval when invoking ("watch oncall, poll every 3 minutes").
- **Multiple repos** — the skill binds one oncall channel to the checkout the agent runs from. To cover more repos, run an agent per checkout; if each needs different channels or policies, install additional copies under different names (`first-responder-api`, `first-responder-web`) with their own `CONFIG.md` files.

Things you should **not** remove, learned the hard way:

- **The repro-before-edit rule.** A persuasive code read that skips reproduction is the single most common source of wrong fixes; tests can encode the same wrong assumption as the code they validate.
- **The two-signal rule for root causes** (one production signal plus one code/config signal). Either alone produces confident, wrong diagnoses.
- **Edit-in-place for the bridge message.** The first time the bot posts five updates to an incident thread is the last time anyone reads it.
- **The learning-extraction workflow.** It's what makes month three of running this meaningfully better than month one.
- **The naming-people rule** (`references/investigation-checklist.md`). Resolve Slack user IDs and GitHub actors from APIs before naming anyone in a durable artifact; inferred names are wrong often enough to erode trust in everything else the automation writes.

## Repo layout

```
SKILL.md                              # the skill: fixed workflow + documented defaults
CONFIG.example.md                     # template for the gitignored CONFIG.md — your team's setup
references/
  investigation-checklist.md          # reply templates, wording rules, fix-path criteria
scripts/
  parse_slack_thread_url.py           # Slack thread URL -> channel id + message ts
  slack_permalink.py                  # build canonical archive permalinks
  companion_thread_registry.py        # durable per-ticket lifecycle state (JSON)
  create_incident_worktree.py         # fresh fix worktree from the base branch
examples/
  acme-corp-config.md                 # an example CONFIG.md
agents/
  openai.yaml                         # Codex agent interface metadata
```

## Safety notes

- The agent posts to Slack and opens PRs in your name (or its bot's name). Start in `reply-only` mode and in a low-traffic channel until you trust it.
- The automation marker exists so humans never mistake the bot for a person. Keep it prominent.
- If you use a production-shaped reproduction environment, the data in it is production data: the skill instructs the agent never to paste customer data into Slack, PRs, or commits, but your clone tooling and access controls are your responsibility.
- Everything the agent posts is visible to your whole workspace. Review the reply templates before the first live run.

## License

MIT
