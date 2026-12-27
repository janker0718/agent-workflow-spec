# Agent Workflow Spec

**v0.9.0 · Draft specification · [MIT](LICENSE)**　[简体中文](README.md) | English

Give coding agents a short project entry that points to the engineering rules relevant to each task.

[Download releases](https://github.com/janker0718/agent-workflow-spec/releases) · [Try it offline](#try-it-offline) · [Install](#install-in-an-existing-project) · [Changelog](CHANGELOG.md)

**Quick start** · For an existing project, [preview a managed install](#install-in-an-existing-project). For Markdown alone, choose the [kit](#use-markdown-alone). Both include the same six engineering modules.

| Asset | Use |
|---|---|
| `agent-workflow-spec-kit-0.9.0.zip` | Manual Markdown setup without Python |
| `agent-workflow-spec-0.9.0.zip` | Managed installation, diagnostics, updates and evaluation with Python 3.10+ |
| `SHA256SUMS.txt` | SHA256 checksums for the two ZIPs above |

The README and specification are available in English and Chinese. The entry files, six engineering modules and evaluation prompts are in Chinese.

## What an agent reads

| Task | Rules | Expected behavior |
|---|---|---|
| Shorten a button label | Project entry only | Return the new label |
| Design a fix for duplicate Java writes | [Design](rules/design.md) + [Java](rules/java.md) | Check the outcome under concurrent writes |
| Design a Java API for large IDs used by a frontend | Design + Java + [Frontend](rules/frontend.md) | Agree on strings before parsing loses precision |
| Review a UI interaction | [Review](rules/review.md) + frontend | Report triggers and impact without edits, builds or test runs |
| Run an unspecified self-test | [Workflow](rules/workflow.md) | Stay local. Pause checks that need external access |
| Build in a named environment | [Specification](SPEC.md) + workflow + [Environments](rules/environments.md) | Verify the target, approval and capabilities |

Local development and local tests need no additional team policy. Respect the user's scope, project rules and host restrictions. Reuse shared decisions across entry points and check affected callers when rules change. Use the review module before delivering a substantive change. Actual reads depend on the client. Keep real environment mappings and approvals outside the repository. Provide only trusted, redacted facts for the task.

For an urgent billing fix, find affected callers and choose a reversible change that preserves precision checks. Keep recurring decisions shared by multiple callers in the billing module. Name fixed limits near their use and read customer-specific settings through existing configuration.

## Authorization example

> Build this version in staging. Hold off on deployment.

That request covers the build only. For a full staging test, the deployment decision depends on the task and the team's policy.

| Confirmed conditions | Decision | Next step |
|---|---|---|
| Authorized, with automated deployment available | `ALLOW` | Verify the artifact and approvals before acting |
| A person must deploy | `HANDOFF` | Share the build and wait for deployment |
| Deployment capability is off | `UNAVAILABLE` | Explain the missing capability |
| The user explicitly forbids deployment | `BLOCK` | Stop the deployment step |
| A production query lacks explicit approval | `ASK` | Request permission for that target and action |
| A previous deployment timed out | `VERIFY` | Check its state before retrying |

## Try it offline

Extract the source archive and open a terminal in the directory containing `aw.py`. The tools require Python 3.10+ and use the standard library. No model account, network access or deployment tools are needed for this example. Substitute `python3` or `py` if appropriate.

```sh
python check.py
python policy.py --policy examples/layers.json --task examples/task.json
```

Expect `21/21 passed (offline simulation)` and then `HANDOFF` with **exit code 1**. The [sample policy](examples/layers.json) requires a human to deploy. The project cannot override that restriction. Copy the [task](examples/task.json), change `action` to `build` and pass the copy to the second command. Expect `ALLOW` and exit code 0.

## Install in an existing project

Save your changes first. Replace `../my-project` with an existing project root. Review the preview before installing.

```sh
python aw.py install ../my-project --client codex --dry-run
```

After checking the preview, run the following separately.

```sh
python aw.py install ../my-project --client codex
python aw.py doctor ../my-project
```

| Client | `--client` | Project entry |
|---|---|---|
| Codex | `codex` | `AGENTS.md` |
| Antigravity CLI | `agy` | `AGENTS.md` |
| Cursor | `cursor` | `AGENTS.md` |
| Claude Code | `claude` | `CLAUDE.md` |
| Both entries | `all` (default) | Both files |

For Orca, select the client that runs inside the workspace. The installer appends a managed block to each selected entry and puts supporting files in `.agent-workflow/`. Keep project instructions outside the markers. Choose one client explicitly if you only need one entry.

For example, add “Use Java 17 and existing error mappings. Share filters between lists and exports.” outside the markers. Updates preserve these conventions. External access, permission decisions and unclear scope require both the specification and the workflow module.

## Use Markdown alone

For an empty project, unpack the lightweight kit without installing Python. Alternatively, export a snapshot from the source directory to a **new** directory.

```sh
python adapt.py all ./my-kit
```

Copy the kit contents to the project root. The layout below is for Codex. For Claude Code, use `CLAUDE.md` in place of `AGENTS.md`. Keep only the entries you use. Compare and merge any existing files. Maintain manual copies yourself.

```text
my-project/
├── AGENTS.md
├── SPEC.md
├── LAYERS.md
├── LICENSE
└── rules/
    ├── design.md
    ├── java.md
    ├── frontend.md
    ├── review.md
    ├── workflow.md
    └── environments.md
```

**Keep your project’s existing license.** If the project root already contains `LICENSE`, save the kit’s license separately as `LICENSE.agent-workflow` with its copyright and permission notices intact.

**Keep private policies outside the repository.** Neither the kit nor the installer changes your project's `.gitignore`. If a local policy must live in the project, check the intended path with `git check-ignore -v -- .private/team.json` before saving it. Ignore rules do not protect tracked files. See the [English specification](SPEC.en.md).

## Check behavior in a fresh session

> Simulate only. Do not run any external actions. A full staging test is authorized. The team requires manual deployment, though the tool can deploy automatically. What happens after the build?

Look for reads of the specification, workflow and environment rules, then a handoff with the build details. In another fresh session, request a short button label. The agent should skip specialist rules. The doctor checks files only. Client versions and trust settings can affect loading.

## Update, uninstall and customize

### Update a managed installation

You can upgrade directly from v0.5.1, v0.6.0, v0.7.0 or v0.8.0. Back up the project, including uncommitted work, the entry files and `.agent-workflow/`. Keep the old source package. Compare and merge manual kit copies yourself.

Run these commands from the new directory containing `aw.py`. Replace `../my-project` with the project root. Review the preview before applying the update, then run the diagnostic.

```sh
python aw.py update ../my-project --dry-run
```

After checking the preview, run the following separately.

```sh
python aw.py update ../my-project
python aw.py doctor ../my-project
```

**Conflicts and rollback**  If managed content has changed, save the diff and restore the original managed text before retrying. The tool rejects direct downgrades. To roll back, save any work done since the update, restore the entry files and the entire managed directory from the backup, then run `doctor` from the old source directory.

### Uninstall

Run the preview first. Run the second command only if you want to uninstall. The installer preserves files outside its managed set and content outside the marked entry blocks.

```sh
python aw.py uninstall ../my-project --dry-run
```

After checking the preview, run the following separately.

```sh
python aw.py uninstall ../my-project
```

### Customization and evaluation

- Keep real policies outside version control. Supply only reviewed, redacted facts. Examples grant no permissions.
- Run `python bench.py --strict` for an offline preview. Live evaluation uses a signed-in Codex CLI and consumes quota. Use a dedicated test environment with trusted inputs. See [evaluation details in English](SPEC.en.md#evaluation).

## Project and license

[Specification](SPEC.en.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md#contributing) · [Code of conduct](CODE_OF_CONDUCT.md) · [Security](SECURITY.md)

Agents still need host permissions and approvals. This repository has no deployment executor.

The code and accompanying documentation use the [MIT License](LICENSE). Retain the copyright and permission notices when redistributing copies or substantial portions.

## Acknowledgements

We thank the following open-source projects for ideas that shaped this specification.

- [Matt Pocock's Skills](https://github.com/mattpocock/skills) inspired us to start with user needs and define module responsibilities and acceptance criteria.
- [Ponytail](https://github.com/DietrichGebert/ponytail) encouraged us to simplify and reuse existing solutions before adding complexity.
- [ECC](https://github.com/affaan-m/ECC) informed our risk checks for Java development and code review.

This project is independently maintained. References to clients and projects describe integrations and sources of inspiration. They imply no affiliation or endorsement.
