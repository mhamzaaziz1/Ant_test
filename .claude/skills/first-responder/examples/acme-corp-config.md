# Example: Acme Corp's CONFIG.md

What `CONFIG.md` looks like for a fictional company after a few weeks of use. Acme
runs a Python monolith, uses Datadog, merges to `develop`, and has a nightly-snapshot
script for production-shaped debugging.

Notice what is *not* here: no repo path (the agent runs from the checkout), no
timezone (system local time), and no `base_branch` override — `develop` is the
repo's default branch, so auto-detection got it. Acme's oncall channel is literally
`#oncall` and they let the agent create `#feed-oncall-automation`, so both names
ride the defaults too; the channel ids below were cached by the agent after its
first lookup.

Everything between the rules is the example file.

---

## Overrides

| Key | Value |
|---|---|
| `oncall_channel` | `#oncall` |
| `oncall_channel_id` | `C0ACME0NC411` |
| `feed_channel` | `#feed-oncall-automation` |
| `feed_channel_id` | `C0ACMEF33D01` |
| `repo_docs` | `CLAUDE.md`, `docs/agents/README.md` |
| `fix_policy` | `confident-only` |
| `automation_marker` | `🤖 First responder:` |

## Your team's observability stack

Production evidence lives in Datadog, reachable through the Datadog MCP server
already connected in the harness. Services are named `acme-<system>-<component>`
(e.g. `acme-checkout-api`); environments are `prod` and `staging`. Request logs are
in the `main` index. The two saved views the team actually uses during incidents are
`oncall-http-errors` and `oncall-worker-failures`. Querying conventions:
`docs/agents/datadog-conventions.md`.

## Your team's environment

`make snapshot-restore-dev` restores last night's anonymized production snapshot
into the local dev database (~8 minutes; requires the `db-restore` IAM role). Tear
down with `make snapshot-drop-dev`. The data is anonymized but production-shaped —
treat scale and structure as real, and never paste rows into Slack or PRs.

## Your team's post-PR process

The default steps apply. Additionally: label the PR `incident-fix`, link the
PagerDuty incident in the description, and request review from
`@acme/oncall-secondary`.

---

Notes on choices Acme made:

- They let the agent create `#feed-oncall-automation` rather than pointing
  `feed_channel` at the existing `#eng-bots`, so companion threads aren't
  interleaved with deploy notifications.
- They ran the shipped `reply-only` default for two weeks, reviewed every
  investigation the bot posted, then overrode `fix_policy` to `confident-only`
  once the diagnoses held up.
- Their `docs/agents/datadog-conventions.md` is three paragraphs: how services are
  named, which index has request logs, and the two saved views the team actually
  uses during incidents. Pointing the observability section at that one file
  noticeably improved investigation quality.
- The observability section started life as the agent's own self-discovery notes —
  it found the Datadog MCP server, ran a query against `acme-checkout-api`, and
  offered to write down what it learned. Acme edited the result rather than
  writing it from scratch.
