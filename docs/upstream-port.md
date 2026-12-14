# Upstream port record

This repository ports pstack at **0.15.51**, pinned to `cursor/plugins` commit [`0a7e681e52d45436846fd182ca728e7d5b5f7435`](https://github.com/cursor/plugins/commit/0a7e681e52d45436846fd182ca728e7d5b5f7435).

The port starts from the skills in HustleCoding's [pstack-devin](https://github.com/HustleCoding/pstack-devin), itself derived from [pstack-codex](https://github.com/HustleCoding/pstack-codex). That lineage supplied the harness-neutral cleanups, the role vocabulary, the single-family model-route model, and the DSH-compatible skill wording. The DSH port then replaces the Devin runtime layer and adds the DSH plugin packaging.

## What changed from upstream

- The Cursor `Task` tool, `AskQuestion`, the todo tool, `Read`/`Write`/`Edit`, shell tools, and slash commands are mapped to DSH tools. The mapping is recorded in [docs/harness/dsh.md](./harness/dsh.md).
- `~/.cursor/rules/pstack-models.mdc` becomes `~/.dsh/pstack/config.md`. `setup-pstack` now asks `list_subagent_models` for authorized DSH routes and writes a provider, model, and reasoning-effort map for DeepSeek-V4.1-Flash.
- The model map is single-family: DeepSeek-V4.1-Flash (`deepseek-flash`) at `low`, `high`, or `max`. There are no read-only profiles or multi-vendor panels.
- Cursor Projects, agent types, `environment`, `readonly`, `run_in_background`, and `resume` have no DSH equivalents. Children are ordinary `subagent` sessions with self-contained briefs, shared workspaces, and parent-visible completion notices.
- Session transcripts become DSH session search when the optional Session Search bundle is enabled. Without it, the skills say what history evidence is unavailable.
- Cursor `/loop` becomes DSH goals and schedules. `schedule_create` is used only on an explicit user request for scheduled follow-up.
- The shipped role map is the no-config default. Skills use it and detect the `deepseek-flash` route when `~/.dsh/pstack/config.md` is missing; `setup-pstack` writes a per-user override.
- Browser or computer-use requirements are written generically. Playwright and Chrome DevTools are not assumed.
- `make-bot-ui` is omitted because it builds a Cursor webhook routine and a Grok Bot sender. The port has no Cursor Automations equivalent.
- The upstream `skills/poteto-mode/worker.md` is retained and the kickoff instruction references it.
- The upstream Cursor-only `agents/` profiles are not shipped. DSH has no agent types; the role prompts live in the skills and the reviewer prompt lives in `skills/no-comments/references/comment-reviewer.md`.
- The port drops pstack-devin's `delusional` workflow. It is not part of upstream pstack.

## Packaging differences

The upstream plugin ships 60 skills and a Cursor/Claude Code plugin manifest. The DSH port ships 59 skills through one `@hustlecoding/pstack-dsh` bundle. Its `index.js` registers a skill provider that reads `skills-index.json`, lists the bundled skills, and loads each `SKILL.md` on demand. The generated index is checked in and validated by `test/plugin.test.mjs`.

All skills are model-invocable and user-invocable. The upstream frontmatter that hid most skills behind the Cursor menu is removed, because DSH's `skill` tool must load playbooks and leaves on demand.

## Updating the port

1. Run `./scripts/check-upstream.sh`. It reports pstack changes between `UPSTREAM_COMMIT` and `cursor/plugins` main.
2. Review each pstack change and port it into `skills/`. Preserve the DSH mappings above and do not reintroduce Cursor, Devin, or Codex paths, tools, or model slugs.
3. If the change adds or renames a model route, update both `config.example.md` and the example block in `skills/setup-pstack/SKILL.md`.
4. Run `node scripts/build-skills-index.mjs`.
5. Run `python3 scripts/audit.py` and `node --test test/*.test.mjs`.
6. Replace `UPSTREAM_COMMIT` with the reviewed upstream commit.

The audit rejects missing role routes, stale index descriptions, broken relative links, and leftover Cursor, Devin, Codex, and foreign-model names.
