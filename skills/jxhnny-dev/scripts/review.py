"""Prepare a bounded review packet from verified local Git refs or working changes."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", "--no-pager", *args])


def resolve(ref):
    return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()


def working_digest(head, untracked):
    # Include the index separately, even when the worktree cancels a staged edit.
    digest = hashlib.sha256(head.encode())
    digest.update(git("ls-files", "--stage", "-z"))
    digest.update(git("diff", "--no-ext-diff", "--no-textconv", "--binary", head, "--"))
    for name in untracked:
        path = Path(os.fsdecode(name))
        digest.update(name + b"\0")
        digest.update(str(path.lstat().st_mode).encode() + b"\0")
        if path.is_symlink():
            digest.update(hashlib.sha256(os.readlink(name)).digest())
        elif path.is_file():
            content = hashlib.sha256()
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(65536), b""):
                    content.update(block)
            digest.update(content.digest())
        else:
            raise ValueError(f"inspect special untracked entry separately: {path!r}")
    return digest.hexdigest()


def check_remote(pr, branch, head, merge):
    """Verify both live tips in one round trip. Never fetch or move local refs."""
    if pr <= 0:
        raise ValueError("expected a positive PR number")
    pull = f"refs/pull/{pr}/head"
    refs = [pull]
    if branch:
        git("check-ref-format", f"refs/heads/{branch}")
        refs.append(f"refs/heads/{branch}")
    tips = {name: sha for sha, name in
            (line.split() for line in git("ls-remote", "--refs", "origin", *refs).decode().splitlines())}
    if tips.get(pull) != head:
        raise ValueError("remote PR head missing or changed")
    result = {"remote_head_verified": True}
    if branch:
        tip = tips.get(refs[1])
        if not tip:
            raise ValueError("target branch missing")
        result["branch_tip"] = tip
        status = subprocess.run(["git", "merge-base", "--is-ancestor", merge, tip],
                                stderr=subprocess.DEVNULL).returncode
        result["merge_in_branch"] = {0: True, 1: False}.get(status, "unknown: fetch tip")
    return result


def file_window(patch, window):
    # Split the actual patch so renames, modes and binary entries keep their boundaries.
    files = re.split(rb"(?m)(?=^diff --git )", patch)[1:]
    first, last = window
    if first < 1 or last < first or first > len(files):
        raise ValueError("invalid file range")
    last = min(last, len(files))
    print(f"Files {first}-{last}/{len(files)}")
    return b"".join(files[first-1:last])


def summarize(stats, limit=12):
    """Bound inventory output, counting renames once under their new path."""
    parts = iter(stats.split(b"\0"))
    groups = {}
    totals = [0, 0, 0, 0]
    for row in parts:
        if not row:
            continue
        added, deleted, path = row.split(b"\t", 2)
        if not path:
            next(parts)
            path = next(parts)
        directory = os.fsdecode(path).split("/")[:-1]
        group = "/".join(directory[:3]) or "."
        counts = [1, int(added) if added.isdigit() else 0,
                  int(deleted) if deleted.isdigit() else 0, int(added == b"-")]
        bucket = groups.setdefault(group, [0, 0, 0, 0])
        for i, value in enumerate(counts):
            bucket[i] += value
            totals[i] += value
    ranked = sorted(groups.items(), key=lambda item: (-sum(item[1][1:3]), -item[1][0], item[0]))
    return {"columns": ["files", "added", "deleted", "binary"], "total": totals,
            "top_directories": dict(ranked[:limit]), "other_directories": max(0, len(groups)-limit)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--local", action="store_true")
    target.add_argument("--merge", help="verified PR merge ref with exactly two parents")
    target.add_argument("--base", help="base ref for comparison with --head")
    parser.add_argument("--head", help="expected head for --merge, required for --base")
    parser.add_argument("--summary", action="store_true", help="bounded committed inventory by directory")
    parser.add_argument("--overview", action="store_true")
    parser.add_argument("--pr", type=int, help="check GitHub PR head against origin")
    parser.add_argument("--branch", help="also check merge ancestry against origin branch")
    parser.add_argument("--files", nargs=2, type=int, metavar=("FIRST", "LAST"),
                        help="inclusive 1-based file range of a committed patch")
    parser.add_argument("--path", action="append", default=[], help="literal repo-relative path")
    parser.add_argument("--limit", type=int, default=18000, help="maximum patch bytes")
    args = parser.parse_args()
    if args.summary and (args.local or args.files or args.overview):
        parser.error("--summary requires a committed comparison without --files or --overview")
    if args.files and (args.local or args.path or args.overview):
        parser.error("--files requires a full committed comparison")
    if args.branch and (not args.merge or args.pr is None):
        parser.error("--branch requires --merge and --pr")
    if args.local and args.pr is not None:
        parser.error("--pr requires a committed comparison")
    if args.limit < 1 or (args.base and not args.head) or (args.local and args.head):
        parser.error("check ref combination and positive byte limit")
    os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
    paths = [":(literal)" + name for name in args.path]
    metadata = {}
    merge = None
    if args.local:
        base = head = resolve("HEAD")
        untracked = git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0")[:-1]
        metadata["diff_digest"] = working_digest(head, untracked)
        metadata["untracked_read_separately"] = [os.fsdecode(p) for p in untracked]
        comparisons = [("staged", ["--cached", head]), ("unstaged", [])]
    else:
        if args.merge:
            merge = resolve(args.merge)
            parents = git("show", "-s", "--format=%P", merge).decode().split()
            if len(parents) != 2:
                raise ValueError("expected a two-parent merge")
            base, head = parents
            if args.head and head != resolve(args.head):
                raise ValueError("merge ref head mismatch, refresh metadata before reviewing")
            metadata["merge"] = merge
            metadata["same_tree"] = git("rev-parse", merge + "^{tree}") == git("rev-parse", head + "^{tree}")
        else:
            base, head = resolve(args.base), resolve(args.head)
        bases = git("merge-base", "--all", base, head).decode().split()
        if len(bases) != 1:
            raise ValueError("ambiguous merge base, inspect manually")
        metadata["merge_base"] = bases[0]
        comparisons = [("changes", [bases[0], head])]
    if args.pr is not None:
        metadata.update(check_remote(args.pr, args.branch, head, merge))
    print(json.dumps(dict(base_sha=base, head_sha=head, **metadata), ensure_ascii=True))
    remaining = args.limit
    for label, revisions in comparisons:
        options = ["--no-color", "--no-ext-diff", "--no-textconv", *revisions, "--", *paths]
        if args.summary:
            stats = git("diff", "--numstat", "-z", *options)
            print(json.dumps(summarize(stats)))
            continue
        stats = git("diff", "--numstat", *options)
        if not stats:
            continue
        print(label)
        # A large change cannot fit even before context and filenames are included.
        changed = sum(int(n) for row in stats.splitlines()
                      for n in row.split(b"\t", 2)[:2] if n.isdigit())
        if not args.overview and (args.files or 2 * changed <= remaining):
            patch = git("diff", "-U1", "--no-prefix", *options)
            if args.files:
                patch = file_window(patch, args.files)
                if len(patch) > remaining:
                    raise ValueError(f"range needs {len(patch)} bytes, narrow --files or increase --limit")
            if len(patch) <= remaining:
                remaining -= len(patch)
                in_hunk = False
                for line in patch.split(b"\n"):
                    if line.startswith(b"diff --git "):
                        in_hunk = False
                        names = line[len(b"diff --git "):]
                        mid = len(names) // 2
                        if names[mid:mid+1] == b" " and names[:mid] == names[mid+1:]:
                            line = b"File: " + names[:mid]
                    elif line.startswith(b"@@ "):
                        in_hunk = True
                    elif not in_hunk and line.startswith((b"index ", b"--- ", b"+++ ")):
                        continue
                    print(line.decode(errors="replace"))
                continue
        if not args.overview:
            print("Patch omitted: inspect individual files with --path or expand the limit.")
        print(stats.decode(errors="replace").rstrip())


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
