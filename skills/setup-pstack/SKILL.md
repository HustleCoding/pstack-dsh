---
name: setup-pstack
description: Configure pstack for DeepSeek Harness, including DeepSeek-V4.1-Flash route fields, reasoning efforts, budgets, delegation limits, review panels, memory, verification and GitHub follow-through. Use for /setup-pstack, "configure pstack", or changing how pstack uses model routes.
---

# Setup pstack for DeepSeek Harness

Write `~/.dsh/pstack/config.md` when asked to configure pstack. For routing only, read the next section without changing settings.

## Routing

Use DeepSeek-V4.1-Flash only. Read `~/.dsh/pstack/config.md` before delegation when it exists.

- `## Route` holds a DSH `provider` and `model`. If it says `- inherit`, children use the parent session's model and effort.
- Each `## Model routes` line holds a comma-separated list of reasoning efforts. One child runs for each entry, in order. Valid efforts are the levels the runtime reports for the route, normally `low`, `high`, and `max`.
- Pass `provider`, `model`, and `reasoning_effort` on every routed `subagent` call. A call that names an effort must name the provider and model too. If a role says `inherit`, omit all three fields.
- Keep panel seats distinct. Do not deduplicate an effort list. The cross-judge pool supplies one judge, preferably at an effort different from the parent's.
- Use a fresh child with only the task context. DSH subagents cannot see the parent conversation, so every brief must carry its context and file pointers.
- Start all independent children together. DSH starts them in the background and returns their names. End your turn when only waiting for their results; completion notices start the next turn.
- DSH subagents share the parent workspace. Give each writer a separate git worktree or output path.
- Run in waves up to the smaller of the configured maximum parallel children and the live subagent capacity.
- There is no separate read-only DSH agent profile. Tell each read-only child it must not edit files, and check `git status` after it returns. Run checks that need writes in the parent.
- If the `subagent` tool rejects a route or effort, do not retry it with a guess. Fall back to inheritance and report the rejected route. Do not write a route or effort the runtime did not expose.

If `~/.dsh/pstack/config.md` is missing, call `list_subagent_models` before the first routed child and use the `deepseek-flash` route it reports with the role map in step 4. If that tool is unavailable, use the session's current provider and model when they are `deepseek-flash`. If no DeepSeek-V4.1-Flash route is available, inherit the session route and say so.

## 1. Inspect the runtime

Check the capabilities available in the current DSH session:

- the `subagent` tool, its route fields (`provider`, `model`, `reasoning_effort`), and the live subagent capacity
- `list_subagent_models` when the session offers it
- the current session's provider and model
- available browser or computer-use tools
- GitHub or `gh` access
- Bun when the user wants bundled PR monitoring
- the verification skills

Do not invent capabilities. These DSH facts shape configuration:

- A child inherits the parent's DSH permission preset. Read-only work is an instruction, not enforcement.
- Children cannot see the parent conversation. Front-load every brief.
- Children run in the background. The parent ends its turn when only waiting for results.
- Every child shares the parent's workspace. Use worktrees or separate output paths for writers.
- DSH schedules and goals can wake later work only within the user's explicit authorization.

When `list_subagent_models` is available, call it for the providers, then for a provider to read its models, then for the route to read its efforts. Use the `deepseek-flash` route whose display name is DeepSeek-V4.1-Flash, preferring the provider the current session uses. Use only effort levels that query reports. If the tool is unavailable, use the current session's provider and model when it is `deepseek-flash`; otherwise write `- inherit` under `## Route`. Never invent a route or an effort.

## 2. Load current configuration

If `~/.dsh/pstack/config.md` exists, read it and keep its current route and effort choices as the current state. If it is missing, use `config.example.md` from the port as the default. Treat role lines whose role is not in step 4 as retired and drop them.

## 3. Budget, map, and confirm

**(a) Ask for a budget.** Prefer `ask_user_question` over free text. When a config exists, first offer `keep the current settings`. Otherwise offer these three labels:

- `large — max reasoning`
- `medium — high reasoning`
- `small — low reasoning`

With no config, say that `large` matches the skill defaults.

**(b) Apply it.** Start from the `## Model routes` table in step 4. Lower each effort on the ladder `max` > `high` > `low`: `large` keeps the listed effort, `medium` lowers it one step, and `small` lowers it two steps. Do not raise an effort above `max`. An effort at `low` stays `low`. Do not use `off`. A panel list keeps its number of seats, lower each entry separately.

**(c) Show the roles and confirm.** Show the route, budget, and every role with its resulting effort. Ask whether to accept or change specific roles. Offer the detected route and the live effort levels plus `inherit` as options. Prefer `ask_user_question` over free text. If the user already asked to apply the recommendation, write it without another confirmation.

## 4. Write the configuration

Ensure `~/.dsh/pstack` exists, then overwrite `~/.dsh/pstack/config.md` with this shape. Replace the example route with the route the runtime exposed. If no DeepSeek-V4.1-Flash route is exposed, write `- inherit` under `## Route` and report that children will inherit the session model.

```md
# pstack configuration for DeepSeek Harness
# One line per role. Change an effort, or use `inherit` to run that role on the parent session's route and effort.
# defaults: 1
# budget: large (max)

## Parent task

- recommendation: DeepSeek-V4.1-Flash in the DSH model picker. Use high for daily coding and max for the hardest work.
- boundary: select the parent in the DSH model picker. Model routes only control new children.

## Route

- provider: deepseek-official
- model: deepseek-flash
- name: DeepSeek-V4.1-Flash

## Budget

- profile: balanced
- policy: large keeps each role's effort. medium lowers each role one step and small lowers it two, on max > high > low.

## Model routes

- default child: high
- routine work: max
- complex work: max
- bug-fix: max
- perf-issue: max
- hillclimb: max
- hardest tasks: max
- how explorers: low
- how explainer: high
- why investigators: low
- why synthesizer: high
- arena runners: low, high, max
- architect runners: high, high, max
- interrogate reviewers: low, high, max
- arena cross-judge pool: max, high
- reflect tooling: low
- reflect judgment: high
- reflect divergent: max
- reflect synthesizer: high
- swarm workers: high

## Runtime policy

- model routing: DeepSeek-V4.1-Flash only. Follow setup-pstack's Routing section. Never substitute another model.
- maximum parallel children: 3
- default arena candidates: 3
- default review panel: 3
- simple investigations: main agent
- complex investigations: up to 3 parallel explorers, then parent synthesis
- read-only delegation: tell the child not to edit files and check git status after it returns; there is no separate DSH read-only preset
- swarm: use bounded parallel workers for coverage, races, and exploration; use arena for design bakeoffs
- subagent isolation: separate output paths or worktrees for writers
- memory source: DSH session search when enabled, otherwise this conversation and user-supplied transcripts, scoped to the active workspace
- verification: real artifact plus focused automated checks
- browser verification: available browser or computer-use tools, or a project verification skill
- pull request creation: only when the user or active workflow authorizes publication
- pull request follow-through: inspect checks and review feedback until the requested terminal state
- PR monitoring: bundled watch-pr with Bun and authenticated gh
- merge authority: require an explicit request to merge, land, ship, or enable merge when ready
- scheduled tasks: create only for an explicit user request for later or recurring follow-up
- external writes: stay inside the user's request and existing authority
- prose: unslop
```

## 5. Confirm and offer verification

Report the path written and the effective settings. Check whether the active project already has `.dsh/skills/verify-*` or another real-user verification harness. If none exists, mention `create-verification-skill` once. For a race or state machine, mention `create-formal-verification-skill`. Create a skill only when asked.
