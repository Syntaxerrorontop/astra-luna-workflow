# Astra–Luna Workflow

An open-source Codex skill for separating expensive architectural reasoning from implementation using native subagents. Built for developers who want a repeatable plan → implement → review cycle without a separate orchestration service.

**Status:** Initial release (v0.1.0). No adoption or performance claims are made. The configuration and installer are tested offline; live model execution depends on your Codex client and account.

## Architecture

```mermaid
flowchart TD
  U[User task] --> O[Luna orchestrator · medium]
  O --> P[Astra planner · xhigh]
  P --> O
  O --> I[Luna implementer · xhigh]
  I --> O
  O --> R[Astra reviewer · high]
  R --> O
  O -->|Actionable findings, max two repair rounds| I
  O -->|Verified or limitations reported| F[Final result]
```

| Role | Model ID | Reasoning | Responsibility |
| --- | --- | --- | --- |
| Orchestrator | `gpt-6-luna` | `medium` | Dispatch, wait, consolidate |
| Planner | `gpt-6.2-astra` | `xhigh` | Inspect, design, define acceptance criteria |
| Implementer | `gpt-6-luna` | `xhigh` | Edit, test, repair |
| Reviewer | `gpt-6.2-astra` | `high` | Independently inspect changes |

Only the implementer is instructed to edit project files. All agents inherit the parent permission policy; read-only role instructions are not a security sandbox. Sequential phases and bounded repair loops reduce avoidable work, but savings and quality are not guaranteed. Usage remains subject to your provider and plan.

## Installation

Requirements: Python 3.11+, a recent Codex client with native custom subagents, and access to the configured models. Linux/macOS supported by the shell launcher; the Python installer can also install files on Windows. No external Python packages, API keys, services or network downloads are needed by the installer.

From the extracted repository:

```sh
python3 scripts/install.py
```

This copies the skill into `~/.agents/skills/astra-luna-workflow` and the three custom agents into `${CODEX_HOME:-~/.codex}/agents`. It does not modify `config.toml` or enable permissive sandbox modes. If native agents were explicitly disabled in your settings, enable them yourself if permitted. Existing different files are not overwritten.

For automatic routing of substantial coding tasks in every project, opt in:

```sh
python3 scripts/install.py --auto
```

This appends a marked instruction block to `${CODEX_HOME:-~/.codex}/AGENTS.md`, preserving existing text. Restart Codex after installing. Project-specific and managed instructions remain authoritative. If `AGENTS.override.md` takes precedence, add the instructions there manually after reviewing them.

## Usage

Start the included launcher from your project directory (replace the path with the actual extracted repository path):

```sh
/path/to/astra-luna-workflow/scripts/codex-astra-luna
```

Or launch Codex directly:

```sh
codex --model gpt-6-luna -c 'model_reasoning_effort="medium"'
```

In the session:

```text
$astra-luna-workflow Add pagination to the API while maintaining compatibility and add regression tests.
```

With `--auto`, substantial coding tasks can trigger the skill without typing its name. Explicit invocation is preferred for predictable routing. Trivial questions and simple edits are intentionally excluded from automatic delegation. A skill cannot switch the root session's model by itself; use the launcher or select Luna / Medium in the client. If a custom model is unavailable, the workflow reports the failure rather than silently switching models.

## Verify / uninstall

```sh
python3 scripts/install.py --check
python3 -m unittest discover -s tests -v
python3 scripts/install.py --uninstall
```

`--check` compares installed files with this release. Uninstall removes only unchanged package files and the exact optional managed block; modified files are left untouched. If updating, uninstall the old release first or manually reconcile edited files. To use different models, edit the installed agent TOMLs and select the parent model manually; the check will report those intentional differences.

## Limitations

This is instruction-based orchestration, not a deterministic execution engine. The client decides how to execute skill instructions. Inspect agent threads and test output before trusting results. No live Codex session has been run as part of this release's offline tests. Model availability varies by account/client. No quota bypass, private APIs, credential access, or billing modifications are included. See [manual smoke test](docs/smoke-test.md).

## Contributing

Issues and improvements are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Please include reproducible examples and distinguish observed behavior from expected behavior.

## References

- [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [Skill discovery](https://learn.chatgpt.com/docs/build-skills)
- [Configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)
- [Model catalog](https://developers.openai.com/api/docs/models)

Independent project; not affiliated with or endorsed by OpenAI or Anthropic. MIT licensed.
