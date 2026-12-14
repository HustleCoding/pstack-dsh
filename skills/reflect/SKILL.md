---
name: reflect
description: Spawn three parallel review subagents over the active transcript, surface learnings, and route each to a concrete edit on an existing skill. Use when the user says reflect.
---

# Reflect

Mine the current conversation for durable learnings, then route them into skill edits.

Follow the [DeepSeek-V4.1 routing rules](../setup-pstack/SKILL.md#routing) for every child.

Invoke when the user says "reflect" or "/reflect". Skip when the conversation is trivial, off-topic, or already covered by an existing skill the parent followed correctly. One-offs are not learnings.

## 1. Locate the active transcript

Use the active conversation and, when DSH's session search tools (`session_search`, `session_event_search`) are available, its scoped history for the active workspace. Otherwise use a supplied transcript. Never scan unrelated projects or chats. If the actual transcript is unavailable, write a digest and label that evidence limit.

## 2. Spawn three reviewers in parallel

Start up to three fresh `subagent` reviewers together, each on the model route its table row names and bounded by available slots. Tell each the task is read-only. Children cannot see the parent conversation, so each prompt must carry the transcript or digest it needs. End your turn when only waiting; completion notices start the next turn.

| Lens | Model route | Prompt |
|---|---|---|
| Judgment | model route `reflect judgment` | `references/judgment-reviewer.md` |
| Tooling | model route `reflect tooling` | `references/tooling-reviewer.md` |
| Divergent | model route `reflect divergent` | `references/divergent-reviewer.md` |

Give each reviewer the transcript or labeled digest and source pointers.

## 3. Synthesize

After the reviewers finish, use one fresh read-only `subagent` with model route `reflect synthesizer`. Use `references/synthesizer.md`, passing every reviewer's findings and the source pointers. The parent spot-checks citations and owns the final Accepted / Rejected / Backlog judgment.

## 4. Structural enforcement check

Move any Accepted item that a lint rule, script, metadata flag, or runtime check would enforce more reliably to Backlog. See the **encode-lessons-in-structure** principle skill.

## 5. Apply

Present the synthesizer's full Accepted / Rejected / Backlog output. Apply only edits the user selected or already authorized. If authorization is missing, wait for the user to choose the subset and any routing changes. A reflection request alone does not authorize skill changes.

Keep backlog items local unless the user explicitly authorized writing to the tracker. Memory changes also require an explicit user request.

Follow each approved row's Routing exactly:

- Trivial existing-skill edit (a one-line bullet, a tightened sentence, a stale fact corrected): parent does directly.
- Substantive existing-skill edit (a new section, a new pattern table, more than ~10 lines): follow the **authoring-a-skill** playbook.
- `tune description: <skill path>` (the skill exists but didn't trigger when it should have): rewrite the description to name the missed triggers and task shapes.
- `new skill via authoring-a-skill: <kebab-name>`: follow the **authoring-a-skill** playbook. Do not invent the shape ad hoc.

Validate every touched skill: its frontmatter, its referenced files, and its cross-skill paths.

## 6. Summarize for the user

Short list, no preamble:

- Edits applied: `<skill path>`. What changed, one line each.
- New skills created: `<skill path>`. One line each (rare).
- Backlog retained locally or filed within explicit authority. One line per item, with its location.
- Dropped: one line per rejected finding + reason from the synthesizer.
