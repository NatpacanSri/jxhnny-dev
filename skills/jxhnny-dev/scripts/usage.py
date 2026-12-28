"""Private, per-turn Codex usage accounting for jxhnny-dev. Python 3.9+, macOS."""
import argparse
import collections
import fcntl
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

MODES = ("implement", "review", "re-review", "refactor", "debug", "optimize",
         "audit", "plan", "learn", "fix-comments", "inline-comments", "wording")
ROOT = Path.home() / ".jxhnny-dev" / "usage"
CODEX = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens",
          "reasoning_output_tokens", "total_tokens")


def locate(thread):
    thread = str(UUID(thread))
    for parent in ("sessions", "archived_sessions"):
        matches = list((CODEX / parent).rglob(f"*-{thread}.jsonl"))
        if len(matches) == 1:
            return matches[0]
        if matches:
            raise ValueError("ambiguous session")
    raise ValueError("session unavailable")


def millis(timestamp):
    return round(datetime.fromisoformat(timestamp.replace("Z", "+00:00")).timestamp() * 1000)


def read_turn(path, wanted=None):
    """Read only timing, model and usage fields. Ignore duplicate cumulative events."""
    previous = dict.fromkeys(FIELDS, 0)
    turn = None
    with path.open("rb") as source:
        for line in source:
            if not line.endswith(b"\n"):
                break
            if b'"event_msg"' not in line and b'"turn_context"' not in line:
                continue
            event = json.loads(line)
            data = event["payload"]
            if event["type"] == "turn_context" and turn and data.get("turn_id") == turn["turn_id"]:
                turn["model"] = data.get("model")
                turn["effort"] = data.get("effort")
            if event["type"] != "event_msg":
                continue
            kind = data.get("type")
            if kind == "task_started":
                if wanted and turn and turn["turn_id"] == wanted:
                    turn["status"] = "interrupted"
                    turn["end"] = turn["last"]
                    break
                start = millis(event["timestamp"])
                turn = dict(turn_id=str(UUID(data["turn_id"])), start=start, last=start,
                            status="pending", samples=[], model=None)
            elif kind == "token_count" and data.get("info"):
                usage = data["info"].get("total_token_usage")
                if not usage:
                    continue
                current = {key: usage.get(key, 0) for key in FIELDS}
                if current["total_tokens"] < previous["total_tokens"]:
                    previous = dict.fromkeys(FIELDS, 0)
                    if turn:
                        turn["counter_reset"] = True
                if turn and turn["status"] == "pending" and current != previous:
                    delta = {k: current[k] - previous[k] for k in FIELDS}
                    turn["last"] = millis(event["timestamp"])
                    turn["samples"].append((turn["last"], delta))
                previous = current
            elif kind in ("task_complete", "turn_aborted") and turn:
                if data.get("turn_id") not in (None, turn["turn_id"]):
                    continue
                turn["status"] = "complete" if kind == "task_complete" else "aborted"
                duration = data.get("duration_ms")
                turn["end"] = turn["start"] + duration if duration is not None else millis(event["timestamp"])
                if wanted == turn["turn_id"]:
                    break
    if not turn or (wanted and wanted != turn["turn_id"]):
        raise ValueError("turn unavailable")
    return turn


def summarize_turn(turn, marks):
    phases = []
    end = turn.get("end", turn["last"])
    for index, mark in enumerate(marks):
        start = mark["at_ms"]
        stop = marks[index + 1]["at_ms"] if index + 1 < len(marks) else end
        samples = [d for ts, d in turn["samples"] if ts >= start and
                   (index == len(marks) - 1 or ts < stop)]
        totals = {key: sum(d[key] for d in samples) for key in FIELDS}
        totals["uncached_input_tokens"] = totals["input_tokens"] - totals["cached_input_tokens"]
        phases.append(dict(mode=mark["mode"], duration_ms=max(0, stop-start),
                           calls=len(samples), **totals))
    return dict(model=turn["model"], effort=turn.get("effort"), status=turn["status"], phases=phases,
                estimated_split=len(marks) > 1, counter_reset=turn.get("counter_reset", False),
                usage_available=bool(turn["samples"]))


@contextmanager
def locked():
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (ROOT / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def save(path, record):
    with tempfile.NamedTemporaryFile("w", dir=ROOT, delete=False) as tmp:
        json.dump(record, tmp, indent=2)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)


def refresh(path):
    record = json.loads(path.read_text())
    if record["status"] != "pending":
        return True
    turn = read_turn(locate(record["thread_id"]), record["turn_id"])
    record.update(summarize_turn(turn, record["marks"]))
    save(path, record)
    return record["status"] != "pending"


def worker_exists(label):
    return subprocess.run(["launchctl", "list", label], capture_output=True).returncode == 0


TEAM_PROFILES = ("balanced", "hybrid", "hybrid-compact", "hybrid-compact-v2")


def mark(mode, profile=None, parent=None, role=None):
    thread = str(UUID(os.environ["CODEX_THREAD_ID"]))
    with locked():
        turn = read_turn(locate(thread))
        if turn["status"] != "pending":
            raise ValueError("no active Codex turn")
        key = turn["turn_id"]
        path = ROOT / f"{key}.json"
        record = json.loads(path.read_text()) if path.exists() else dict(
            thread_id=thread, turn_id=key, marks=[],
            started_at=datetime.fromtimestamp(turn["start"]/1000, timezone.utc).isoformat())
        if parent:
            parent = str(UUID(parent))
            lead = json.loads((ROOT / f"{parent}.json").read_text())
            if (parent == key or lead.get("parent_turn_id") or lead["status"] != "pending"
                    or lead["marks"][-1]["mode"] != mode or not role):
                raise ValueError("expected active lead in the same mode and worker role")
            if record["marks"] and record.get("parent_turn_id") != parent:
                raise ValueError("cannot reassign an existing turn")
            record.update(parent_turn_id=parent, role=role, profile=lead.get("profile","single"),
                          parent_phase=len(lead["marks"])-1)
        elif role:
            raise ValueError("--role requires --parent")
        elif profile:
            record.update(profile=profile, role="lead")
        marks = record["marks"]
        if not marks or marks[-1]["mode"] != mode:
            boundary = time.time_ns() // 1_000_000 if marks else turn["start"]
            marks.append(dict(mode=mode, at_ms=boundary))
        if profile in TEAM_PROFILES and not parent:
            phases = record.setdefault("balanced_phases", [])
            if len(marks) - 1 not in phases:
                phases.append(len(marks) - 1)
        record.update(summarize_turn(turn, marks))
        save(path, record)
    if profile and not parent:
        print(key)
    # A one-shot task can see the final assistant response after this command exits.
    label = "local.jxhnny-dev.usage." + key
    if sys.platform == "darwin" and not worker_exists(label):
        cmd = ["launchctl", "submit", "-l", label, "--", sys.executable,
               str(Path(__file__).resolve()), "_finish", key, str(CODEX)]
        result = subprocess.run(cmd, capture_output=True)
        if result.returncode and not worker_exists(label):
            print("Pending. Run usage.py summary after the turn to finalize.", file=sys.stderr)


def finish(key):
    path = ROOT / f"{UUID(key)}.json"
    record = json.loads(path.read_text())
    source = locate(record["thread_id"])
    offset = source.stat().st_size
    with locked():
        if refresh(path):
            return
    for _ in range(720):
        time.sleep(5)
        if source.stat().st_size <= offset:
            continue
        with source.open("rb") as stream:
            stream.seek(offset)
            for line in stream:
                if not line.endswith(b"\n"):
                    break
                offset += len(line)
                if b'"event_msg"' in line and any(tag in line for tag in
                        (b'"task_complete"', b'"turn_aborted"', b'"task_started"')):
                    with locked():
                        if refresh(path):
                            return


def recover(parent, thread, role, incomplete=False, worker_turn=None):
    """Relink a completed direct worker if its entry marker failed."""
    with locked():
        lead_path = ROOT / f"{parent}.json"
        lead = json.loads(lead_path.read_text())
        source = locate(str(thread))
        with source.open() as stream:
            meta = json.loads(next(stream))["payload"]
        spawn = meta["source"]["subagent"]["thread_spawn"]
        if spawn["parent_thread_id"] != lead["thread_id"] or lead.get("profile") not in TEAM_PROFILES:
            raise ValueError("not a direct team worker")
        child = read_turn(source, str(worker_turn) if worker_turn else None)
        outer = read_turn(locate(lead["thread_id"]), str(parent))
        if (child["status"] != "complete" or child["start"] < outer["start"]
                or child["end"] > outer.get("end", float("inf"))):
            raise ValueError("worker must finish within the lead turn")
        index = max(i for i, mark in enumerate(lead["marks"]) if mark["at_ms"] <= child["start"])
        marks = [dict(mode=lead["marks"][index]["mode"], at_ms=child["start"])]
        path = ROOT / (child["turn_id"] + ".json")
        if path.exists():
            raise ValueError("already tracked")
        record = dict(thread_id=str(thread), turn_id=child["turn_id"], parent_turn_id=str(parent),
                      role=role, parent_phase=index, profile=lead["profile"], marks=marks, recovered=True,
                      started_at=datetime.fromtimestamp(child["start"]/1000, timezone.utc).isoformat(),
                      **summarize_turn(child, marks))
        if incomplete:
            lead["incomplete_review"] = True
            save(lead_path, lead)
        save(path, record)


def team_rows(records):
    children = collections.defaultdict(list)
    for row in records:
        if row.get("parent_turn_id"):
            children[row["parent_turn_id"], row["parent_phase"]].append(row)
    for lead in records:
        if lead.get("parent_turn_id"):
            continue
        for index, phase in enumerate(lead["phases"]):
            workers = children[lead["turn_id"], index]
            members = [lead] + workers
            parts = [phase] + [p for worker in workers for p in worker["phases"]]
            valid = not lead.get("incomplete_review") and all(r["status"] == "complete" and r["usage_available"]
                        and not r["counter_reset"] for r in members)
            if lead.get("profile") in TEAM_PROFILES and index in lead.get("balanced_phases", [0]) and not workers:
                valid = False
            totals = {k: sum(p[k] for p in parts) for k in FIELDS + ("uncached_input_tokens","calls")}
            yield dict(turn_id=lead["turn_id"], profile=lead.get("profile","single"),
                       mode=phase["mode"], duration_ms=phase["duration_ms"],
                       complete=valid, worker_turns=len(workers),
                       workers=len({w.get("thread_id", w["turn_id"]) for w in workers}), **totals,
                       members=[dict(turn_id=r["turn_id"], role=r.get("role","lead"),
                                     model=r["model"], effort=r.get("effort"), status=r["status"],
                                     phases=[phase] if r is lead else r["phases"]) for r in members])


# Standard per million, https://help.openai.com/en/articles/12642688
RATES = {"gpt-6.3-astra": (200, 10, 1000), "gpt-6-luna": (2.5, 0.25, 12.5)}


def estimate(row):
    total = 0
    for member in row["members"]:
        rates = RATES.get(member["model"])
        fields = ("uncached_input_tokens", "cached_input_tokens", "output_tokens")
        cost = sum(p[k] * rate for p in member["phases"]
                   for k, rate in zip(fields, rates)) / 1e6 if rates else None
        member["estimated_standard_credits"] = cost
        if total is not None:
            total = total + cost if cost is not None else None
    row["estimated_standard_credits"] = total if row["complete"] else None


def report(mode, raw, team=None, credits=False):
    records = []
    groups = collections.defaultdict(list)
    with locked():
        for path in sorted(ROOT.glob("*.json")):
            try:
                refresh(path)
                record = json.loads(path.read_text())
            except (ValueError, OSError) as exc:
                print(f"{path.name}: {exc}", file=sys.stderr)
                continue
            records.append(record)
    if raw:
        for record in records:
            for item in record["phases"]:
                if not mode or item["mode"] == mode:
                    print(json.dumps({k: v for k, v in record.items() if k not in ("marks","phases")} | item))
        return
    rows = list(team_rows(records))
    if team:
        selected = [r for r in rows if r["turn_id"] == team]
        if not selected:
            raise ValueError("unknown lead turn")
        if credits:
            for row in selected:
                estimate(row)
        print(json.dumps(selected, indent=2))
        return
    for item in rows:
        if mode and item["mode"] != mode:
            continue
        if item["complete"]:
            groups[item["mode"]].append(item)
        else:
            print(item["turn_id"], "incomplete or unreliable, excluded", file=sys.stderr)
    print("mode              runs  uncached   cached   output    total   median_s")
    for name, rows in sorted(groups.items()):
        counts = [sum(row[k] for row in rows) for k in
                  ("uncached_input_tokens","cached_input_tokens","output_tokens","total_tokens")]
        seconds = statistics.median(row["duration_ms"] for row in rows)/1000
        print(f"{name:17} {len(rows):4}", *(f"{n:8}" for n in counts), f"{seconds:10.1f}")


def main():
    global CODEX
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    entry = commands.add_parser("mark")
    entry.add_argument("mode", choices=MODES)
    entry.add_argument("--profile", choices=(*TEAM_PROFILES, "single", "single-script"))
    entry.add_argument("--parent", type=UUID)
    entry.add_argument("--role", choices=("reader","implementer","visual"))
    repair = commands.add_parser("recover")
    repair.add_argument("parent", type=UUID)
    repair.add_argument("thread", type=UUID)
    repair.add_argument("--role", required=True, choices=("reader", "implementer", "visual"))
    repair.add_argument("--worker-turn", type=UUID)
    repair.add_argument("--incomplete-review", action="store_true")
    team = commands.add_parser("team")
    team.add_argument("turn", type=UUID)
    team.add_argument("--standard-credits", action="store_true")
    for name in ("summary", "list"):
        commands.add_parser(name).add_argument("--mode", choices=MODES)
    worker = commands.add_parser("_finish")
    worker.add_argument("turn")
    worker.add_argument("codex", type=Path)
    args = parser.parse_args()
    if args.command == "mark":
        mark(args.mode, args.profile, str(args.parent) if args.parent else None, args.role)
    elif args.command == "recover":
        recover(args.parent, args.thread, args.role, args.incomplete_review, args.worker_turn)
    elif args.command == "team":
        report(None, False, str(args.turn), args.standard_credits)
    elif args.command == "_finish":
        CODEX = args.codex
        try:
            finish(args.turn)
        finally:
            label = "local.jxhnny-dev.usage." + str(UUID(args.turn))
            os.execl("/bin/launchctl", "launchctl", "remove", label)
    else:
        report(args.mode, args.command == "list")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"Usage unavailable: {exc}")
