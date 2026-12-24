"""Append or retrieve private review metadata. Only Python's standard library is needed."""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

STATUSES = {"open", "fixed", "partial", "superseded", "accepted", "unverified"}
SEVERITIES = {"must-fix", "should-fix", "suggestion", "debt", "question"}
FIELDS = {"id", "title", "path", "line", "status", "severity", "thread_id", "decision"}
SENSITIVE = re.compile(
    r"://|-----BEGIN |(?:gh[pousr]_|github_pat_|glpat-|sk-)[A-Za-z0-9_-]{12,}"
    r"|(?:authorization|password|token|secret|api[_-]?key)\s*[:=]", re.I
)


def check_text(value, field):
    if not isinstance(value, str) or not value.strip() or len(value) > 300:
        raise ValueError(f"expected short text for {field}")
    if not value.isprintable() or SENSITIVE.search(value):
        raise ValueError(f"remove sensitive or multiline content from {field}")


def validate(data, previous):
    allowed = {"base_sha", "head_sha", "findings", "revision", "saved_at", "diff_digest"}
    if not isinstance(data, dict) or data.keys() - allowed:
        raise ValueError("unexpected snapshot fields")
    revision = data.get("revision", 0)
    if type(revision) is not int or revision != previous["revision"]:
        raise ValueError("stale revision, read latest and reconcile before saving")
    for key in ("base_sha", "head_sha"):
        check_text(data.get(key), key)
        if not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", data[key]):
            raise ValueError(f"{key} requires a full lowercase Git object ID")
    if "diff_digest" in data:
        check_text(data["diff_digest"], "diff_digest")
        if not re.fullmatch(r"[a-f0-9]{64}", data["diff_digest"]):
            raise ValueError("diff_digest requires a SHA-256 hex digest")
    if not isinstance(data.get("findings"), list):
        raise ValueError("findings must be a list")
    ids = set()
    for item in data["findings"]:
        if not isinstance(item, dict) or item.keys() - FIELDS:
            raise ValueError("unexpected finding fields")
        for key in ("id", "line"):
            if type(item.get(key)) is not int or item[key] < 1:
                raise ValueError(f"{key} requires a positive integer")
        if item["id"] in ids:
            raise ValueError("duplicate finding ID")
        ids.add(item["id"])
        for key in ("title", "path", "severity", "status"):
            check_text(item.get(key), key)
        if item["status"] not in STATUSES or item["severity"] not in SEVERITIES:
            raise ValueError("unknown finding status or severity")
        if Path(item["path"]).is_absolute() or ".." in Path(item["path"]).parts:
            raise ValueError("use repository-relative paths")
        for key in ("decision", "thread_id"):
            if key in item:
                check_text(item[key], key)
    if any(item["id"] not in ids for item in previous["findings"]):
        raise ValueError("keep earlier IDs and update their status")


def append(directory, data, revision):
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    filename = directory / f"{revision:012d}.json"
    data["revision"] = revision
    data["saved_at"] = datetime.now(timezone.utc).isoformat()
    with tempfile.NamedTemporaryFile(dir=directory, mode="w", encoding="utf-8") as temp:
        json.dump(data, temp, ensure_ascii=False, indent=2)
        temp.flush()
        os.fsync(temp.fileno())
        # Publish a complete file and fail atomically if another writer got here first.
        os.link(temp.name, filename)
    print(filename)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("save", "latest", "list"))
    parser.add_argument("repo", help="host/owner/repo without scheme or credentials")
    parser.add_argument("target", help="pr:123, mr:456 or a stable local label")
    args = parser.parse_args()
    check_text(args.repo, "repo")
    check_text(args.target, "target")
    if any(c in args.repo for c in "@?#"):
        raise ValueError("use a sanitized repository identifier")
    key = hashlib.sha256(f"{args.repo}\0{args.target}".encode()).hexdigest()
    directory = Path.home() / ".jxhnny-dev" / "history" / key
    files = sorted(directory.glob("[0-9]*.json"))
    if args.command == "list":
        for path in reversed(files):
            print(path)
        return
    previous = {"revision": 0, "findings": []}
    if files:
        previous = json.loads(files[-1].read_text(encoding="utf-8"))
    if args.command == "latest":
        print(json.dumps(previous, ensure_ascii=False, indent=2))
        return
    data = json.load(sys.stdin)
    validate(data, previous)
    append(directory, data, previous["revision"] + 1)


if __name__ == "__main__":
    try:
        main()
    except FileExistsError:
        sys.exit("Concurrent update. Read latest and reconcile before retrying.")
    except (OSError, ValueError) as error:
        sys.exit(str(error))
