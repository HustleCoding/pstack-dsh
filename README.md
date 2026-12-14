# pstack for DeepSeek Harness

[pstack](https://github.com/cursor/plugins/tree/main/pstack) is Lauren Tan's engineering workflow for coding agents: rigorous investigation, deliberate delegation, verification on the real artifact, and prose that earns its place. This repository ports pstack 0.15.51 to DeepSeek Harness (DSH) as one installable plugin and configures it for DeepSeek-V4.1-Flash (`deepseek-flash`).

The skills, playbooks, and principles are pstack's. This port changes the harness layer: it uses DSH's `subagent` tool, file tools, `ask_user_question`, `todo_write`, goals, and schedules instead of Cursor's Task, AskQuestion, and Automations.

## What you get

- 59 skills, including `poteto-mode` and its 23 playbooks, `how`, `why`, `architect`, `arena`, `swarm`, `interrogate`, `tdd`, `no-comments`, `unslop`, `technical-writing`, verification and statechart skills, and the 24 principle skills.
- Native DSH delegation through `subagent`. Children inherit the session, so the port routes them with the session's model selection and per-role reasoning efforts.
- A DeepSeek-V4.1-Flash role map. Code and judgment roles default to `max`, routine work and panels use lower efforts, and `setup-pstack` rewrites the map for a large, medium, or small budget.
- One plugin row. Skills are served from the bundle through DSH's skill registry and are not copied into `~/.dsh/skills`.

The upstream `make-bot-ui` skill is omitted because it builds a Cursor webhook bot UI. Cursor agent types, Project workers, and worker profiles are replaced by ordinary DSH subagents with self-contained briefs.

## Requirements

- DeepSeek Harness Desktop or Web profile. This port was developed and tested against DSH 0.3.0-rc.2.
- A `DeepSeek-V4.1-Flash` route offered by the runtime. In DSH the model id is `deepseek-flash`; the provider is `deepseek-official` for API-key access or `deepseek-account` for account access.
- Optional, for specific skills: `gh` and an authenticated GitHub CLI for PR workflows, Bun for the bundled PR watcher, a browser or computer-use tool for live UI verification, and DSH's optional Session Search bundle for `recall`, `reflect`, `show-me-your-work`, and session pickup.

## Install

### From DSH

Open **Plugins**, choose **Add plugin**, and enter the Git spec:

```text
github:HustleCoding/pstack-dsh
```

That installs a copy of the bundle into the profile. Pin a release with `github:HustleCoding/pstack-dsh#v0.1.1`, or track the branch with `#main`. From a shell where the `dsh` CLI is installed, the same install is:

```sh
dsh plugin --profile desktop add github:HustleCoding/pstack-dsh
```

Use `--profile web` for the Web profile. Enable the **pstack for DeepSeek Harness** row if it is not already on, then start a new session so the skill catalog refreshes.

### From a checkout

```sh
git clone https://github.com/HustleCoding/pstack-dsh.git
```

1. In DSH, open **Plugins** and choose **Add plugin**.
2. Select the `pstack-dsh` checkout directory. Keep the directory in place: DSH links a local install, so moving or deleting it removes the plugin.
3. Confirm the **pstack for DeepSeek Harness** row is enabled.
4. Start a new session so the skill catalog refreshes.

If you use the agent to install it, ask it to call `plugin_manager` with `action: install_bundle` and the absolute checkout path.

Do not also copy these skills into `~/.dsh/skills`. A user skill outranks the bundle's copy and can shadow fixes.

## Configure

Choose **DeepSeek-V4.1-Flash** for the parent in DSH's model picker. When `~/.dsh/pstack/config.md` is missing, the skills use the shipped `large` role map and detect the DeepSeek-V4.1-Flash route with `list_subagent_models`.

Run `/setup-pstack` or ask the agent to use `setup-pstack` to write `~/.dsh/pstack/config.md` with a different budget or route. It verifies that the DeepSeek-V4.1-Flash route and its effort levels are available, asks for a reasoning budget, and writes the file. It uses these budgets:

- `large - max reasoning`
- `medium - high reasoning`
- `small - low reasoning`

The policy lowers each role one step from `large` for `medium` and two steps for `small`, on the ladder `max` > `high` > `low`. The shipped default map is the `large` map.

If no DeepSeek-V4.1-Flash route is authorized, the skills inherit the parent session's model and effort instead of stopping. `setup-pstack` writes `- inherit` under `## Route` when run without that route.

DSH allows only the parent's current route for children unless **Plugins > Subagent > Model selection** is enabled and the route is allowed there. Keeping the parent on DeepSeek-V4.1-Flash works without that extra setting. See [`config.example.md`](config.example.md) for the full file.

## Use

Start rigorous work with `/poteto-mode`, or invoke a focused skill by name:

```text
/poteto-mode The CSV export drops its last row since yesterday's deploy.
Reproduce first, then fix it and verify all 60,000 rows export.
```

```text
/how where does request routing happen in this package?
```

```text
/interrogate challenge this diff
```

`poteto-help` answers setup questions and picks a skill. The [usage notes](docs/usage.md) cover prompting, verification, unattended runs, and cost. The [DSH harness notes](docs/harness/dsh.md) map the Cursor names and list the runtime differences.

## Model routing

The port uses one model family, DeepSeek-V4.1-Flash, and turns reasoning effort into the per-role lever:

| Role | Default effort |
| --- | --- |
| default child | high |
| routine work, complex work, bug-fix, perf-issue, hillclimb, hardest tasks | max |
| how explorers, why investigators | low |
| how explainer, why synthesizer | high |
| arena runners, interrogate reviewers | low, high, max |
| architect runners | high, high, max |
| arena cross-judge pool | max, high |
| reflect tooling / judgment / divergent / synthesizer | low / high / max / high |
| swarm workers | high |

The exact role lines live in [`config.example.md`](config.example.md). `setup-pstack` writes the detected provider and model in `## Route` and the efforts in `## Model routes`. Every skill that delegates reads that file when it exists, and otherwise uses the shipped default map through the routing rules in `setup-pstack`.

A panel has several independent contexts even when every seat uses the same model. The port does not claim multi-vendor independence; agreement between runs of one model does not clear a shared blind spot.

## DeepSeek Harness differences

- **Delegation.** Children use `subagent`, run in the background, and notify the parent on completion. Children do not see the parent conversation, so every brief is self-contained. The cross-judge and reviewer roles use separate contexts and efforts.
- **Workspace.** Children share the parent's workspace. Writers get their own git worktrees or output paths. Isolation is a coordination rule, not a sandbox.
- **Read-only work.** DSH has no separate read-only subagent preset. Read-only roles are instructed not to edit and the parent checks the worktree for changes.
- **Session history.** DSH session search is opt-in. When its tools are enabled, `recall`, `reflect`, `show-me-your-work`, and session pickup use them; otherwise they use the active conversation and user-supplied transcripts.
- **Scheduling.** Long runs use `create_goal`. `schedule_create` is used only when the user explicitly asks for a scheduled or recurring follow-up.
- **Live verification.** Use an available browser or computer-use tool, a CLI, or a project verification skill. The port does not assume Playwright or Chrome DevTools are installed.
- **Dropped Cursor features.** `make-bot-ui` is omitted. Cursor Automations are replaced by DSH schedules and goals. Cursor Custom Modes are replaced by invoking `poteto-mode`.

See [docs/harness/dsh.md](docs/harness/dsh.md) for the full mapping.

## Develop and verify

```sh
python3 scripts/audit.py
node scripts/build-skills-index.mjs
node --test test/*.test.mjs
./scripts/check-upstream.sh
```

`scripts/audit.py` validates the 59 skill files, the generated index, the role map, cross-file links, and forbidden Cursor, Devin, Codex, and foreign-model leftovers. `skills-index.json` is generated from the skills and is checked in. `test/plugin.test.mjs` exercises the bundle's skill provider with a fake registry.

Upstream is pinned in [`UPSTREAM_COMMIT`](UPSTREAM_COMMIT). The port record in [docs/upstream-port.md](docs/upstream-port.md) describes what changed from pstack 0.15.51 and how to carry an update forward.

## Attribution and license

pstack was created by [Lauren Tan](https://github.com/poteto) and is published in [`cursor/plugins`](https://github.com/cursor/plugins/tree/main/pstack) under the MIT License. This is an independent DeepSeek Harness port; it is not affiliated with Cursor or DeepSeek. The port's inherited skill text and changes are noted in [`NOTICE.md`](NOTICE.md) and licensed under the same MIT terms in [`LICENSE`](LICENSE).
