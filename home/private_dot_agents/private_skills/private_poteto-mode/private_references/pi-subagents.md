# Pi delegation adapter

Use this adapter only in Pi with the `pi-subagents` extension. It takes precedence over Cursor `Task` parameters, pstack model defaults, reasoning/speed adjustments, and model fallback instructions in the calling skill or playbook. Other harnesses keep their existing behavior.

## Authority and roles

Delegate only when the operator requested it directly or through applicable instructions. A request to run `how` or `why` includes its documented delegation. Complexity alone is not authorization. Keep orchestration in the parent; children do not spawn children unless explicitly authorized and configured to do so.

Use registered, enabled agents. Inspect them with `subagent({ action: "list" })` when needed. Do not invent a `poteto-agent` or pass Cursor's `subagent_type`, `readonly`, `run_in_background`, or `environment` fields.

| Skill role | Pi agent |
| --- | --- |
| `how` explorer | `scout` |
| `how` explainer | `delegate` |
| `why` source-control investigator | `scout` |
| `why` MCP investigator | An existing agent with verified access to the assigned MCP; `delegate` only if explicitly configured for it |
| `why` synthesizer | `delegate` |
| Implementation, fixes, refactoring, performance changes | `worker` |
| Code review | `reviewer` |
| General explanation or bounded judgment | `delegate` |

For playbook delegates, put the absolute path to `poteto-mode/SKILL.md` and the requirement to read it in the brief. Do not make that worker run the parent playbook. Routed `how` and `why` roles use their own prompt templates.

Give each child the original question, explicit `cwd`, relevant branch/ref and file paths, authority and edit boundary, success criteria, and expected output. For investigation, explanation, and review, prohibit file edits, commits, external writes, and nested delegation. Agent names and these instructions are not a filesystem sandbox. Keep one writer per cwd/worktree. Obtain approval before creating profiles or changing tool permissions.

## Models come from native Pi settings

Omit per-run `model`, thinking suffixes, and `fast` unless the operator explicitly requests a launch override. Do not read `~/.agents/pstack-models.md` for Pi routing, choose a model from pstack defaults, raise/lower effort automatically, or translate synthetic `-xhigh-fast` model names.

The extension resolves configuration from `~/.pi/agent/settings.json` and trusted project `.pi/settings.json`. Project settings take precedence. Within model selection, an explicit launch override wins over provider-scoped role overrides, ordinary `subagents.agentOverrides.<agent>.model`, agent frontmatter, `subagents.defaultModel`, and finally the parent model. Native thinking settings and ceilings also apply. The skill selects an agent; it does not need to read or repeat that agent's model ID.

```js
subagent({ agent: "worker", task: "Implement the approved change within the stated file boundary.", cwd: "/path/to/project" });
```

Omitting `model` honors native role configuration; it does not force the parent model. Native role configuration `model: "inherit"` explicitly selects the parent. The pstack aliases `auto` and `inherit-parent` are not Pi model IDs. Roles sharing one agent also share its settings. Ask before creating separate profiles for independent model control.

For an operator-requested override, use a confirmed provider-qualified registry ID. A Pi thinking override uses `provider/id:level`, not a synthetic model slug. `fast` is a separate restricted feature, not a portable suffix. Inspect the live mapping with `/subagents-models` or `subagent({ action: "models" })`; settings on disk may require `/reload` before the runtime mapping changes.

## Native orchestration

Read the installed `pi-subagents` skill and the relevant guide section before constructing a workflow. If only `subagents_enable` is exposed, call it first; the full tool becomes available on the next model request. If no subagent extension is installed, perform the roles sequentially yourself and disclose that no children ran. An installed extension's launch failure is not the same as an absent tool.

- One bounded child uses `subagent({ agent, task, cwd })`.
- Independent children use one `subagent({ workflow: "parallel", args: { tasks: [...] }, cwd, async: true })` call. Items contain `agent`, `task`, and optionally `cwd`; omit `model` by default.
- Dependent stages use exactly one top-level async scripted workflow. Write one `js workflow` fenced block and call `subagent({ workflow: true, cwd, async: true })` in the same reply. Launch every child inside it. Use stable keys and labels with `runs.run` and `runs.all`. Use top-level `await`, not nested async helpers. Omit child `async: true` so an awaited result is final, not a launch receipt.

For example, an exploration followed by synthesis has this shape. Supply the complete role briefs, not just these illustrative task strings.

```js workflow
const findings = await runs.all([
  { key: "history", label: "Inspect source history", agent: "scout", task: "Read-only investigation of the assigned source. Return cited findings and gaps." }
]);
if (findings.some(result => !result.ok)) throw new Error("Investigation failed; do not synthesize partial success.");
const answer = await runs.run("synthesize", {
  label: "Synthesize findings",
  agent: "delegate",
  task: "Read-only synthesis of the original question and these findings: " + findings.map(result => result.output).join("\n\n")
});
if (!answer.ok) throw new Error("Synthesis failed.");
return answer.output;
```

For complex `how`, run the 2–4 `scout` explorers in `runs.all`, then one `delegate` explainer. For `why`, run the available-source investigators in `runs.all`, then one `delegate` synthesizer with all findings, nulls, justified skips, code anchor, and epistemics. Check completed child results and stated blockers before starting a dependent stage; `ok` alone does not prove the task was fulfilled. Pass evidence through workflow results. Require complete findings in each child's final response, not a "wrote the file" acknowledgment. If a child returns only an acknowledgment, verify the actual artifact and pass its exact reference to the next reader before synthesis; do not treat the acknowledgment as findings. Bind durable reports using the `output` parameter, not a filename instruction to write into the repository. Never reconstruct artifact paths from memory.

Launch with `async: true` and yield when there is no independent work. Native completion wakes the parent. Do not sleep, poll, or call `bg_wait` for ordinary child completion. Consume and verify the returned result before presenting it as complete.

## MCP access and failures

The parent's available tools are not proof of child access. Built-in `scout` and `delegate` have explicit tool allowlists; `delegate` does not inherit ambient extension tools. Verify the selected investigator's resolved tools and required providers before dispatch. MCP access may require explicit `mcp:` tool selections and/or `extensions` or `subagentOnlyExtensions` configuration. Run MCP-backed investigators in the background. Follow the installed extension's MCP documentation, not Cursor's readonly/Ask-mode rule.

If no existing agent can access a required source, record the category as unavailable to the child, distinguish it from an empty search, and ask before changing settings or creating an agent. Do not claim the source was searched. A synthesizer without an MCP cannot spot-check that source directly; have the parent verify citations read-only and pass the verified evidence, or explicitly retain the verification gap.

On workflow, launch, model/provider, prompt-runtime, extension, or tool-setup failure, stop the affected lane and report the exact error, run ID, and cwd/worktree state. Verify cleanliness or capture the partial diff before a retry. Do not silently switch models, use the parent as an execution fallback, or launch another CLI. Follow installed same-protocol recovery guidance; a model change needs a deliberate operator-approved later launch.
