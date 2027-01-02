"""Generate a small, read-only agent brief. No provider, network or transcript access."""

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
POLICY = ROOT.parent / "best-llm"
ROLES = {
    "worker": "Stay inside the assignment. Return decisions, results, checks and blockers to the coordinator.",
    "coordinator": (f"Minimize worker count. Before any launch, follow {ROOT}/docs/models-and-agents.html#selection, "
                    "check the current g-ai/best-llm ranking, live catalog and t3 usage limits. "
                    "Set the provider and model explicitly. Verify what actually launched."),
    "direct": "Use the owning repository and verify the requested outcome directly.",
}

# A task maps to one focus and the smallest useful set of guide sections.
TASKS = {
    "general": ("", "Identify the deliverable and load only the project instructions it needs."),
    "coordination": ("models-and-agents.html#context", "Separate independent scopes and integrate each result once."),
    "routine_implementation": ("engineering.html#ownership", "Find the owning module and check the changed behavior."),
    "error_report": ("testing.html#error-events", "Run the host's latest error lookup in the authorized environment before asking for details. Correlate the event with logs, verify the cause and propose a fix."),
    "routine_debugging": ("engineering.html#failures", "Reproduce the failure, isolate the cause and add a regression check."),
    "ui": ("interfaces.html", "Check the real interaction and its visual result at relevant screen sizes."),
    "testing": ("testing.html", "Run focused checks and distinguish regressions from known baseline failures."),
    "documentation": ("workflow.html#docs", "Verify claims, paths and links against the current checkout."),
    "research": ("workflow.html#privacy", "Check current primary sources, date claims and separate verified facts from open questions."),
    "planning": ("workflow.html#start", "Identify the decision, constraints, dependencies and acceptance criteria."),
    "independent_review": ("releases.html#commits", "Report reproducible findings with impact, location and missing coverage."),
    "security_review": ("workflow.html#privacy", "Check trust boundaries, least privilege and redaction using safe fixtures."),
    "complex_reasoning": ("engineering.html#ownership", "Test competing explanations against evidence and give a verifiable decision."),
    "release": ("releases.html#publishing", "Verify the intended branch, remote, scope and explicit authorization."),
}
ALIASES = {
    "ci": "testing", "scaffolding": "routine_implementation",
    "cross_repository_integration": "routine_implementation", "full_stack": "routine_implementation",
    "research_and_implementation": "research", "multidisciplinary_work": "planning",
    "architecture": "complex_reasoning", "exceptional_reasoning": "complex_reasoning",
    "complex_implementation": "routine_implementation", "deep_debugging": "routine_debugging",
    "difficult_refactoring": "routine_implementation", "systems_programming": "routine_implementation",
    "exceptional_implementation": "routine_implementation",
}
DIALOGUE = {
    "worker": {
        "auto": "If live feedback would help, pause that step and offer to discuss it directly with the user here where supported.",
        "direct": ("Discuss decisions directly with the user in this thread. Show the relevant result, ask one concrete "
                   "question, wait on the affected step and iterate here. Share decisions with the coordinator."),
        "coordinator": "The user wants one contact. Send decisions needing input and concise options to the coordinator.",
    },
    "coordinator": {
        "auto": ("Before dispatch, consider direct feedback. When useful, pause and ask whether the user wants to "
                 "work with the worker directly or stay here. Honor existing choices and pass the preference on."),
        "direct": "Share the interactive worker link promptly. Let the worker handle feedback. Own integration and verification.",
        "coordinator": "Keep user questions here. Pass decisions to the worker and own verification and integration.",
    },
}
HEADER = re.compile(r"^\[(direct|worker|coordinator) ([a-z_]+)(?: (direct|coordinator))?\](?:\s|$)")


def profile_hint(model, role, task, policy=POLICY):
    """Hints never select a model. Match only known IDs, labels and effort suffixes."""
    if not isinstance(model, str) or not model:
        return ""
    try:
        data = json.loads((policy / "profiles.json").read_text(encoding="utf-8"))
        models = json.loads((policy / "policy.json").read_text(encoding="utf-8"))["models"]
        name = re.sub(r"-(?:low|medium|high|xhigh|max)$", "", model.casefold())
        for key, profile in data.items():
            if name in (*profile["ids"], models[key]["display_name"].casefold()):
                if role == "coordinator":
                    hint = profile.get("coordinator", "")
                elif task in models[key]["roles"]:
                    hint = profile["focus"]
                else:
                    return ""
                return hint if isinstance(hint, str) and len(hint) <= 250 else ""
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return ""


def brief(role, task, model="", policy=POLICY, dialogue="auto"):
    guide, focus = TASKS[ALIASES.get(task, task)]
    mode = f" {dialogue}" if role in DIALOGUE and dialogue != "auto" else ""
    lines = [f"[{role} {task}{mode}]", ROLES[role], focus]
    if role in DIALOGUE:
        lines.append(DIALOGUE[role][dialogue])
    hint = profile_hint(model, role, task, policy)
    if hint:
        lines.append(hint)
    if guide:
        lines.append(f"See {ROOT}/docs/{guide}")
    return "\n".join(lines)


def scope(prompt):
    """Explicit assignment tags win. Free-text guesses only affect reading suggestions."""
    if prompt.startswith("[T3 Code:") and "\n" in prompt:
        prompt = prompt.partition("\n")[2].lstrip()
    header = HEADER.match(prompt)
    if header and (header[2] in TASKS or header[2] in ALIASES):
        return header[1], header[2], header[3] or "auto"
    first = prompt[:600].casefold()
    actor = re.search(r"\b(?:worker|assigned to you|orchestrator|coordinator|coordinate workers)\b", first[:160])
    if actor and actor.group() in {"orchestrator", "coordinator", "coordinate workers"}:
        return "coordinator", "coordination", "auto"
    role = "worker" if actor else "direct"
    for words, task in (
        ("research|feasibility|investigate options|compare alternatives", "research"),
        ("security review", "security_review"),
        ("review|audit", "independent_review"),
        (r"(?:got|get|getting|seeing|saw|hit|had|reported) (?:a |an |the |this |another )?(?:status |http |[45]\d\d )?error|error (?:event|id|report)|last error", "error_report"),
        ("debug|regression|reproduce|bug", "routine_debugging"),
        ("test|tests|testing|verify", "testing"),
        ("documentation|docs|readme", "documentation"),
        ("ui|layout|interface|styles", "ui"),
        ("implement|implementation|coding|refactor|fix", "routine_implementation"),
    ):
        if re.search(r"\b(?:" + words + r")\b", first):
            return role, task, "auto"
    return role, "general", "auto"


def session_start(event):
    if event.get("hookEventName") != "SessionStart":
        return {}
    prompt = event.get("lastUserInput") or ""
    if not isinstance(prompt, str) or not prompt.strip():
        return {}
    role, task, dialogue = scope(prompt.lstrip())
    text = brief(role, task, event.get("modelName"), dialogue=dialogue)
    if text in prompt[:2000]:
        return {}
    return {"injectSteps": [{"systemMessage": {"systemMessage": text}}]}


def main():
    if sys.argv[1:] == ["--session-start"]:
        try:
            result = session_start(json.load(sys.stdin))
        except (ValueError, AttributeError, TypeError, KeyError):
            result = {}
        print(json.dumps(result))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=ROLES)
    parser.add_argument("task", choices=sorted(TASKS.keys() | ALIASES.keys()))
    parser.add_argument("--model", default="", help="Verified model ID for context only")
    parser.add_argument("--dialogue", choices=("auto", "direct", "coordinator"), default="auto",
                        help="Carry the user's feedback preference into this assignment")
    args = parser.parse_args()
    print(brief(args.role, args.task, args.model, dialogue=args.dialogue))


if __name__ == "__main__":
    main()
