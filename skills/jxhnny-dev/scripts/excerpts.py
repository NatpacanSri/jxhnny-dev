"""Show deduplicated numbered Git source ranges for targeted verification."""
import argparse
import subprocess
import sys
from pathlib import PurePosixPath

sys.dont_write_bytecode = True
from review import git, resolve


def ranges(specs):
    files = {}
    for spec in specs:
        path, _, value = spec.rpartition(":")
        start, _, stop = value.partition("-")
        if not path or PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts:
            raise ValueError("expected repo-relative PATH:LINE or PATH:START-END")
        first, last = int(start), int(stop or start)
        if first < 1 or first > last:
            raise ValueError("invalid range")
        files.setdefault(path, []).append((first, last))
    return files


def excerpts(commit, specs, context=2, limit=8000):
    output = []
    for path, spans in ranges(specs).items():
        raw = git("cat-file", "blob", commit + ":" + path)
        if b"\0" in raw:
            raise ValueError("binary file: " + path)
        lines = raw.decode(errors="replace").splitlines()
        output.append(path)
        shown = 0
        for first, last in sorted(spans):
            if last > len(lines):
                raise ValueError(f"{path} has only {len(lines)} lines")
            for n in range(max(1, first-context, shown+1), min(len(lines), last+context)+1):
                output.append(f"{n} {lines[n-1]}")
                shown = n
    text = "\n".join(output)
    if len(text.encode()) > limit:
        raise ValueError(f"requested {len(text.encode())} bytes, narrow ranges or raise --limit")
    return text


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ref")
    parser.add_argument("ranges", nargs="+")
    parser.add_argument("--context", type=int, default=2)
    parser.add_argument("--limit", type=int, default=8000)
    args = parser.parse_args()
    if args.context < 0 or args.limit < 1:
        parser.error("invalid context or byte limit")
    try:
        print(excerpts(resolve(args.ref), args.ranges, args.context, args.limit))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
