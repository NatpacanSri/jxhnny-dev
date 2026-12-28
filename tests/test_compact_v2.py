import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/jxhnny-dev/scripts"))
from unittest.mock import patch
import excerpts
import history
import review
import usage


class CompactV2(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "snapshot.json"
        self.data = dict(revision=1, base_sha="a"*40, head_sha="b"*40,
                         findings=[dict(id=1, status="open", path="foo.ts", line=7, verify="internal"),
                                   dict(id=2, status="fixed"), dict(id=3, status="open"),
                                   dict(id=4, status="open", thread_id="existing")])
        self.path.with_suffix(".md").write_text("## 1. Test\n\n**ร่างคอมเมนต์**\n\n> first\n> second\n")

    def test_handoff(self):
        result = history.handoff(self.path, self.data, [1, 1, 2, 3, 4], 1, "b"*40)
        self.assertEqual(result["comments"], [dict(id=1, path="foo.ts", line=7, draft="first\nsecond")])
        self.assertEqual([row["id"] for row in result["skipped"]], [2, 3, 4])
        self.assertNotIn("internal", json.dumps(result))

    def test_handoff_stale(self):
        for revision, head in [(0, "b"*40), (1, "c"*40)]:
            with self.assertRaises(ValueError):
                history.handoff(self.path, self.data, [1], revision, head)

    def test_dispositions(self):
        self.path.write_text(json.dumps(dict(self.data, candidates=["a", "b"])))
        for bad in [[1], [1, 99], [1, ""], [1, True], [1, "2"]]:
            with self.assertRaises(ValueError):
                history.scan_review(self.path, self.data, bad)
        self.assertIn("used dynamically", history.scan_review(self.path, self.data, [1, "used dynamically"]))
        with self.assertRaises(ValueError):
            history.scan_review(self.path, self.data | {"head_sha": "c"*40}, [1, 1])

    def test_excerpts(self):
        with patch.object(excerpts, "git", return_value=b"one\ntwo\nthree\nfour") as read:
            text = excerpts.excerpts("abc", ["foo:2", "foo:2-3"], context=1)
            self.assertEqual(text, "foo\n1 one\n2 two\n3 three\n4 four")
            read.assert_called_once_with("cat-file", "blob", "abc:foo")
            for spec in ["foo:3-1", "foo:9", "../foo:1", "foo:0"]:
                with self.assertRaises(ValueError):
                    excerpts.excerpts("abc", [spec])
            with self.assertRaises(ValueError):
                excerpts.excerpts("abc", ["foo:2"], limit=3)

    def test_summary(self):
        stats = b"1\t2\t\x00old\x00new/foo\x00-\t-\tpic\x00"
        out = review.summarize(stats, 1)
        self.assertEqual(out["total"], [2, 1, 2, 1])
        self.assertEqual(out["other_directories"], 1)
        self.assertIn("new", out["top_directories"])

    def test_team_profile(self):
        self.assertIn("hybrid-compact-v2", usage.TEAM_PROFILES)
