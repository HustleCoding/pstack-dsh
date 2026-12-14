# Using pstack in DeepSeek Harness

Start a new DeepSeek Harness session in the repository you want to work on. For substantial work, invoke `poteto-mode` with a goal and a check that can pass or fail. For an obvious small edit, ask directly. Installing the bundle makes skills available; it does not start workflows or schedule background work.

## Give the agent a checkable task

A useful prompt gives the goal, done check, proof to return, known symptoms, and real constraints. For example:

```text
/poteto-mode The CSV export drops its last row since yesterday's deploy.
The failing job is 4812. Reproduce first, then fix it. Done means the
60,000-row fixture exports every row. Show row counts before and after.
```

For a noisy report, first ask the agent to restate the problem in plain words. When the description is too vague to name the problem, `reframe` teaches the expert vocabulary, checks each cited use, lists the two or three problems the description could mean when ambiguous, and rewrites the description. Share observations and logs, and identify theories as hypotheses. Once the chat has enough context, "continue" is enough. Say "new task" when changing subjects.

The [prompting reference](../skills/poteto-help/references/prompting.md) explains how to steer a run. The [recipes](../skills/poteto-help/references/recipes.md) cover investigation, design, implementation, review, and handoff. `poteto-help` returns guidance and a prompt you can send; it does not start the example task.

## Understand and design before changing code

When the cause is unclear, ask for a read-only investigation with findings, evidence, and hypotheses. `how` traces current behavior; `why` investigates the reasons behind it. `recall` can recover scoped prior context from available session history. `teach` explains the mechanism and tradeoffs in plain language.

For consequential design choices, ask for a few runnable prototypes. Use screenshots for UI, or real outputs and measurements for behavior. For a shared package or API, write the caller's tutorial first and work back to the implementation. `architect` handles boundaries and types; `arena` compares alternatives. `swarm` covers independent slices with bounded workers. `interrogate` challenges a diff without applying its findings automatically.

Once the design is settled, ask `poteto-mode` to turn it into small verifiable PRs through the Multi-phase plan playbook. Planning returns a plan; execution needs a request to proceed. For a compatibility migration, state whether output must match exactly, including existing bugs.

## Make verification repeatable

Match proof to the changed behavior: run the real CLI, drive the UI flow, replay an input, compare executions, or read back persisted state. Ask for an artifact you can inspect. A green build alone does not prove the user-visible result. If a fix is already merged, repeat the relevant check on main.

`statechart` can check a small TLA+ model and show shortest bug paths in user-facing language. It can also compile a Lean 4 proof into a lemma dependency chart and proof tree, flagging unproven gaps, failing steps, native code, and custom axioms. Use an existing project verification harness when available. If none exists, `create-verification-skill` can create a project-local harness at `.dsh/skills/verify-<app>/` when requested. Verify it end to end before relying on it. Keep its feature map current with `maintain-verification-skill`.

Repeated manual app-driving scripts can become a small verification CLI with useful help, machine-readable output, actionable errors, and dry runs for destructive operations. Seeded data and one repeatable development command make verification easier for every agent.

For performance claims, run `benchmark-checklist`. It checks the limiting resource, production tuning, physical limits, correctness, alternating measurements, end-to-end impact, and whether the timed work actually ran. An unexplained or untuned comparison is inconclusive. `how` and `why` explain the code. Runtime forensics diagnoses a live process; Trace forensics maps an existing profile to source. Ask for diagnosis only when a fix is not yet wanted.

## Give longer runs clear scope

Before leaving a task unattended, observe a successful run, give the agent the verification tools it needs, and make each stage produce evidence. State a checkable done condition, allowed actions, review gates, and what to do if blocked. Request a decision log for later review.

Give concurrent writers separate worktrees or output paths. DSH subagents share a machine and a workspace, so worktrees alone do not isolate ports or build caches. Respect the configured concurrency cap and give conflicting processes separate resources.

For later or recurring work, DSH can persist a long-running objective with `create_goal`. Create a scheduled task with `schedule_create` only when the user explicitly asks for scheduled or recurring follow-up. A scheduled task wakes this session with a prompt; it does not make the machine or the model available. An event-driven watcher inside the active turn stays quiet while state is unchanged, and a durable checkpoint lets a later session resume.

Say "pause safely" to request a checkpoint and resume note. On return, ask `poteto-mode` to take over the branch and read that note. "Keep going" continues the current authorized work. A plan, an overnight prompt, or installing pstack does not itself authorize external messages or deployment.

PR status, merge-ready, and merged are different outcomes. "Check on PR 123" makes one status pass. "Babysit PR 123 until merge-ready" follows checks and review feedback. "Merge PR 123" grants that merge scope.

## Fix repeated mistakes in the repository

`no-prose` audits agent-facing markdown from the other direction: it deletes text already enforced by code or checks, turns enforceable claims into types, lints, or tests, and requires surviving prose to prove itself in a blinded ablation before keeping it. `correct` finds repeated mistake classes in commits and review history. It prefers architecture and data structures that prevent the mistake, then types or checks, then tests, and finally written rules. Each new check should reject a real past mistake. `reflect` instead proposes skill improvements from a session; proposals need authorization before application.

Add skills or checks in response to demonstrated failures. For a substantial skill change, ask for an evaluation against realistic tasks and inspect the outputs yourself. The Eval playbook preregisters controls, uses deterministic checks before subjective judging, repeats stochastic cells, checks manipulation and contamination from evidence, and includes blinded pairs when prose quality matters. A structural skill validator checks packaging, not future agent judgment.

## Control subagents and cost

Choose **DeepSeek-V4.1-Flash** in DSH's model picker for the parent. The [configuration](../config.example.md) maps each role to a reasoning effort on the same model. DSH offers `low`, `high`, and `max` for this model; the balanced map assigns distinct efforts to the panel seats. A smaller panel or a lower budget reduces spend.

To let pstack route children to a different route than the parent session uses, enable model selection under DSH's Subagent settings and allow the routes. With model selection disabled, the only authorized child route is the parent's current one; the port then falls back to inheritance when the configured route is not available.

`setup-pstack` changes the role map, fan-out, and runtime policy when requested. Missing configuration or first-time onboarding is an opportunity to offer setup, not a reason to block the original question. The bundle does not seed `~/.dsh/pstack/config.md`; when that file is missing, the skills use the shipped `large` map and detect the DeepSeek-V4.1-Flash route. If no such route is available, they inherit the parent route and effort.

The port uses DeepSeek-V4.1-Flash only. If the runtime does not offer that route, setup records inheritance instead of writing another model.
