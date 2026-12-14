---
name: poteto-help
description: Help users install, configure, and use pstack for DeepSeek Harness or choose a skill, playbook, or principle. Use for poteto-help and questions about using pstack. Requests to perform work route to the requested workflow.
---

# Poteto help

Answer the question, give a ready-to-send prompt, and link the skill that supports it. Read that skill before recommending it. A help request does not authorize starting an expensive workflow. A request to do work does.

## Setup

This port is a DeepSeek Harness plugin. Install the `pstack-dsh` bundle from its repository through DSH's **Plugins** page, or with the plugin manager, then start a new session so the skill catalog refreshes. It ships no installer into `~/.dsh/skills`; enable or disable the bundle as one unit.

Run **setup-pstack** to configure the DeepSeek-V4.1-Flash route, role efforts, and bounded fan-out in `~/.dsh/pstack/config.md`. Follow its [routing rules](../setup-pstack/SKILL.md#routing) even when the file is missing or still lists older models.

If the configuration is missing, the skills use the setup-pstack default map and detect the DeepSeek-V4.1-Flash route, falling back to inheritance when none is available. When the question concerns setup, cost, or fan-out, offer setup once per chat. Answer the original question either way. If the user has already asked to configure it, proceed within that request. Do not replace an existing configuration because upstream defaults changed.

Suggested prompt. "Use setup-pstack. Configure balanced DeepSeek-V4.1 routes and explain the efforts."

Use **poteto-mode** with a concrete goal and a check that can pass or fail. Invoke it at the start of each new task. For a persistent project preference, the user can ask to add a scoped instruction to AGENTS.md. DSH agent presets exist, but pstack does not require one.

Suggested prompt. "Use poteto-mode. Diagnose this bug, prove the cause, fix it, and verify the user-visible result."

Choose DeepSeek-V4.1-Flash in DSH's model picker for the parent. A child route applies only to children; it cannot switch the current chat. Use `/setup-pstack` to choose the effort for each role.

## Help with a prompt

Read [references/prompting.md](references/prompting.md) before helping word a task or steer a drifting run. It covers goals, done checks, evidence, context, and constraints. Use [references/recipes.md](references/recipes.md) for a matching copyable example. Lead with the answer, give at most one adapted prompt unless the user asks for more, and link the skill or reference that supports it. Help does not start the example workflow.

## Pick a skill

| Goal | Skill |
|---|---|
| Run rigorous work with a matching playbook | poteto-mode |
| Check the goal and problem before work starts | in-your-own-words |
| Rewrite a prompt around expert methods and an independent check | sharpen |
| Learn expert vocabulary and reframe a vague description | reframe |
| Understand runtime flow or ownership | how |
| Investigate design rationale or a threshold | why |
| Explain a subsystem or change plainly | teach |
| Rebuild recent scoped working context | recall |
| Catch up on this chat since the last user message | ketchup, ketchup-video |
| Find what a diff could break elsewhere | blast-radius |
| Design types and module boundaries | architect |
| Compare complete candidates and graft the best parts | arena |
| Cover independent slices or race workers | swarm |
| Challenge a diff with independent reviewers | interrogate |
| Fix test-first when explicitly requested | tdd |
| Apply schema-first TypeScript rules | typescript-best-practices |
| Review comments and expose workaround code | no-comments |
| Clean prose or write technical documents | unslop, technical-writing |
| Restate the last message plainly | bro |
| Create or maintain real-user verification | create-verification-skill, maintain-verification-skill |
| Create or update a formal check for a race or invariant | create-formal-verification-skill, maintain-formal-verification-skill |
| Check a TLA+ model or explain a Lean 4 proof as charts | statechart |
| Vet benchmark claims | benchmark-checklist |
| Design a playbook for a large migration | figure-it-out |
| Keep a reviewable decision trail | show-me-your-work |
| Choose DeepSeek-V4.1 efforts and budget | setup-pstack |
| Capture personal working conventions | automate-me |
| Propose evidence-backed skill improvements | reflect |
| Prevent repeated agent mistakes structurally | correct |
| Prune unproven agent-facing prose and encode enforceable rules | no-prose |

If a neighboring skill is absent from the table, read its frontmatter and route by its description.

Resolve these names through the installed skill catalog. Link the bundled SKILL.md path the skill loader reports when available. Principles live in `principle-*` skills. Read the leaf before citing a principle.

Close calls:

- `how` explains runtime behavior. `why` investigates reasons. `teach` explains their results plainly.
- `arena` compares the same brief across candidates and grafts the strongest parts. `swarm` covers slices or races and returns a report.
- `architect` continues into implementation unless the caller asks for a checkpoint.
- `interrogate` reviews the diff. `blast-radius` checks breakage elsewhere.
- `recall` rebuilds context across chats. `ketchup` covers this chat since the user's last message. Session pickup resumes one specific chat or branch.
- `figure-it-out` designs one run. Orchestrate coordinates a program across days and PRs. Autonomous run drives one task to its finish condition.

## Playbooks

Playbooks live inside poteto-mode, not separate slash commands. Read its Playbooks section for the full list.

- "Check on this PR" makes one status pass. "Babysit this PR to merge-ready" follows Babysit and stops at merge-ready.
- "Land this stack" follows Shipping and grants the stated merge scope.
- "Take over this branch" follows Session pickup. "Pause safely" writes a durable checkpoint.
- "Build and stack these, let me review" follows Autopilot-stack. Independent PRs with explicit landing authority use Autopilot-full.
- "Plan this migration" follows Multi-phase plan and returns a checked plan. Execution starts on the user's go.

An overnight task needs a checkable done predicate. DSH can persist a long-running objective with `create_goal`. Use `schedule_create` only when the user explicitly asked for a scheduled or recurring follow-up. An event-driven watcher inside the active turn stays quiet while state is unchanged, and a durable checkpoint lets a later session resume.

## Troubleshooting

A wrong skill choice starts with poteto-mode and a concrete done predicate. Missing live evidence calls for a project verification harness. Parallel writers need separate worktrees or output paths. Weak benchmark evidence calls for benchmark-checklist. Repeated corrections call for correct. Skill improvements start with reflect and stay proposals until the user authorizes edits.

This port uses DSH's `subagent` tool with DeepSeek-V4.1-Flash role routes, DSH session search when it is enabled, and the available verification tools. It excludes the upstream Cursor-only webhook bot UI. It does not assume cloud VMs or a particular stacking CLI.
