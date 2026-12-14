# pstack in DeepSeek Harness

pstack's skills were written for Cursor names. This page records how the port maps them onto DeepSeek Harness. `<pstack>` is the installed plugin directory, or this checkout while developing.

## Tools

| Cursor | DeepSeek Harness |
| --- | --- |
| `Task` subagent | `subagent` |
| `AskQuestion` | `ask_user_question` |
| Todolist or copy steps into the todolist tool | `todo_write` |
| Run another pstack skill | The `skill` tool with the skill name, or the user's `/name` command |
| `Read`, `Write`, `Edit` | `read`, `write`, `edit` |
| `Grep`, `Glob` | `grep`, `glob` |
| `Shell` or a shell command | `bash` |
| Cursor Automations | `schedule_create` for requested recurring follow-up; `create_goal` for a long-running objective |
| Cursor `/loop` | `create_goal`, watchers, or `schedule_create` when the user asked for scheduled wake-ups |
| Cursor Custom Modes | No equivalent is required. Invoke `poteto-mode` for a task. DSH agent presets are a separate mechanism. |
| Cursor's built-in babysit skill | The pstack **Babysit** playbook |
| `cursor-team-kit` (`deslop`, `control-ui`, `control-cli`) | Not shipped. Review the diff for generated clutter and dead code, run `no-comments`, and use the project verification skill. |
| Cursor Bugbot | Any automated review comment on a PR is triaged as a normal forge thread with the `bugbot-triage` rubric. |

## Subagent fields

| Cursor | DeepSeek Harness |
| --- | --- |
| `Task` | Call the `subagent` tool. |
| `subagent_type: generalPurpose` | Children have no agent type. Start a normal `subagent` and give it a self-contained brief. |
| `subagent_type: poteto-agent` | Tell the child to load the `poteto-mode` skill and follow the playbook. There is no `poteto-agent` profile in this port. |
| `subagent_type: comment-sicko` | The role prompt lives in `skills/no-comments/references/comment-reviewer.md`. |
| The `model:` line in a Cursor agent file | Read the role's `provider`, `model`, and effort from `~/.dsh/pstack/config.md` and pass `provider`, `model`, and `reasoning_effort` to `subagent`. |
| `readonly: true` | DSH has no separate read-only child profile. Tell the child not to edit files and check `git status` after it returns. |
| `environment: "cloud"` | There is no cloud child. Run locally. Give each writer its own git worktree or output path. |
| `environment: "local"` | Omit. |
| `run_in_background: true` | DSH children start in the background. It returns the child's name immediately and sends a completion notice. End the turn when only waiting. |
| `resume` | Continue a child with `send_message` only when it still owns costly state. Otherwise start a fresh child with a consolidated brief. |
| `file_attachments` | Put the paths in the child's brief. |
| Cursor Project workers | Ordinary local `subagent` children. The standing worker rules from upstream are in `skills/poteto-mode/worker.md`. |

## Paths and records

| Cursor | DeepSeek Harness |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.dsh/skills/`, `~/.dsh/skills/` |
| `~/.cursor/rules/pstack-models.mdc` | `~/.dsh/pstack/config.md` |
| Transcripts under `~/.cursor/projects/` | DSH session search when its optional tools are enabled, or a transcript the user supplies |
| Cursor plugin cache | Installed DSH plugin bundle |

DSH session search is an optional bundle. When it is enabled, `recall`, `reflect`, `show-me-your-work`, and session pickup use `session_search`, `session_event_search`, and `session_event_read` for the active workspace. Without it, those skills use the active conversation and user-supplied transcripts and say what evidence is missing.

## Model routes

This port targets **DeepSeek-V4.1-Flash**, model id `deepseek-flash`. The provider is the route the user's DSH session exposes, normally `deepseek-official` for API-key access or `deepseek-account` for account access.

- `setup-pstack` queries `list_subagent_models` to confirm the route and its effort levels.
- `~/.dsh/pstack/config.md` records the route and one effort list per role. `inherit` means the child inherits the parent's session route and effort.
- When no user config exists, the skills use the shipped default map and detect the `deepseek-flash` route with `list_subagent_models`; without that route they inherit.
- DSH authorizes child routes. Without model selection enabled for a broader set of routes, the only authorized route is the parent's current route and its supported efforts. The port falls back to inheritance when a configured route is not authorized.
- There are no read-only profiles and no multi-vendor panel. Panel seats are independent contexts at different efforts on one model.

## Scheduling and goals

`create_goal` keeps a long-running objective active across continuation rounds. `schedule_create` delivers a prompt to the session at a recurrence. Create a scheduled task only when the user explicitly asks for scheduled or recurring follow-up. A plan, an overnight prompt, or installing the plugin does not authorize a schedule.

## Verification

The port uses whatever real-surface tools the session has: a browser or computer-use tool, a CLI, a project verification skill under `.dsh/skills/verify-*`, or another named driver. It does not assume Playwright or Chrome DevTools are installed. Use the project verification skill when the project has one.

## Known limits

- `make-bot-ui` is omitted. It builds a Cursor webhook routine and a Grok Bot sender.
- DSH has no read-only child tool profile, cloud child environment, or built-in multi-vendor agent selection. Read-only work is enforced by instruction and review, not by a tool policy, and panels are single-model.
- Children share the parent workspace, filesystem, and permission preset.
- DSH session search is opt-in, so prior-session skills tell the user when history cannot be searched.
- The port uses the standard `subagent` tool. Instances that do not expose route fields, or do not mount `subagent`, cannot apply per-role efforts.
