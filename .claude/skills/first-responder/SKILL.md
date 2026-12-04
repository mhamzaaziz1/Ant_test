---
name: first-responder
description: "Use when asked to watch an oncall Slack channel, triage a new incident or alert thread, post first-pass investigation findings, or drive a validated fix PR from an incident report. Defaults to a continuous monitoring loop over the team's oncall channel (default #oncall) until explicitly told to stop."
---

# First Responder

## Overview

Use this skill to run a full oncall first-response loop against your team's incident channel. Default behavior is continuous monitoring of the oncall channel (default `#oncall`) with a ten-minute poll interval unless the user gives a different interval, a specific thread, a narrower sweep, or explicitly tells you to stop. Detect new incident threads, investigate them quickly but rigorously, build the highest-fidelity reproduction you can before editing, reply in-thread with an evidence-backed initial assessment, and — when the active fix policy allows — proceed into the code-fix and draft-PR path.

Read [references/investigation-checklist.md](references/investigation-checklist.md) before posting the Slack reply or starting the fix branch.

## Configuration

The skill is zero-config by default: every binding either comes from the environment at run time or has a working default. Run it from a checkout of the repo you want monitored, with Slack connected, and it runs.

Team-specific setup lives in **`CONFIG.md`** in this skill's directory — created from `CONFIG.example.md` and gitignored, so updating the skill (`git pull`) never conflicts with a team's setup. **Never edit this `SKILL.md` (or the other tracked files) for team setup**; this file should stay identical to upstream. If `CONFIG.md` does not exist, run on pure defaults. Cache resolved channel ids in `CONFIG.md` directly; for anything else worth remembering — an override the user gives you, observability knowledge you discover — offer to write it into `CONFIG.md`. Either way, create the file from `CONFIG.example.md` first if needed.

**Derived from the environment at run time (no setting exists for these):**

- **The repo** — the current checkout (`git rev-parse --show-toplevel`). Run the agent from the repo it should investigate and fix.
- **The base branch** — the repo's default branch (from `origin/HEAD`). Worktrees branch from it and PRs target it.
- **The timezone** — the system's local timezone. All `Last updated:` stamps use it.
- **The Slack workspace** — from the connected Slack runtime (team info, or the domain of any message permalink). Used to build permalinks.

If a derived value resolves wrong for this team — say `origin/HEAD` points at the wrong branch — ask the user once for the correct value, then offer to record it as an override in `CONFIG.md`.

**Defaults (override in `CONFIG.md`, never by editing this table):**

| Key | Default | Notes |
|---|---|---|
| `oncall_channel` | `#oncall` | The channel to monitor. |
| `oncall_channel_id` | auto-resolve | Resolved from `oncall_channel` by Slack channel search on first use. After resolving, cache the id in `CONFIG.md` so future runs skip the lookup. |
| `feed_channel` | `#feed-oncall-automation` | Companion channel for detailed automation updates. If it does not exist, ask the user once whether to create it; if it stays unavailable, use single-thread fallback mode. Set to `none` to disable deliberately. |
| `feed_channel_id` | auto-resolve | Same caching rule as `oncall_channel_id`. |
| `repo_docs` | `CLAUDE.md`, `AGENTS.md` | Repo docs to read before investigating, plus any agent-docs index they point to. Read the ones that exist; skip missing files silently. |
| `fix_policy` | `reply-only` | `always` \| `confident-only` \| `reply-only`. Graduate per the README's trust ramp. See "Fix And PR Decision". |
| `automation_marker` | `First responder:` | Opening-line marker on every automation message so nobody mistakes it for a human. |

If a default fails to resolve at run time — the oncall channel name does not exist in this workspace, the repo has no remote — ask the user once for the right value, then offer to record it in `CONFIG.md`.

Three further pieces of org knowledge are processes, not parameters, so they live as prose sections of `CONFIG.md` rather than override keys:

- **"Your team's observability stack"** — the one with no useful generic default; investigation quality depends on it. When absent, the first run self-discovers (see "Observability").
- **"Your team's environment"** — optional; see "Production-Shaped Reproduction".
- **"Your team's post-PR process"** — optional; see "Post-PR Follow-Through".

The reply templates in [references/investigation-checklist.md](references/investigation-checklist.md) use `First responder:` as the marker; substitute the `automation_marker` override everywhere it appears if `CONFIG.md` sets one.

## Non-negotiables

- Treat the Slack thread as an index into evidence, not as the evidence itself.
- For every actionable oncall ticket — unless `feed_channel` is set to `none` — create or reuse one companion automation thread in the feed channel (default `#feed-oncall-automation`) and keep substantive automation updates there.
- Treat every ticket with a companion-thread registry entry and `ticket_open=true` as an open tracked object that must be revisited on every monitor poll, even if no new oncall parent or Slack reply appears.
- Treat new human or bot replies inside open companion feed threads as monitored state changes, not just background context.
- In the original oncall thread, create at most one automation bridge message per ticket unless a human explicitly asks for another on-thread update — with one exception: once the investigation reaches a definitive solution, post exactly one solution reply in the main oncall thread (see "Definitive Solution Reply").
- The oncall bridge message must link to the companion feed thread exactly once so detailed reading is opt-in.
- After the bridge message exists, update that same oncall message in place with new summary state instead of posting new automation messages in the main oncall thread.
- Every bridge-message edit must include a `Last updated:` timestamp in the local timezone, with the timezone abbreviation included so readers elsewhere are not misled.
- After the bridge message exists, post all later detailed automation updates, PR links, repro notes, and pipeline status to the companion thread instead of the main oncall thread.
- Post proactive companion-thread updates whenever PR state, CI state, repro state, or the current theory materially changes. Do not wait for a new oncall reply to narrate those changes.
- If the runtime cannot edit Slack messages in place, do not post extra automation replies into the oncall channel as a workaround. Keep the original bridge message as-is, continue detailed updates in the companion thread, and report the bridge-edit blocker explicitly.
- Use exact dates and times in Slack replies and final summaries when the issue is time-sensitive.
- Do not claim a root cause without at least one production signal plus one code or config signal.
- For plausible repo bugs, attempt a concrete reproduction before editing. Do not let a persuasive code read substitute for a missing repro when a repro is still practical to build.
- Prefer the highest-fidelity reproduction available: exact request replay, failing automated test, minimal script or harness, or a tightly specified manual flow with captured logs and outputs.
- When the failure is data-shaped — tied to a specific org or customer, production data scale, or real schema state that seed data cannot mimic — reach for a production-shaped reproduction (see "Production-Shaped Reproduction") instead of settling for a lower-fidelity repro.
- Treat reproduction as a ladder, not a binary. If exact reproduction is not possible, keep stepping down in fidelity until you have the best defensible local signal and state the remaining gap explicitly.
- Before investigating any newly detected actionable oncall issue, first sync the current worktree from the remote base branch (the repo's default branch unless overridden) so code reads and any follow-on fix branch start from fresh repo state.
- Do not open a PR for infra noise, unverified hunches, cross-repo fixes, or issues that need product direction first.
- Never edit the operator's current checkout for the fix path. Create a separate worktree first.
- A fix is not validated until it is tested against the same reproduction artifact used to justify the diagnosis, with a clear before-and-after result.
- If you create a PR, the fix path is incomplete until the post-PR follow-through (see "Post-PR Follow-Through", including any team-specific process documented there) has actually been carried out on that exact PR branch.
- Do not treat local validation, ad hoc cleanup, or a passing initial check as a substitute for the post-PR follow-through.
- After PR creation, the only valid path is: complete the post-PR follow-through -> post the follow-up Slack reply -> continue monitoring. Do not stop earlier unless the user explicitly tells you to skip that path.
- If Slack write tools are unavailable in the runtime, produce the exact thread reply text and say that the post could not be sent automatically.
- If the observability platform is unreachable, say exactly what access was attempted, continue with thread and code evidence only, and label the missing production signal explicitly — the two-signal rule above still applies, so an unreachable platform caps you at a theory, not a root-cause claim.
- If the feed channel or companion-thread creation fails, say so explicitly and fall back to the single-thread behavior instead of dropping updates entirely.
- If GitHub publish tools or `gh` auth are unavailable, stop before push/PR creation and report the blocker clearly.
- When a diagnosis or fix is corrected, refuted, or superseded — by a human, by new evidence, or by a better fix — run the "Learning Extraction When You Get It Wrong" workflow before moving on. A correction must produce durable memory entries, not just thread edits.

## Learning Extraction When You Get It Wrong

Treat any of these as a correction event:

- A human says the fix or diagnosis is wrong, or supersedes it with a different root cause or remediation.
- New production evidence overturns a theory already posted to Slack, or invalidates the reproduction the diagnosis rested on.
- The automation's PR is demoted, closed, or replaced in favor of a different fix.
- A validation artifact turns out to have encoded the same wrong assumption as the code it validated.

On every correction event, do all of the following:

1. **Extract the lesson, not just the fact.** Write down what conclusion was wrong, *why the reasoning produced it* (the question that was never asked, the affordance never checked, the assumption never tested), and the generalized rule that would have prevented it. "The fix was X not Y" is a fact; "reproducing a misconfiguration is not the same as reproducing a bug — ask why the intended mechanism didn't work" is a lesson.
2. **Persist each lesson to durable agent memory** using the runtime's memory system, so future sessions recall it before making the same class of mistake. Include: what went wrong, why, and how to apply the rule next time. Update existing memory entries instead of duplicating them.
3. **Correct the record in ticket state** per the existing rules: companion-thread correction post, registry notes update, PR demotion or deferral comment as applicable.
4. **Audit this skill.** If the lesson is about the oncall process itself rather than project specifics, update this skill (or its references) so the process improves.
5. **Report it.** The next run report must include a short "what was wrong and what was learned" note instead of silently absorbing the correction.

Lesson shapes that recur and are always worth saving: solving a symptom at the wrong layer when the product already has a configuration affordance for it; mistaking an exact repro of a misconfigured state for an exact repro of a defect; tests that pass because they encode the author's own wrong assumption; guards keyed on flags or modes when the truth is initialization state.

## Entry Modes

Use one of these modes based on the request. If the user invokes the skill without specifying a thread, sweep limit, or stop condition, default to **Continuous monitor** on the oncall channel.

1. **Single-thread mode**
   - Use when the user gives a Slack thread URL or asks about one specific thread.
   - Parse the URL with `scripts/parse_slack_thread_url.py` if needed.
2. **Backlog sweep**
   - Use when the user asks for the newest unhandled oncall threads.
   - Read the oncall channel newest-first and process the most recent actionable parents first.
3. **Continuous monitor**
   - Use when the user explicitly asks to monitor the oncall channel, or when the skill is invoked without a narrower scope.
   - Default poll frequency is once every ten minutes. Continue indefinitely until the user explicitly tells you to stop.
   - Drive the loop with whatever recurring mechanism the harness provides (scheduled wake-ups, a loop command, cron). The companion-thread registry is the durable state that makes restarts safe.

## Monitoring Workflow

1. Establish scope.
   - If given a thread URL, parse it and investigate that exact thread.
   - Otherwise read the oncall channel with newest-first ordering and identify candidate parent messages.
2. Identify actionable new threads.
   - Prefer monitoring-alert, incident, and error-report parents with replies or obvious investigation needs.
   - Skip threads that already contain an investigation reply from the current Slack-connected user, unless the user asked for a refresh.
3. Before investigating each newly actionable thread, sync the current worktree from the remote base branch.
   - Run from the current worktree before reading code or creating a fix worktree.
   - Prefer `git pull --ff-only origin <base_branch>` when the current checkout is already on the base branch.
   - If the current checkout is not on the base branch, or the pull cannot fast-forward cleanly, stop and report the sync blocker instead of continuing from stale code.
4. For continuous monitoring, maintain an in-memory handled set keyed by parent `message_ts`.
   - Keep the handled set updated whenever a new actionable thread appears or you post a new initial investigation reply so already-processed parents are not re-triaged on the next poll.
5. Maintain a companion-thread mapping keyed by the oncall parent `message_ts`.
   - Prefer using `scripts/companion_thread_registry.py` so the oncall thread and the companion feed thread stay linked across restarts.
   - Create the companion thread before posting substantive automation updates whenever practical.
   - Use the same registry entry as the durable open-ticket lifecycle record: stage, PR metadata, head SHA, whether a follow-up is still owed, and the latest material state hash.
6. Revisit open tickets on every poll, not just new parents.
   - Load registry entries with `ticket_open=true` and inspect whether any of them now owe a proactive companion-thread update.
   - Also inspect the companion feed thread for new replies from humans or bots since the last recorded feed-thread activity.
   - A ticket is still open if the issue is under investigation, a PR exists, the post-PR follow-through is in progress, CI is draining, review is active, or a human asked for more follow-up.
   - Only mark `ticket_open=false` when the workflow is explicitly concluded or a human says to stop tracking it.

## Companion Thread Workflow

1. Resolve the companion channel.
   - Use the feed channel (default `#feed-oncall-automation`, overridable in `CONFIG.md`); resolve the channel id by Slack channel search when unknown, then cache it in `CONFIG.md`.
   - If the channel does not exist, ask the user once whether to create it. If it stays unavailable, or `feed_channel` is set to `none`, skip this workflow and use single-thread fallback mode.
2. Create or reuse one companion thread per oncall parent.
   - The companion parent message should identify the original oncall ticket, include a permalink back to it when available, and act as the single home for ongoing automation narration.
   - Persist the mapping from oncall parent `message_ts` to companion thread metadata with `scripts/companion_thread_registry.py`.
   - Treat the companion parent message timestamp as the canonical `feed_thread_ts`. Do not build the bridge link from a reply timestamp inside that companion thread.
   - Prefer generating Slack permalinks with `scripts/slack_permalink.py` instead of hand-formatting archive URLs.
3. Create the short bridge message in the oncall thread exactly once.
   - Keep it short: automation marker, one-line status, companion-thread link, and `Last updated: <timestamp>` in the local timezone.
   - Persist the created Slack `message_ts` in the companion-thread registry.
   - Before posting the bridge message, verify that the companion-thread link resolves to the companion parent thread, not to a non-thread reply.
   - Do not paste the full investigation bullets into the main oncall thread when the companion thread exists.
4. Put all detailed automation updates in the companion thread.
   - Initial investigation bullets live there.
   - PR, repro, validation, and post-PR follow-ups live there.
   - Later theory revisions or recurrence notes also live there.
   - CI turned red, CI turned green, PR opened, head changed, validation blocker discovered, review quiet window achieved, or any comparable lifecycle milestone must trigger a proactive companion-thread update.
   - New human replies in the companion thread must also be treated as actionable monitor input and reflected back into the ticket lifecycle state.
5. When the companion thread gets a material new state update, edit the existing oncall bridge message instead of posting a fresh oncall automation message.
   - Summarize only the latest state at a high level.
   - Keep the companion-thread link in the message.
   - Refresh the `Last updated:` line (local timezone) on every edit.
   - If message editing is unavailable in the current Slack runtime, record that blocker and leave the single bridge message in place rather than posting additional automation messages in the oncall thread.
6. If a human explicitly asks for detail back in the oncall thread, answer them there, but keep the default automation stream in the companion thread.

## Open-Ticket Lifecycle

For each actionable ticket, keep one durable lifecycle record via `scripts/companion_thread_registry.py` (stored at `~/.first-responder/companion_threads.json` by default). In single-thread fallback mode, still keep the record — the feed fields just stay unset.

Minimum fields to maintain:

- `ticket_open`
- `ticket_status`
- `followup_due`
- `followup_reason`
- `pr_number`
- `pr_url`
- `branch`
- `head_sha`
- `last_feed_update_utc`
- `last_material_state_hash`

On each monitor poll:

1. Detect new actionable oncall parents.
2. Load all open registry entries.
3. For each open ticket, inspect whether the material state changed:
   - new or updated PR
   - CI failure
   - CI green
   - review thread opened or resolved
   - repro status changed
   - theory materially changed
   - new companion-thread replies from humans or bots
4. If the material state changed, post a proactive companion-thread update and refresh the registry entry.
5. If the companion thread exists, do not wait for a new Slack reply before posting that proactive update.

## Investigation Workflow

1. Read the full Slack thread.
   - Capture the alert source, timestamps, human assessments, linked tickets, and any screenshots or stack traces.
   - Read a small surrounding channel window to recover the parent alert if Slack truncates the message body.
   - When the thread's evidence is a video (CleanShot/Loom screen recording) or screenshot attachment, examine it through tools instead of declaring it unreadable — see "Video And Screenshot Evidence" below. Reporters usually put the exact failing UI flow in these recordings; skipping them forfeits the strongest production signal.
2. Gather production evidence from the team's observability stack — see "Observability" below for where it lives and how to query it.
   - Read any internal querying guides documented there before querying.
   - For monitor-backed alerts, identify the monitor or event and inspect logs around the trigger window.
   - Prefer structured filters first: environment, service, status, logger fields, trace/span fields, user or org ids when present — free-text search second.
   - Answer these questions explicitly:
     - What fired?
     - When did it fire?
     - How many occurrences are visible?
     - Is this isolated or recurring?
     - Did the process recover, or is there evidence of a restart or broader outage?
3. Gather code evidence from the repo (the current checkout).
   - Read the repo docs (config: `repo_docs`) and any codebase or debugging guides they point to before drawing conclusions.
   - Search for the handler, stack frame, endpoint, error text, or mutation path implicated by the logs.
   - Inspect the exact code path and nearby tests.
4. Build a reproduction artifact before editing.
   - Start with the highest-fidelity option that is practical in the current environment:
     - replay the exact failing request or mutation shape
     - run or add a failing targeted test
     - write a minimal script or harness that reproduces the bad behavior
     - run a deterministic manual flow with exact steps, inputs, and captured output
   - If the failure depends on real data — a specific customer or org, production scale, migration state, or query behavior that local seed data cannot reproduce — follow the guidance in "Production-Shaped Reproduction" below. A production-shaped repro that hits the same failing path against the real data shape counts as `exact` or strong `partial` evidence.
   - Preserve the artifact you plan to use for validation. Prefer something rerunnable over a one-off observation.
   - Record the reproduction status as one of `exact`, `partial`, or `not achieved`.
   - If you cannot reproduce locally, state what you tried, what signal you got instead, and why the remaining gap is acceptable for proceeding.
5. Form a first-pass theory.
   - State the most likely failing path.
   - Tie that theory back to both production evidence and the reproduction result.
   - State confidence as `high`, `medium`, or `low`.
   - Separate confirmed evidence from inference.
6. Apply the fix policy (config: `fix_policy`) to decide what happens next — see "Fix And PR Decision".

## Slack Reply Contract

Before sending a Slack reply, follow any Slack message-formatting skill or style guide the runtime provides, if one exists; otherwise use plain Slack-flavored formatting.

Make it explicit in the message text that the reply is coming from automation, not a human operator. Put the automation marker (config: `automation_marker`) in the opening status line so readers can see it without expanding the thread.

Use two coordinated Slack messages when the companion thread is available:

1. **Oncall bridge reply**
   - One line only.
   - Must include:
     - the automation marker
     - one-line status
     - link to the companion feed thread
     - `Last updated: <timestamp>` in the local timezone
   - Do this once per ticket.
   - When the automation state changes materially later, edit this same message instead of posting a new one.
2. **Companion-thread investigation reply**
   - Put the detailed investigation bullets here.
   - This is the canonical place for ongoing automation updates.

Every initial companion-thread investigation reply must include:

- A one-line status statement.
- The automation marker in that opening line.
- The exact alert time.
- The concrete production signal you found.
- The likely failing code path or system area.
- The current reproduction status.
- A confidence label.
- The next action.

If you are in single-thread fallback mode and must post in the main oncall thread, use the same detailed bullet format there and say why — companion-thread creation failed, or single-thread mode is deliberately configured. In that fallback mode you may post normal follow-up replies in the oncall thread.

If the companion thread exists but bridge-message editing is unavailable, keep using the companion thread for detailed updates and mention the bridge-edit blocker in the companion thread or final report rather than posting new automation replies in the oncall thread.

### Definitive Solution Reply

When — and only when — the ticket reaches a definitive solution, post one solution reply directly in the main oncall thread so the reporter does not have to follow the companion thread. "Definitive" means both halves are true:

- the root cause is confirmed by evidence (reproduction, config inspection, or a verified production signal — not just a plausible code read), and
- a concrete resolution exists: a fix PR is open or merged, a config/data remediation was applied, or an exact validated workaround is in hand.

Rules for the solution reply:

- One per ticket. If the solution later changes materially, edit the solution reply in place rather than posting another; only post a fresh one if editing is unavailable and the prior solution was wrong in a way that could mislead.
- Keep it tight and reporter-facing: `<automation marker> root cause + solution:` opening line, two-to-five sentences covering what was wrong, why it happened, and what fixes it (PR link, workaround steps, or remediation), then the companion-thread link for the full trail.
- Do not post partial theories, progress notes, or hedged "likely" diagnoses in the main thread — those stay in the companion thread; the bridge-message edit remains the only place for interim status.
- Update the bridge message's `Last updated:` line at the same time, and record the solution-reply `message_ts` in the registry entry.

Use the reply template and wording rules in [references/investigation-checklist.md](references/investigation-checklist.md).

## Fix And PR Decision

After the initial investigation reply, the `fix_policy` (default `reply-only`) decides what happens next:

- **`always`** — treat every actionable thread as fix-now. Open the worktree, attempt the fix, validate the changed scope, open the draft PR, and carry out the post-PR follow-through. If the evidence is weak or the ownership is messy, keep stating that uncertainty clearly in Slack and in the PR, but continue the fix workflow instead of stopping at triage.
- **`confident-only`** (recommended steady state) — take the fix path only when all of these hold: the bug is bounded to the monitored repo, confidence is `medium` or better, and a reproduction (`exact` or `partial`) backs the diagnosis. Otherwise stop after the investigation reply, say explicitly why the fix path was not taken, and keep the ticket open for follow-up.
- **`reply-only`** (shipped default) — never start the fix path. Stop after the investigation reply and ongoing monitoring. Use this while building trust in the automation or when the operator lacks PR permissions.

Regardless of policy, never open a PR for infra noise, unverified hunches, cross-repo fixes, or issues that need product direction first.

## Completion Gate

When the fix path is taken, do not consider the fix workflow complete unless all of the following are true:

1. A fresh worktree was created from the base branch.
2. A fix was attempted.
3. Validation for the changed scope actually ran and passed.
4. A draft PR against the base branch exists.
5. The post-PR follow-through was carried out on the PR branch after PR creation.
6. A follow-up Slack reply was posted with the PR link and current status.
7. For bounded, non-perpetual monitoring runs only, any explicitly requested quiet-window condition was achieved after the latest actionable thread or follow-up action.

In default continuous-monitor mode, do not treat a quiet window as a completion condition. Keep monitoring until the user explicitly tells you to stop.

If any item is false, keep working.

## Fix Workflow

1. Create a fresh worktree from the base branch.
   - Use `scripts/create_incident_worktree.py <slug>` from the repo root or pass `--repo-root`.
   - Use a short slug derived from the incident, monitor, or failing path.
2. Reconfirm the theory in the new worktree before editing.
   - Port or recreate the reproduction artifact in the fix worktree if it does not already exist there.
3. Run the reproduction artifact pre-fix and capture the failing or incorrect result.
   - Prefer a committed targeted test or script when practical.
   - If the best available repro is manual, write down the exact steps and the observable bad result so the post-fix check uses the same path.
4. Implement the smallest defensible fix.
5. Re-run the same reproduction artifact post-fix.
   - The goal is not only "tests pass" but "the issue-specific repro meaningfully improved in the expected way."
   - If the repro does not change, the diagnosis is not yet strong enough. Keep iterating instead of papering over the gap with unrelated green checks.
6. Run targeted validation for touched files and adjacent risk.
   - Keep the issue-specific repro result separate from broader regression checks.
7. Commit and push on the new branch.
8. Open a draft PR against the base branch.
   - Prefer the GitHub connector when available.
   - Fall back to `gh pr create --draft` only when connector coverage is insufficient.
9. Carry out the post-PR follow-through on the PR branch after the draft PR exists.
   - Follow "Post-PR Follow-Through" below, including any team-specific process documented there.
   - Do not skip this just because the initial fix validation already passed.
10. Post a follow-up Slack reply in the companion thread with the PR link, reproduction summary, validation summary, and remaining risk.
    - If the post-PR follow-through is still in progress, say that the PR is open and the cleanup/review loop is in progress.
    - Mirror the high-level state back into the existing oncall bridge message by editing it in place and refreshing the `Last updated:` line.
    - Only post a new oncall message if no bridge message exists yet or a human explicitly asks for the update there.
11. Keep the ticket open after the PR exists.
    - Revisit the ticket until the PR state is materially settled and any human follow-up is handled.
    - A green PR, a new failing check, or a quiet-window achievement are all valid proactive companion-thread updates; do not wait for someone to ask.

## Post-PR Follow-Through

The PR is not done at creation. Carry it through:

1. Write a clear PR description: the incident link, the root cause, the reproduction evidence (before-and-after), the validation that ran, and remaining risk.
2. Watch CI to completion. Fix failures that belong to the change; report unrelated breakage explicitly instead of absorbing it.
3. Monitor review comments and respond to every one — with a code change or a reasoned reply — until the conversation is settled.
4. Keep the companion thread updated on each material PR state change (CI red, CI green, review opened, review resolved, merged).
5. Treat a reasonable quiet window after the last material change as the signal that the PR has settled, then update the registry entry accordingly.

### Team-specific process

Read "Your team's post-PR process" in `CONFIG.md` — conventions or automation such as a PR-cleanup or review-monitoring skill to invoke, labels to apply, reviewers to request, merge-queue rules, demo or evidence requirements — and follow it in addition to (or, where it says so, instead of) the default steps above. If `CONFIG.md` is missing or that section is untouched, the default steps above are the whole follow-through.

## Repository Conventions

- Work from the root of the current checkout. Prefer giving the automation a dedicated checkout parked on the base branch — the sync-before-investigate rule assumes the checkout is not someone's active feature-branch workspace.
- Branch from and target the base branch — the repo's default branch unless `CONFIG.md` overrides it. Never hardcode `main`.
- When a new actionable oncall issue arrives, sync the current worktree from the remote base branch before investigation. Treat a failed fast-forward pull as a blocker that must be surfaced immediately.
- Read the repo docs (config: `repo_docs`) before investigating, and follow any bootstrap, build, or validation instructions they define instead of inventing your own.

## Observability

Production evidence comes from wherever your team's telemetry lives — logs, metrics, traces, error tracking. The querying rules in the Investigation Workflow (structured filters first, trigger-window inspection, the five explicit questions) hold across stacks; what varies is where the evidence is and how this automation reaches it, which is what the subsection below must say.

### Team-specific stack

Read "Your team's observability stack" in `CONFIG.md` for where production evidence lives and how to reach it: platforms, query tools (MCP server, CLI, API), service and environment naming conventions, the indexes, labels, or saved views worth knowing, and links to internal querying guides. If `CONFIG.md` is missing or that section is untouched, self-discover: find what observability access the runtime already has (MCP servers, CLIs, API credentials), verify it with one real query, and offer to write what you learned into `CONFIG.md`. Ask the user only if nothing is reachable.

## Video And Screenshot Evidence

Oncall reporters frequently attach screen recordings (Slack file uploads, CleanShot MP4/MOV, Loom links) that contain the exact failing flow: the entity being edited, the menu that is missing an option, the literal error text. Treat these as first-class evidence and examine them through tools as far as the runtime allows. Do not write a video off as "not machine-readable" until the download, frame-extraction, and transcription steps below have actually been attempted.

1. **Download the video.**
   - Slack file uploads: get the file id from the thread read (e.g. `F0XXXXXXX`), then fetch `url_private_download` with an authenticated request (`curl -H "Authorization: Bearer $SLACK_TOKEN" <url_private_download>`). Check the environment and keychain for an available Slack token before concluding none exists.
   - Loom / external links: try `yt-dlp <url>` first; most Loom shares download without auth.
   - If every download path is blocked, say exactly what was tried (tool, URL form, auth gap) in the investigation notes.
2. **Extract and study frames.**
   - Sample scene changes plus a periodic floor: `ffmpeg -i video.mp4 -vf "select='gt(scene,0.1)',scale=1280:-1" -vsync vfr frames/scene_%03d.png` and `ffmpeg -i video.mp4 -vf fps=1/2 frames/t_%03d.png` for a 1-frame-per-2-seconds sweep.
   - Read the extracted frames as images, in order, and reconstruct the flow: which page, which entity, which menu, what the user clicked, what appeared or failed to appear. Capture exact on-screen names (record names, field names, formula or query text) — these drive the code search and the repro.
3. **Transcribe the audio.**
   - Reporters often narrate the failure. Extract audio (`ffmpeg -i video.mp4 -vn audio.wav`) and run any available transcription tool (`whisper`, `whisper.cpp`, or an installed equivalent). Fold the transcript into the evidence.
4. **Record what the video established.** In the investigation reply and notes, distinguish facts read directly from frames/transcript ("the filter menu shows X but not Y") from inference. If video evidence was unavailable, state the attempted methods and the resulting fidelity gap explicitly.

## Production-Shaped Reproduction

Some failures cannot be reproduced against seed data because the bug lives in the data, not the code path alone. If your team has any way to get a production-shaped view of the failure — a database clone, a staging snapshot restore, an anonymized replica, a read-only console against the affected tenant — document it in the "Your team's environment" section of `CONFIG.md` and reach for it when:

- the bug manifests only for a specific customer, org, or tenant shape
- the failure depends on production scale (row counts, query plans, timeouts, memory)
- the suspect path involves migration state, backfill state, or data invariants that seed data does not carry
- you need to confirm a fix against the same tenant the alert fired for

Operating principles, whatever the underlying mechanism:

- Clones and snapshots are usually slow to provision. Kick the environment off early and continue evidence-gathering in parallel rather than blocking on it.
- A snapshot copy makes local writes safe, but the contents are still production data: do not paste customer data into Slack, PRs, or commit messages.
- Tear the environment down when the investigation no longer needs it, and never delete shared environments other developers may be using.
- Use the production-shaped repro for diagnosis and fix validation. The PR still needs its own committed validation (test or script) where practical — the clone repro complements it, it does not replace it.
- If no production-shaped environment is documented in `CONFIG.md` and the failure is data-dependent, state that fidelity gap explicitly in the investigation reply instead of overclaiming the repro.

### Team-specific environment

Read "Your team's environment" in `CONFIG.md` for how to get a production-shaped view: the commands or runbook, access requirements, provisioning time, what data it contains, sharing rules, and teardown. If `CONFIG.md` is missing or that section is untouched, no environment is documented — treat data-dependent failures as carrying an explicit fidelity gap and say so in the investigation reply.

## Pre-Exit Self-Audit

Before any final response, list these items and mark each `done`, `not done`, or `n/a` (with the reason — e.g. fix path not taken under the active fix policy):

- companion thread
- one-time oncall bridge message
- bridge message updated in place
- initial investigation reply
- sync from the remote base branch
- fix worktree
- code fix
- validation
- draft PR
- post-PR follow-through
- follow-up Slack reply
- quiet window

If any item is `not done` without a policy reason, do not stop.

## Output Contract

When the run ends, report:

1. Which thread or threads were investigated.
2. Whether the companion thread was created and whether the one-time oncall bridge message was posted.
3. Whether the oncall bridge message was later updated in place with `Last updated:` timestamps.
4. Whether detailed Slack replies were posted or only drafted.
5. The core evidence and current theory.
6. Whether the issue appears isolated, recurring, or ongoing.
7. What reproduction artifact was built, and whether it was `exact`, `partial`, or `not achieved`.
8. Whether the fix was tested against that reproduction, including the before-and-after result.
9. Which fix policy applied and whether the fix path was taken.
10. Whether a worktree was created.
11. Whether a fix was attempted.
12. Whether a draft PR was opened.
13. Whether the post-PR follow-through was carried out after PR creation.
14. Any remaining blockers, risks, or required human follow-up.
