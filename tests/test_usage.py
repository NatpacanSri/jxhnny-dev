import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/jxhnny-dev/scripts"))
import usage


def turn(key, **extra):
    phase = dict.fromkeys(usage.FIELDS + ("calls", "uncached_input_tokens"), 1)
    phase.update(mode="review", total_tokens=3, input_tokens=2, duration_ms=100)
    return dict(turn_id=key, phases=[phase], model="test", status="complete",
                usage_available=True, counter_reset=False, **extra)


class Teams(unittest.TestCase):
    def setUp(self):
        self.lead = turn("a", profile="balanced")
        self.worker = turn("b", parent_turn_id="a", parent_phase=0, role="reader")

    def test_legacy_single(self):
        self.assertTrue(next(usage.team_rows([turn("old")]))["complete"])

    def test_team_time_and_tokens(self):
        row, = usage.team_rows([self.worker, self.lead])
        self.assertEqual((row["calls"], row["total_tokens"], row["duration_ms"]), (2, 6, 100))
        self.assertTrue(row["complete"])

    def test_unreliable(self):
        self.assertFalse(next(usage.team_rows([self.lead]))["complete"])
        for key, value in (("status", "pending"), ("status", "aborted"),
                           ("usage_available", False), ("counter_reset", True)):
            row, = usage.team_rows([self.lead, self.worker | {key: value}])
            self.assertFalse(row["complete"])

    def test_cost(self):
        row, = usage.team_rows([self.lead, self.worker])
        usage.estimate(row)
        self.assertIsNone(row["estimated_standard_credits"])
        self.lead["model"] = "gpt-6.3-astra"
        self.worker["model"] = "gpt-6-luna"
        row, = usage.team_rows([self.lead, self.worker])
        usage.estimate(row)
        self.assertAlmostEqual(row["estimated_standard_credits"], 1225.25 / 1e6)

    def test_hybrid(self):
        self.lead["profile"] = "hybrid"
        self.assertFalse(next(usage.team_rows([self.lead]))["complete"])
        row, = usage.team_rows([self.lead, self.worker])
        self.assertEqual(row["profile"], "hybrid")
        self.assertTrue(row["complete"])
        self.assertEqual(row["workers"], 1)

    def test_single_script(self):
        row, = usage.team_rows([turn("solo", profile="single-script")])
        self.assertTrue(row["complete"])
        self.assertEqual(row["workers"], 0)
        self.assertEqual(row["profile"], "single-script")

    def test_compact(self):
        self.lead["profile"] = "hybrid-compact"
        self.assertFalse(next(usage.team_rows([self.lead]))["complete"])
        row, = usage.team_rows([self.worker, self.lead])
        self.assertEqual(row["profile"], "hybrid-compact")
        self.assertTrue(row["complete"])
        self.assertEqual((row["workers"], row["duration_ms"], row["total_tokens"]), (1, 100, 6))

    def test_split(self):
        self.lead["phases"].append(self.lead["phases"][0] | {"mode": "fix-comments"})
        rows = list(usage.team_rows([self.lead, self.worker]))
        self.assertEqual([r["total_tokens"] for r in rows], [6, 3])
        self.assertEqual([r["workers"] for r in rows], [1, 0])


if __name__ == "__main__":
    unittest.main()
