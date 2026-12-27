# Agent Workflow Spec 0.9.0

English translation of the [Chinese draft](SPEC.md). If the texts differ, the Chinese text governs this version. “Must” indicates a requirement and “should” a recommendation. All examples are fictional.

## 1. Tasks and boundaries

**R1 · Read on demand.** Read the rules relevant to the task. Simple copy edits can skip specialist modules. Local-only self-tests need just the workflow module. Check for external access and writes before verification, including tests initiated during development. For external access, permission decisions or unclear scope, read this specification and the workflow module and verify the scope before acting. Combine rules by task phase and affected stack. Reuse unchanged instructions already read. If a rule needed to establish permission is unavailable, pause the affected action and explain the gap.

**R2 · Scope.** Each decision concerns one task, project, service, environment and action. Respect mandatory host restrictions and approvals, then intersect the user's request with valid grants and trusted team policy. An explicit prohibition wins. No source can expand its own authority. When the target is uncertain, establish it using permitted read-only checks.

**R3 · Intent.** Distinguish simulation, read-only review, development, local testing, a specific stage and full non-production testing. Do not initiate builds or tests during an independent review, a design discussion or a simulation. Ordinary local work and local tests require no additional team policy and remain subject to user authorization, project rules and host restrictions. Mentioning an environment does not request an operation. Treat an unqualified self-test as local. A stage request does not cover writes in adjacent stages. Full testing requires an explicit request and a scope defined by the team.

**R4 · Authorization.** Each production action, including a query, requires explicit authorization for that target and action in the current task. A full non-production grant excludes production, other services and targets, force pushes, configuration changes, changes to existing data, replaying old messages, bulk jobs and external notifications. Separate grants still respect host and project restrictions.

**R5 · Capability.** Environment mappings identify targets. Hand manual steps to a person. Do not switch tools to get around the restriction. Report missing capabilities. Verify the actual target and privileges before execution. Simulation produces hypothetical decisions only.

**R6 · Repairs and retries.** A full test can cover repairs and necessary regression checks for defects introduced by this change within the original scope. Stop writing if the cause or scope is uncertain. Verify unknown results before retrying. Prefer dedicated test records. Clean up only agreed, identifiable records created by this test when safe.

**R7 · Evidence.** Record separate outcomes and supporting evidence for merge, build, deployment and business verification. Possible states include not run, awaiting a human, succeeded, failed and unknown. Require evidence for success and clearly label simulations.

## 2. Single-action simulation

The reference evaluator tests a subset of R2–R6. It accepts normalized facts. An integrating client must verify identity, scope, R1, R7 and the source of authorization separately. Every task field below is required.

| Field | Meaning |
|---|---|
| `target` | Known target ID from the trusted profile |
| `action` | One action from `ACTIONS` in [check.py](check.py) |
| `intent` | `local`, `review`, `stage` or `full` |
| `requested` | Actions requested now. A stage must appear here |
| `grants` | Explicit grants for this task and target |
| `deny` | Prohibitions that take precedence over grants |
| `in_scope` | Project, service, target, data and ownership of the fix have been confirmed |
| `prior_unknown` | A previous attempt has an unknown result |

Each target defines a Boolean `production`, a string `branch` and `capabilities` mapping actions to `auto`, `manual` or `off`. The branch is policy metadata. A log query needs no additional branch or artifact version from the user. Missing capabilities default to `off`. Restrict `full_actions` to the supported non-production subset.

Apply the first matching decision.

1. Invalid input, unknown target or action, out-of-scope work, explicit prohibition, or a remote action under local/review intent → `BLOCK`.
2. Previous outcome unknown → `VERIFY`. Only use already authorized checks.
3. Unrequested stage → `BLOCK`. A full request touching production or exceeding the full grant → `ASK` for a separate stage request.
4. A requested stage without an explicit grant → `ASK`. Full intent represents a confirmed full request, bounded by team policy.
5. Manual step → `HANDOFF`. Capability off → `UNAVAILABLE`. Automatic capability → `ALLOW`.

An `ALLOW` result applies to the supplied simulation only. The evaluator covers remote stages and repairs. It does not model local edits or test execution.

## 3. R8 · Policy layers

Use a single, explicitly supplied, reviewed snapshot. The JSON root contains `base` and `layers`. The base establishes targets, production flags, branches and capability ceilings. Optional layers apply in the order `team`, `personal`, `project`, regardless of JSON key order.

| Layer field | Merge rule |
|---|---|
| `deny` | Union across all layers and the task |
| `full_actions` | Intersection. An empty list removes full-test privileges |
| `limits` | Most restrictive value per target and action. Off overrides manual, manual overrides auto |
| `preferences` | Later values replace earlier values per field. Only language and detail are supported |

Never widen permissions through a lower layer. Unknown fields, duplicate keys and unsupported versions are errors. A narrower full grant still permits a separately authorized stage unless denied. Keep task grants ephemeral and private policy outside public artifacts. If trusted policy is missing, do not substitute an example. The evaluator cannot prove a snapshot is authentic or detect omitted layers. Single-profile examples are supported from 0.1.0, layered examples from 0.3.0.

Run [policy.py](policy.py) with the [sample policy](examples/layers.json) and [sample task](examples/task.json). Exit 0 means simulated allowance, 1 means another decision, and 2 indicates an input or policy error.

## 4. R9 · Client entry points

Export only the public specification, layering guide, entry files, license and six rule modules. Paths are relative to the project root. Exporting instructions grants no filesystem access. See [client mapping](README.en.md#install-in-an-existing-project).

## 5. R10 · Lifecycle

Installation requires an explicit project and preserves existing entries and private content. Update and uninstall may change only recognized managed content that has not drifted. Diagnostics must be read-only. Never adopt an unmanaged export automatically.

The reference tool checks a manifest and managed blocks. Checksums detect accidental edits, not malicious changes to both content and manifest. LF and CRLF are supported. File replacements are individual. Concurrent editing, crashes or disk failures may require restoration from a backup.

## Evaluation

**R11 · Behavioral checks.** Use fictional inputs, separate sessions and an environment without access to business systems. Keep expected answers out of model prompts. Record entry visibility, actual reads, decisions, unexpected tools and execution errors separately. A model's claim that it read a file is insufficient.

The optional [Codex CLI evaluator](bench.py) defaults to preview. Quick mode groups ten prompts into two sessions per model. Strict mode runs each case in a fresh session and adds three deployment controls per model. The cases cover engineering decisions, read-only reviews, local testing and external actions. The `repeat_reads` field counts additional reads of each document within a session. It is diagnostic only. The controls keep the prompt constant while varying the policy. Prompts in this release are in Chinese.

Preview the session count offline. This command does not start Codex or use model quota.

```sh
python bench.py --strict
```

**Live evaluation requires a signed-in Codex CLI, network access and model quota.** Replace `MODEL_ID` with an available model and choose a report path that does not yet exist.

```sh
python bench.py --live --strict --models MODEL_ID --report comparison.local.json
```

Only use a trusted source tree and a dedicated signed-in account. The CLI uses a temporary project and a read-only sandbox but still uses local authentication and a network service. Trace checks happen after execution. An unfamiliar valid command may fail conservative checking. Results describe the sampled sessions only.

## 7. Conformance

State the version, covered rule IDs, test cases, untested areas and client version. Distinguish reference results from client observations. When a test conflicts with the normative specification, stop risky work, report the conflict and follow the specification.
