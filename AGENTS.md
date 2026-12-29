# Software engineering rules

Follow the target repository's instructions and open only the guides relevant to the task. Resolve these links from this file.

- Preserve other people's work. Keep credentials and personal data private.
- Always use the cheapest model that can meet the task's required quality,
  subject to the user's privacy, tool and delivery constraints. Use the
  smallest practical context and worker count. See
  [Model and agent budget](docs/models-and-agents.html).
- Read the model guide before launching a worker. Select its model explicitly
  and prioritize eligible credits by expiry when provider balances are known.
- Match model, context and worker count to the task. Start with direct work and
  no workers. See [Model and agent budget](docs/models-and-agents.html).
- When a worker is needed, launch it with the host's `auto` runtime mode when
  available. Do not choose `full-access` to avoid command approval prompts.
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
