import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/jxhnny-dev"


class ReviewEvidence(unittest.TestCase):
    def test_same_head_changed_target(self):
        with tempfile.TemporaryDirectory() as home:
            def run(command, *args, data=None):
                return subprocess.run(
                    [sys.executable, SKILL / "scripts/history.py", command,
                     "example.invalid/team/demo", "pr:7", *args],
                    input=json.dumps(data), text=True, capture_output=True,
                    env=dict(os.environ, HOME=home))

            base, head = "a"*40, "b"*40
            saved = run("report", data={
                "revision": 0, "base_sha": base, "head_sha": head,
                "findings": [dict(id=1, title="Shared contract", path="page.ts", line=3,
                                  severity="should-fix", status="open")],
                "report": {"verdict": "Approve with Suggestions", "coverage": "Static",
                           "drafts": {"1": "Check the shared consumer."}}})
            self.assertEqual(saved.returncode, 0, saved.stderr)
            args = ("1", "--revision", "1", "--head", head)
            legacy = run("handoff", *args)
            self.assertEqual(legacy.returncode, 0, legacy.stderr)
            self.assertIs(json.loads(legacy.stdout).get("base_verified"), False)
            current = run("handoff", *args, "--base", base)
            self.assertEqual(current.returncode, 0, current.stderr)
            packet = json.loads(current.stdout)
            self.assertTrue(packet["base_verified"])
            self.assertEqual(packet["comments"][0]["draft"], "Check the shared consumer.")
            stale = run("handoff", *args, "--base", "c"*40)
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn("stale base", stale.stderr)
            self.assertEqual(stale.stdout, "")

    def test_review_guidance(self):
        review = (SKILL / "references/review.md").read_text()
        report = (SKILL / "references/report.md").read_text()
        self.assertIn("base and head", review)
        self.assertIn("multi-PR", review)
        self.assertIn("expected", report)
        self.assertIn("observed", report)
        self.assertIn("regression test", report)
