# pstack DeepSeek Harness port rules

- Preserve the MIT license and attribution to Lauren Tan and pstack.
- Treat `https://github.com/cursor/plugins/tree/main/pstack` as upstream. Port upstream changes rather than editing the port in a direction that cannot be traced back.
- The port targets DeepSeek Harness and DeepSeek-V4.1-Flash (`deepseek-flash`). Do not introduce Cursor, Devin, or Codex paths, tools, agent types, or model slugs.
- Keep skill frontmatter to `name` and `description`. The plugin registers every skill as model-invocable and user-invocable.
- Keep model roles in `config.example.md`, in the example block of `skills/setup-pstack/SKILL.md`, and in the files that reference them in sync.
- Keep `skills-index.json` generated from `skills/` with `node scripts/build-skills-index.mjs`.
- Do not add runtime dependencies to the plugin. The skill provider uses Node built-ins only.
- Run `python3 scripts/audit.py` and `node --test test/*.test.mjs` before publishing changes.
- Update `UPSTREAM_COMMIT` only after the corresponding upstream changes have been reviewed and ported.
