"""Portable checks. The shared rules also work without a sibling policy checkout."""

import json
from pathlib import Path
import tempfile
import unittest

from context import ALIASES, ROOT, ROLES, TASKS, brief, scope, session_start


class ContextTests(unittest.TestCase):
    def setUp(self):
        build = ROOT / "build"
        build.mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=build)
        self.addCleanup(temp.cleanup)
        self.policy = Path(temp.name)
        models = {"tiny": {"display_name": "Tiny", "roles": ["testing", "research"]},
                  "deep": {"display_name": "Deep", "roles": ["testing"]}}
        profiles = {"tiny": {"ids": ["small-id"], "focus": "Check the example.", "coordinator": "Keep scope narrow."},
                    "deep": {"ids": ["large-id"], "focus": "Compare the edge cases."}}
        (self.policy / "policy.json").write_text(json.dumps({"models": models}))
        (self.policy / "profiles.json").write_text(json.dumps(profiles))

    def test_model_and_task_both_affect_context(self):
        test = brief("worker", "testing", "small-id-high", self.policy)
        research = brief("worker", "research", "Tiny", self.policy)
        deep = brief("worker", "testing", "large-id", self.policy)
        self.assertIn("Check the example.", test)
        self.assertIn("Compare the edge cases.", deep)
        self.assertIn("primary sources", research)
        self.assertNotIn("testing.html", research)
        self.assertNotIn("workflow.html", test)
        self.assertNotIn("usage limits", test)
        self.assertNotIn("Compare the edge cases.", brief("worker", "research", "Deep", self.policy))

    def test_coordinators_get_routing_not_coding(self):
        text = brief("coordinator", "coordination", "Tiny", self.policy)
        for part in ("Keep scope narrow.", "usage limits", "best-llm", "pause and ask"):
            self.assertIn(part, text)
        self.assertNotIn("Check the example.", text)

    def test_no_policy_checkout_or_unknown_model(self):
        expected = brief("worker", "testing", "", self.policy)
        self.assertEqual(brief("worker", "testing", "small-id-extra", self.policy), expected)
        self.assertEqual(brief("worker", "testing", "Tiny", self.policy / "absent"), expected)
        (self.policy / "profiles.json").write_text("{")
        self.assertEqual(brief("worker", "testing", "Tiny", self.policy), expected)

    def test_direct_and_relayed_conversations(self):
        direct = brief("worker", "ui", dialogue="direct")
        relayed = brief("worker", "ui", dialogue="coordinator")
        self.assertIn("directly with the user", direct)
        self.assertIn("wait on the affected step", direct)
        self.assertIn("one contact", relayed)
        self.assertNotIn("directly with the user", relayed)
        self.assertIn("worker link", brief("coordinator", "coordination", dialogue="direct"))
        self.assertNotIn("pause and ask", brief("coordinator", "coordination", dialogue="coordinator"))

    def test_tags_round_trip_through_t3_prefix(self):
        for role in ("coordinator", "worker"):
            for choice in ("direct", "coordinator", "auto"):
                prompt = "[T3 Code: synthetic handoff]\n\n" + brief(role, "ui", dialogue=choice)
                self.assertEqual(scope(prompt), (role, "ui", choice))
                self.assertEqual(session_start({"hookEventName": "SessionStart", "lastUserInput": prompt}), {})

    def test_bounded_task_inference(self):
        self.assertEqual(scope("You are a worker. Ask your coordinator about the UI."), ("worker", "ui", "auto"))
        self.assertEqual(scope("You are an orchestrator. Start one worker."), ("coordinator", "coordination", "auto"))
        self.assertEqual(scope("[worker research direct] UI testing"), ("worker", "research", "direct"))
        self.assertEqual(scope("Check this"), ("direct", "general", "auto"))

    def test_error_reports_start_with_private_lookup(self):
        for prompt in ("hey i got a error", "I'm seeing an error", "I hit a 503 error", "last error"):
            self.assertEqual(scope(prompt), ("direct", "error_report", "auto"))
        event = {"hookEventName": "SessionStart", "lastUserInput": "Got an error with private detail"}
        result = json.dumps(session_start(event))
        self.assertIn("latest error lookup", result)
        self.assertNotIn("private detail", result)
        self.assertEqual(scope("Implement a generic error handler")[1], "routine_implementation")

    def test_hook_never_echoes_private_material(self):
        event = {"hookEventName": "SessionStart", "modelName": "unknown-secret-model",
                 "lastUserInput": "[worker testing direct] user-secret", "transcriptPath": "secret-file"}
        result = json.dumps(session_start(event))
        self.assertNotIn("secret", result)
        self.assertIn("worker testing direct", result)
        self.assertEqual(session_start({"hookEventName": "Stop"}), {})
        self.assertEqual(session_start({"hookEventName": "SessionStart"}), {})

    def test_every_role_and_guide(self):
        for task in TASKS.keys() | ALIASES.keys():
            for role in ROLES:
                self.assertLess(len(brief(role, task)), 1000)
            guide, _ = TASKS[ALIASES.get(task, task)]
            if guide:
                file, _, section = guide.partition("#")
                content = (ROOT / "docs" / file).read_text()
                if section:
                    self.assertIn(f'id="{section}"', content)


if __name__ == "__main__":
    unittest.main()
