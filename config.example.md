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
