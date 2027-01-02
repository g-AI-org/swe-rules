# Software engineering rules

Follow the target repository's instructions. Resolve links from this file.
Read only the guide sections required for your assignment.

- Preserve other people's work. Keep credentials and personal data private.
- When someone reports an error, [look up the event](docs/testing.html#error-events)
  in the authorized environment before asking them to copy details.
- Prefer direct work. Minimize workers, context and total cost for the
  required quality, privacy and tools. An assigned worker reads its brief
  and relevant project rules. Skip account and model selection unless
  actually choosing a model.
- **Before choosing any session or worker**, including a top-level thread,
  follow the [budget guide](docs/models-and-agents.html#selection) and check
  the current [best-llm](https://github.com/g-AI-org/best-llm) ranking in
  `g-ai/best-llm`. Default to Gemini Helium for ordinary work when the
  policy is unavailable. Never inherit a
  premium model by omission. Evidence and scope-specific authorization are
  required for escalation.
- Verify the live catalog and, on T3, run `t3 usage limits` on the server.
  Set the provider instance and model explicitly. Use `auto` when supported.
  Give each worker only its [role, task and model context](docs/models-and-agents.html#context).
- When a worker would benefit from live feedback, pause before dispatch and
  [offer the user a direct conversation](docs/models-and-agents.html#dialogue).
  Honor an existing choice. Workers may ask the user directly when helpful.
- Push, publish, deploy, rewrite published history or change repository settings only when the user explicitly requests that action.

## Task guides

| Task | Guide |
| --- | --- |
| Choose a model, scope a high-reasoning session or delegate | [Model and agent budget](docs/models-and-agents.html) |
| Find the owner, handle files or secrets, resume work, write docs | [Working in a repository](docs/workflow.html) |
| Reuse code, prepare data, optimize or handle failures | [Code and performance](docs/engineering.html) |
| Build, run a VM or measure resource use | [Builds and virtual machines](docs/builds.html) |
| Design controls, cards, help or camera input | [User interfaces](docs/interfaces.html) |
| Check a change, run a server, collect feedback or reproduce a bug | [Testing and feedback](docs/testing.html) |
| Commit, review, license, version, push or deploy | [Contributions and releases](docs/releases.html) |

## Application updates

For macOS apps, see [choosing an updater](docs/releases.html#macos-updates).
