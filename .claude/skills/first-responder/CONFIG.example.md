# First Responder — Team Configuration

Copy this file to `CONFIG.md` in the same directory:

```bash
cp CONFIG.example.md CONFIG.md
```

Then edit the copy. `CONFIG.md` is gitignored, so your team's setup survives skill
updates (`git pull`) without conflicts — never put team setup in `SKILL.md` or the
other tracked files. Everything here is optional: a missing `CONFIG.md`, an
unchanged value, or an untouched section all mean "use the defaults" described in
`SKILL.md`'s Configuration section.

The agent may also write to this file itself — caching resolved channel ids,
recording overrides you give it, or documenting observability access it discovered —
so expect it to evolve.

## Overrides

Values below ship as the defaults; edit any that differ for your team. The repo,
base branch, timezone, and Slack workspace are derived from the environment at run
time — add a row (e.g. `base_branch`) only if a derived value resolves wrong.

| Key | Value |
|---|---|
| `oncall_channel` | `#oncall` |
| `oncall_channel_id` | auto-resolve |
| `feed_channel` | `#feed-oncall-automation` |
| `feed_channel_id` | auto-resolve |
| `repo_docs` | `CLAUDE.md`, `AGENTS.md` |
| `fix_policy` | `reply-only` |
| `automation_marker` | `First responder:` |

## Your team's observability stack

> Replace this note with where production evidence lives and how the agent reaches
> it: the platforms (logs, metrics, traces, error tracking), the tools to query them
> (MCP server, CLI, API), service and environment naming conventions, the indexes,
> labels, or saved views worth knowing, and links to internal querying guides.
> Until then, the agent self-discovers what it can reach and offers to document its
> findings here.

## Your team's environment

> Replace this note with how to get a production-shaped view for data-dependent
> bugs: the commands or runbook, access requirements, provisioning time, what data
> it contains, sharing rules, and teardown. It does not have to be a single command —
> describe the real process. If your team has no such tooling, leave this note in
> place; the agent then treats data-dependent failures as carrying an explicit
> fidelity gap.

## Your team's post-PR process

> Replace this note with your team's post-PR conventions or automation: labels to
> apply, reviewers or groups to request, merge-queue rules, demo or evidence
> requirements, or your own cleanup/review automation to run on the PR branch. Until
> then, the skill's built-in follow-through (PR description, CI to green, review
> responses to closure) is the whole process.
