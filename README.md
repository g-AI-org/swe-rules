# Shared software engineering rules

[AGENTS.md](AGENTS.md) is the index of current guides. Link to it from an
organization's agent instructions and keep project-specific decisions with
the project. A component's own guide remains the source for its API and conventions.

## Agent context

Keep repository entry points short. Link to the shared rules and keep
task-specific detail in the owning guides. Claude clients can import the
local index with `@AGENTS.md` in `CLAUDE.md`. See the
[selection and context guide](docs/models-and-agents.html#selection).
The sibling [best-llm](https://github.com/g-AI-org/best-llm) checkout supplies
current rankings and model profiles. Without it, the context generator still
provides role and task guidance.

For a new workspace, clone the two repositories side by side.

```sh
git clone https://github.com/g-AI-org/swe-rules.git g-ai/swe-rules
git clone https://github.com/g-AI-org/best-llm.git g-ai/best-llm
cd g-ai/swe-rules
```

To preview a worker brief without starting a model, run
`python3 context.py worker ui --model gemini-helium --dialogue direct`.
Use the [feedback procedure](docs/models-and-agents.html#dialogue) to
choose a conversation path. Run `python3 -m unittest discover` to test
brief selection, privacy, guide links and offline fallbacks.

For sibling checkouts under `~/gh`, the shared entry point is
`~/gh/g-ai/swe-rules/AGENTS.md`. The UI guide links to
[g-AI-org/ui](https://github.com/g-AI-org/ui) (sibling checkout `g-ai/ui`), and
the versioning guide links to
[g-AI-org/versioning](https://github.com/g-AI-org/versioning) (sibling checkout
`g-ai/versioning`).
