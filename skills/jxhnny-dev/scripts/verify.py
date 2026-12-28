"""Check an inspected Vite revision in a disposable tree with local dependencies."""
import argparse
import concurrent.futures
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

sys.dont_write_bytecode = True
from review import git, resolve


def export(revision, folder, modules):
    folder.mkdir()
    with tempfile.TemporaryFile() as archive:
        subprocess.run(["git", "archive", "--format=tar", revision], stdout=archive, check=True)
        archive.seek(0)
        with tarfile.open(fileobj=archive) as source:
            source.extractall(folder, filter="data")
    (folder / "node_modules").symlink_to(modules, target_is_directory=True)


def run(label, folder, cmd, display=False):
    with tempfile.TemporaryFile() as log:
        try:
            result = subprocess.run(cmd, cwd=folder, stdout=log, stderr=subprocess.STDOUT,
                                    timeout=180, stdin=subprocess.DEVNULL)
        except (OSError, subprocess.TimeoutExpired) as error:
            print(label, error)
            return False
        success = result.returncode == 0
        print(label, "passed" if success else f"failed ({result.returncode})")
        if display or not success:
            size = log.tell()
            log.seek(max(0, size - 4000))
            if size > 4000:
                print("Showing final 4000 bytes")
            print(log.read().decode(errors="replace").strip())
        return success


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--merge", help="build the verified merge instead of the head")
    parser.add_argument("--scenario", type=Path, help="trusted local Node script, receives candidate and base dist paths")
    args = parser.parse_args()
    scenario = args.scenario.resolve(strict=True) if args.scenario else None
    os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
    base, head = resolve(args.base), resolve(args.head)
    candidate = resolve(args.merge) if args.merge else head
    if args.merge and git("show", "-s", "--format=%P", candidate).decode().split() != [base, head]:
        parser.error("unexpected merge parents")
    modules = Path.cwd() / "node_modules"
    if not modules.is_dir() or not hasattr(tarfile, "data_filter"):
        parser.error("requires installed node_modules and Python with tarfile.data_filter")
    start = git("merge-base", base, head).decode().strip()
    changed = git("diff", "--name-only", "--diff-filter=ACMRT", "-z", start, head, "--")
    print("Testing", candidate)
    with tempfile.TemporaryDirectory(prefix="jxhnny-verify-") as temp:
        tree = Path(temp) / "candidate"
        prior = Path(temp) / "base"
        export(candidate, tree, modules)
        files = [os.fsdecode(f) for f in changed.split(b"\0") if f.endswith(
            (b".ts", b".tsx", b".js", b".jsx", b".mts", b".mjs", b".cts", b".cjs"))]
        checks = {
            "diff": (Path.cwd(), ["git", "diff", "--check", start, head]),
            "typescript": (tree, ["node_modules/.bin/tsc", "-b"]),
            "build": (tree, ["node_modules/.bin/vite", "build"]),
        }
        if args.merge:
            checks["merge-diff"] = (Path.cwd(), ["git", "diff", "--check", base, candidate])
        if files:
            checks[f"eslint[{len(files)}]"] = (tree, ["node_modules/.bin/eslint", "--", *files])
        if scenario:
            export(base, prior, modules)
            checks["baseline-build"] = (prior, ["node_modules/.bin/vite", "build"])
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            pending = {key: pool.submit(run, key, *spec) for key, spec in checks.items()}
            results = {key: job.result() for key, job in pending.items()}
        if scenario and results["build"] and results["baseline-build"]:
            results["browser"] = run("browser", tree, ["node", str(scenario),
                                      str(tree / "dist"), str(prior / "dist")], display=True)
        return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
