# Investigation Checklist

## Investigation Order

1. Read the full Slack thread.
2. Recover the alert body or surrounding channel context if Slack truncates it.
   - For video/screenshot attachments (CleanShot, Loom, Slack uploads), follow the skill's "Video And Screenshot Evidence" section: download (Slack `url_private_download` with token, or `yt-dlp` for Loom), extract frames with `ffmpeg`, read the frames, and transcribe audio. Only report video as unreadable after those attempts, and say what was tried.
3. Pull the monitor, event, and logs for the trigger window from the team's observability stack (see the skill's "Observability" section).
4. Search the repo for the implicated handler, stack frame, or endpoint.
5. Build the highest-fidelity local reproduction you can before editing.
   - If the failure is data-dependent (specific customer or tenant, production scale, migration or data state), use the production-shaped reproduction environment from the skill's "Production-Shaped Reproduction" section instead of settling for synthetic data.
6. Apply the active fix policy to decide whether to proceed into the fix workflow.

## Required Questions

- What alert or symptom started the thread?
- What is the exact trigger time?
- What production evidence confirms the issue?
- What code path or system area is most likely involved?
- What is the best reproduction artifact currently available, and is it `exact`, `partial`, or `not achieved`?
- How confident is that theory?
- Is there enough signal to justify a fix PR now under the active fix policy?

## Slack Reply Template

The templates below use the default automation marker `First responder:` — substitute the `automation_marker` override if `CONFIG.md` sets one.

Use two messages when the companion feed thread exists.

### Oncall bridge reply

Start with:

`First responder: investigating. Detailed updates in <companion-thread-link>. Last updated: <local-time timestamp with timezone abbreviation>.`

Rules:

- Create this only once per oncall ticket.
- Keep it short.
- The required payload is the automation marker, a one-line status, the companion-thread link, and the `Last updated:` line.
- When state changes materially later, edit this same oncall message instead of posting a new one.
- Keep the summary high level; the companion thread remains the place for detailed automation notes.
- If message editing is unavailable, leave the original bridge message in place and keep later detailed updates only in the companion thread.

### Companion-thread detailed reply

Start with:

`First responder: initial investigation: <one-line assessment>.`

Then include flat bullets:

- `Alert`: exact monitor or symptom plus exact time.
- `Observed`: the concrete production evidence, including count or recurrence when known.
- `Likely path`: the most likely handler, endpoint, service, or subsystem.
- `Repro`: `exact`, `partial`, or `not achieved`, plus the artifact or blocking gap.
- `Confidence`: `high`, `medium`, or `low`, plus one short reason.
- `Next`: the next concrete action.

If a PR exists, add:

- `PR`: link plus one short phrase describing the fix.

If no PR is appropriate yet, add:

- `No PR yet`: short reason such as `infra signal`, `root cause still unclear`, `needs owner decision`, or `fix policy is reply-only`.

If the companion thread is unavailable, post the detailed reply in the oncall thread and add:

- `Companion thread`: short reason such as `feed channel unavailable`, `thread creation failed`, or `disabled by config`.

### Definitive solution reply (main oncall thread)

Post exactly once per ticket, only after the root cause is evidence-confirmed AND a concrete resolution exists (PR open/merged, remediation applied, or validated workaround).

Start with:

`First responder: root cause + solution: <one-line summary>.`

Then in two-to-five sentences: what was wrong, why it happened, and what fixes it — with the PR link or exact workaround steps — followed by the companion-thread link for the full investigation trail. No hedged or partial theories here; interim status belongs in the bridge-message edits and companion thread. Edit this reply in place if the solution materially changes, and record its `message_ts` in the registry.

## Wording Rules

- Prefer direct statements over hedged filler.
- Distinguish confirmed evidence from inference.
- Treat reproduction status as first-class evidence, not optional narration.
- Make the automation origin explicit in the opening line so nobody mistakes the reply for a human-authored update.
- Use exact dates and times when the thread might outlive the current day.
- Keep the oncall bridge reply short enough to scan quickly in Slack.
- Treat the oncall bridge reply as a living summary: edit it in place and refresh the `Last updated:` line when the companion thread gets a material new update.
- Put substantive automation narration in the companion feed thread, not in the main oncall thread, when that thread exists.
- Do not overstate customer impact unless the logs prove it.

## Naming People

Never name a person in a Slack reply, registry note, PR, or report from contextual inference. Resolve Slack user IDs with `users.info` before first naming them, and attribute GitHub actions only from API fields (`mergedBy`, `reviews[].author`, commit author). A wrong name propagates through every later artifact and erodes trust; inconsistency between your own labels for the same user ID is itself a verification trigger.

## Fix-Path Criteria

Apply the configured `fix_policy` after the initial investigation reply. When the fix path is taken:

- Open the worktree.
- Recreate the issue locally as far as practical before editing.
- Use the same repro artifact to demonstrate the pre-fix failure and post-fix improvement.
- Attempt the smallest defensible fix.
- Validate the changed scope.
- Open the draft PR.
- Carry out the post-PR follow-through (the skill's "Post-PR Follow-Through" section, including any team-specific process documented there).

If confidence is weak or ownership is unclear, carry that uncertainty forward in the Slack reply and PR text — under `always`, continue the fix workflow anyway; under `confident-only`, stop at triage and say why.

## When A Diagnosis Or Fix Is Corrected

If a human, new evidence, or a superseding fix shows the posted diagnosis or PR was wrong:

- Extract the reasoning lesson (what question was never asked, what affordance was never checked), not just the corrected fact.
- Persist the lesson to durable agent memory so future sessions recall it; update existing entries rather than duplicating.
- Correct the record: companion-thread correction post, registry notes, PR demotion or deferral comment.
- If the lesson is about the oncall process itself, update this skill.
- Include a "what was wrong and what was learned" note in the next run report.
