"""Append or retrieve private review metadata. Only Python's standard library is needed."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

STATUSES = {"open", "fixed", "partial", "superseded", "accepted", "unverified"}
SEVERITIES = {"must-fix", "should-fix", "suggestion", "debt", "question"}
FIELDS = {"id", "title", "path", "line", "status", "severity", "thread_id", "decision", "fix_hint", "verify"}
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
        for key in ("decision", "thread_id", "fix_hint", "verify"):
            if key in item:
                check_text(item[key], key)
    if any(item["id"] not in ids for item in previous["findings"]):
        raise ValueError("keep earlier IDs and update their status")


def render_report(repo, target, data, report):
    """The snapshot stays metadata-only. Drafts belong in the private report."""
    if not isinstance(report, dict) or report.keys() - {"verdict", "coverage", "human", "drafts"}:
        raise ValueError("unexpected report fields")
    for key in ("verdict", "coverage", "human"):
        if key != "human" or key in report:
            check_text(report.get(key), key)
    drafts = report.get("drafts", {})
    if not isinstance(drafts, dict) or drafts.keys() - {str(f["id"]) for f in data["findings"]}:
        raise ValueError("unknown draft ID")
    head = data["head_sha"]
    lines = [f"# {repo} · {target}", "", f"**{report['verdict']}**", "",
             f"`{data['base_sha'][:12]}` → `{head[:12]}`"]
    if data.get("diff_digest"):
        lines.append(f"Working diff `{data['diff_digest'][:12]}`")
    for item in data["findings"]:
        number = item["id"]
        anchor = f"{item['path']}:{item['line']}"
        location = f"`{anchor}`"
        if not data.get("diff_digest") and target.startswith(("pr:", "mr:")) and item["status"] in {"open", "partial"}:
            route = "blob" if target.startswith("pr:") else "-/blob"
            url = f"https://{quote(repo, safe='/:')}/{route}/{head}/{quote(item['path'])}#L{item['line']}"
            location = f"[{location}]({url})"
        lines.extend(["", f"## {number}. {item['title']}", "",
                      f"**{item['severity']} · {item['status']}** · {location}"])
        for key in ("verify", "fix_hint", "decision"):
            if item.get(key):
                lines.extend(["", item[key]])
        draft = drafts.get(str(number))
        if draft is not None:
            if not isinstance(draft, str) or not draft.strip() or SENSITIVE.search(draft):
                raise ValueError("invalid draft")
            lines.extend(["", "**ร่างคอมเมนต์**", ""])
            lines.extend("> " + line for line in draft.strip().splitlines())
    if report.get("human"):
        lines.extend(["", "## จุดที่อยากให้คุณดูซ้ำ", "", report["human"]])
    lines.extend(["", "## ขอบเขตการตรวจ", "", report["coverage"], ""])
    return "\n".join(lines)


def append(directory, data, revision, markdown=None):
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    filename = directory / f"{revision:012d}.json"
    data["revision"] = revision
    data["saved_at"] = datetime.now(timezone.utc).isoformat()
    # Publish JSON last so readers never select a half-written report.
    with (directory / ".lock").open("a") as lock, tempfile.TemporaryDirectory(dir=directory) as tmp:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if filename.exists():
            raise FileExistsError(filename)
        snapshot = Path(tmp) / "snapshot"
        with snapshot.open("x", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        report = filename.with_suffix(".md")
        if report.exists() and report.read_text(encoding="utf-8") != markdown:
            raise ValueError("orphan report exists, recover the original report before retrying")
        if markdown is not None:
            draft = Path(tmp) / "report"
            draft.write_text(markdown, encoding="utf-8")
            draft.chmod(0o600)
            os.replace(draft, report)
        os.link(snapshot, filename)
    print(filename)


def selected(snapshot_path, snapshot, ids):
    """Return requested anchors and quoted drafts from this exact revision only."""
    findings = {item["id"]: item for item in snapshot["findings"]}
    if set(ids) - findings.keys():
        raise ValueError("unknown finding ID in this revision")
    report = snapshot_path.with_suffix(".md")
    drafts = {}
    if report.is_file():
        sections = re.split(r"(?m)^## ", report.read_text(encoding="utf-8"))[1:]
        for section in sections:
            heading = re.match(r"(\d+)\. ", section)
            if not heading:
                continue
            number = int(heading[1])
            if number in drafts:
                raise ValueError("duplicate report heading")
            block = re.search(r"(?m)^\*\*ร่างคอมเมนต์\*\*[ \t]*\n\n?((?:^>[^\n]*(?:\n|$))+)", section)
            drafts[number] = None
            if block:
                drafts[number] = "\n".join(re.sub(r"^> ?", "", line) for line in block[1].splitlines())
    return {
        **snapshot,
        "findings": [dict(findings[i], draft=drafts.get(i)) for i in dict.fromkeys(ids)],
    }


def scan_review(path, snapshot, decisions):
    """Require one explicit disposition per hint in order, for the same commits."""
    scan = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(scan, dict) or any(scan.get(k) != snapshot[k] for k in ("base_sha", "head_sha")):
        raise ValueError("scan revision mismatch")
    hints = scan.get("candidates")
    if not isinstance(hints, list) or not all(isinstance(h, str) and h for h in hints):
        raise ValueError("invalid scan candidates")
    if not isinstance(decisions, list) or len(decisions) != len(hints):
        raise ValueError(f"expected {len(hints)} scan decisions in order")
    ids = {f["id"] for f in snapshot["findings"]}
    lines = []
    for index, decision in enumerate(decisions, 1):
        if type(decision) is int and decision in ids:
            result = f"ข้อ {decision}"
        elif isinstance(decision, str):
            check_text(decision, "dismissal reason")
            if decision.strip().isdigit():
                raise ValueError("reference finding IDs as integers")
            result = decision
        else:
            raise ValueError("expected a finding ID or reason")
        lines.append(f"- {index}. {result}")
    if not lines:
        lines.append("- ไม่พบจุดที่ต้องตรวจเพิ่มจากสคริปต์")
    return "\n## ผลตรวจจากสคริปต์\n\n" + "\n".join(lines) + "\n"


def handoff(snapshot_path, snapshot, ids, revision, head, base=None):
    """Return only selected comment bodies and anchor candidates. No provider writes."""
    if revision != snapshot["revision"] or head != snapshot["head_sha"]:
        raise ValueError("stale revision or head, reconcile selected hunks")
    if base is not None and base != snapshot["base_sha"]:
        raise ValueError("stale base, recheck affected contracts and anchors before handoff")
    rows = selected(snapshot_path, snapshot, ids)["findings"]
    result = {k: snapshot[k] for k in ("revision", "base_sha", "head_sha")}
    result["base_verified"] = base is not None
    result["comments"] = []
    result["skipped"] = []
    for row in rows:
        if row["status"] != "open" or row.get("thread_id") or not row["draft"]:
            reason = row["status"] if row["status"] != "open" else (
                "existing thread" if row.get("thread_id") else "missing draft")
            result["skipped"].append({"id": row["id"], "reason": reason})
            continue
        result["comments"].append({k: row[k] for k in ("id", "path", "line", "draft")})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("save", "report", "latest", "list", "select", "handoff"))
    parser.add_argument("repo", help="host/owner/repo without scheme or credentials")
    parser.add_argument("target", help="pr:123, mr:456 or a stable local label")
    parser.add_argument("ids", nargs="*", type=int)
    parser.add_argument("--scan", type=Path)
    parser.add_argument("--revision", type=int)
    parser.add_argument("--head")
    parser.add_argument("--base", help="current target tip for handoff, full SHA")
    args = parser.parse_args()
    if args.command == "handoff":
        if args.revision is None or not args.head:
            parser.error("handoff requires --revision and --head")
    elif args.revision is not None or args.head is not None or args.base is not None:
        parser.error("--base, --head and --revision are only for handoff")
    if args.scan and args.command != "report":
        parser.error("--scan requires report")
    if bool(args.ids) != (args.command in ("select", "handoff")):
        parser.error("select and handoff take one or more finding IDs")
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
    if args.command in ("select", "handoff"):
        if not files:
            raise ValueError("no review history for this target")
        if args.command == "handoff":
            payload = handoff(files[-1], previous, args.ids, args.revision, args.head, args.base)
            payload.update(repo=args.repo, target=args.target)
        else:
            payload = selected(files[-1], previous, args.ids)
        print(json.dumps(payload, ensure_ascii=False))
        return
    if args.command == "latest":
        print(json.dumps(previous, ensure_ascii=False, indent=2))
        return
    data = json.load(sys.stdin)
    report = data.pop("report", None) if args.command == "report" and isinstance(data, dict) else None
    if args.scan:
        decisions = data.pop("scan_decisions", None)
    validate(data, previous)
    markdown = None
    if args.command == "report":
        markdown = render_report(args.repo, args.target, data, report)
        if args.scan:
            markdown += scan_review(args.scan, data, decisions)
    append(directory, data, previous["revision"] + 1, markdown)


if __name__ == "__main__":
    try:
        main()
    except FileExistsError:
        sys.exit("Concurrent update. Read latest and reconcile before retrying.")
    except (OSError, ValueError) as error:
        sys.exit(str(error))
