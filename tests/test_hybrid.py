"""Run with NODE_PATH pointing at a trusted node_modules containing TypeScript."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/jxhnny-dev/scripts/hybrid.cjs"


class Hybrid(unittest.TestCase):
    def test_removed_literal_read_with_shared_consumers(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            def git(*args):
                subprocess.run(["git", "-c", "user.name=Fixture", "-c",
                                "user.email=test@example.invalid", *args], cwd=root, check=True)

            git("init", "-q")
            (root / "labels.ts").write_text(
                "export const labels = {dropped:1, shared:2, moved:3, idle:4}")
            imports = "import {labels} from './labels'; "
            page = root / "page.ts"
            page.write_text(imports + "show(labels['dropped'], labels['shared'], labels.moved)")
            (root / "other.ts").write_text(imports + "show(labels.shared)")
            git("add", ".")
            git("commit", "-qm", "before")
            page.write_text(imports + "show(labels['moved'])")
            git("commit", "-qam", "after")
            output = subprocess.check_output(
                ["node", SCRIPT, "HEAD~", "HEAD", "--json"], cwd=root, text=True)
            self.assertEqual(json.loads(output)["candidates"], [
                "No remaining direct property read: page.ts:1 labels['dropped'] → labels.ts:1 count 1"
            ])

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
