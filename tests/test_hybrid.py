"""Run with NODE_PATH pointing at a trusted node_modules containing TypeScript."""
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/jxhnny-dev/scripts/hybrid.cjs"


class Hybrid(unittest.TestCase):
    def test_candidate_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            def run(*args):
                return subprocess.check_output(args, cwd=root, text=True)

            def commit():
                run("git", "add", ".")
                run("git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                    "commit", "-qm", "fixture")

            run("git", "init", "-q")
            (root / "keys.ts").write_text("export const labels = {gone:1, kept:2, idle:3}")
            (root / "old.ts").write_text("use(labels.gone, labels.kept)")
            commit()
            (root / "old.ts").unlink()
            (root / "new file.tsx").write_text("""
                function Panel() {
                  const content = <Desktop/>
                  if (mobile) return <Mobile/>
                  return content
                }
                use(labels['kept'])
            """)
            commit()
            result = run("node", SCRIPT, "HEAD~", "HEAD")
            self.assertIn("labels.gone", result)
            self.assertNotIn("labels.kept", result)
            self.assertNotIn("idle", result)
            self.assertIn("JSX before alternate return", result)
            self.assertEqual(run("git", "status", "--porcelain"), "")
