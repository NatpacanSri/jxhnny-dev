# jxhnny-dev

Nine frontend workflows share one set of personal engineering conventions. The skill is an agent workflow. It uses the host's existing Git, code hosting access, browser and test tools.

## Installation

Run one command from this checkout with Python 3.9+ on a system supporting symbolic links.

```sh
python3 install.py codex
python3 install.py claude
python3 install.py generic --skills-dir /path/to/agent/skills
```

Keep this checkout in place. The installer links the canonical skill directory and preserves existing installations. Start a fresh session for discovery. For instruction-only agents, point the relevant frontend section of AGENTS.md at the absolute path to skills/jxhnny-dev/SKILL.md and resolve its references from that directory. Remove only the installed symlink to uninstall.

## Modes

| Mode | Example | Result |
| --- | --- | --- |
| Implement | เพิ่มฟอร์มแก้ไขพนักงานและต่อ API | Working feature and checks |
| Refactor | จัดโครงสร้าง EmployeeTable | Cleaner boundaries with preserved behavior |
| Review | review PR #123 | Findings and draft inline comments |
| Re-review | ตรวจ PR #123 อีกรอบ | Previous finding status and new regressions |
| Audit | audit ทั้ง repo เน้นโค้ดซ้ำ | Ranked risks, evidence and coverage |
| Debug | ทำไมเปลี่ยน filter แล้วข้อมูลหาย | Reproduction and root cause, fix when requested |
| Optimize | ลดเวลาโหลด dashboard แล้ววัดผล | Baseline, targeted changes and measured results |
| Plan | วางแผนเปลี่ยนระบบ filter | Affected files, tradeoffs and testable steps |
| Learn | ศึกษา commit ของฉันย้อนหลัง 6 เดือน | Candidate rules with evidence and exceptions |

Use natural language or name a mode. Analysis-only requests stay read-only. Combine modes explicitly, for example `$jxhnny-dev plan แล้ว implement`. Learn saves only confirmed preferences locally.

## Compact review tools

Run these from the target checkout after verifying the correct refs. Substitute the installed skill path for custom installations.

```sh
python3 ~/.codex/skills/jxhnny-dev/scripts/review.py --local
python3 ~/.codex/skills/jxhnny-dev/scripts/review.py --base origin/main --head HEAD
python3 ~/.codex/skills/jxhnny-dev/scripts/review.py --merge MERGE_SHA --head HEAD_SHA
```

The helper is read-only. It prints verified local revisions and a compact patch with one line of context. For changes beyond the default 18,000-byte patch budget it shows file statistics instead. Use repeated `--path` arguments for specific files, `--overview` for inventory, or expand context with Git. Read untracked files separately. Inspect the actual target before relying on local refs.

For Standard and Deep reviews, [report input](skills/jxhnny-dev/references/report.md) produces both the private report and history record in one invocation. The existing JSON-only save and selection commands remain available. Reports are local and automatic posting is disabled.

## Continuing a review

Use `review changed` for Standard or `quick review changed` for a focused pass. Follow with `แก้ตาม comment ข้อ 1 กับ 3` to apply only selected findings and verify the affected paths. The same shortcut works for all actionable comments. Use `ตรวจซ้ำ` to check fixes without editing, or `ปรับ wording` to rewrite a draft. Request a full review explicitly when needed.

## Examples

- `$jxhnny-dev เพิ่มตัวกรองแผนกในหน้าพนักงาน ต่อ API และตรวจตอนเปลี่ยนหน้า`
- `$jxhnny-dev refactor EmployeeTable โดยรักษา behavior เดิม`
- `$jxhnny-dev review uncommitted changes`
- `$jxhnny-dev deep review <PR or MR URL>`
- `$jxhnny-dev ตรวจ PR เดิมอีกครั้ง เทียบกับข้อที่เคยทัก`
- `$jxhnny-dev โพสต์ inline เฉพาะข้อ 1 และ 3 ของ PR นี้`

Standard review is the default. Publishing requires an explicit request and provider access. Python 3 runs the local history helper. See [history](skills/jxhnny-dev/references/history.md) for its schema. Private references and history live outside this checkout under ~/.jxhnny-dev. Keep private data out of the shared skill.

## Local Codex usage

The skill runs `python3 ~/.codex/skills/jxhnny-dev/scripts/usage.py mark review` at entry with the selected mode. A registered turn gets a private JSON file in `~/.jxhnny-dev/usage/`. On macOS a temporary launchctl job watches only that session for completion, then removes itself. It stops after about an hour. Run either command below to reconcile pending turns after sleep, interruption or a missing worker.

```sh
python3 ~/.codex/skills/jxhnny-dev/scripts/usage.py summary
python3 ~/.codex/skills/jxhnny-dev/scripts/usage.py list --mode review
```

Summary groups completed phases by mode, with total token counts and median elapsed seconds. List emits JSON Lines for analysis. Omit --mode for all records. The three follow-up labels are fix-comments (code changes), inline-comments (provider actions) and wording (drafts). No prompt, source, report text or credentials are stored in usage records. Delete a completed JSON file to remove that record.

Metrics are for the initiating Codex turn, including startup context, tool outputs, waiting and the final answer. Linked worker tokens count toward the lead mode. Elapsed time uses the lead wall clock including waits. Individual worker times remain available in list and team. Repeated consecutive markers for the same mode are idempotent. A combined turn uses sample timestamps to allocate counts at mode transitions and flags the split as estimated. Cached input is part of input, reasoning is part of output. Raw totals are usage, not a billing estimate. Aborted, interrupted, missing and reset counters are excluded from completed summaries.

Tracking requires a mode marker, CODEX_THREAD_ID, readable local Codex JSONL events and Python 3.9+. It cannot capture an invocation that skips the marker or leaves no session log. A no-logging request disables registration. For a custom install replace the path in the examples.

## Batched Vite verification

For trusted, inspected projects with matching local dependencies run `python3 ~/.codex/skills/jxhnny-dev/scripts/verify.py --base BASE --head HEAD` from the checkout. Add `--merge MERGE` to validate merge parents and test the merge tree. The helper runs diff checks, changed JS/TS ESLint, tsc -b and Vite build in a temporary archive. Requires Python with tarfile.data_filter and compatible independently runnable commands. The checkout's node_modules is linked, so tool caches may be shared. This is not a security sandbox.

An optional `--scenario /path/to/local.cjs` builds the base and runs Node with candidate and base dist paths. Use local project-specific scenarios for repeated flows. They should report observations for every case and exit nonzero on execution errors. Keep private scenarios outside the portable skill.

For large PRs, add `--pr NUMBER --branch TARGET --overview` to a merge comparison to check the GitHub head and target tip on origin. The ancestry field can be unknown when the remote tip is missing locally. Read subsequent immutable comparisons offline in consecutive one-based ranges, for example `--files 1 12 --limit 50000`. The byte budget applies before header compaction. Check every range for omissions.


## Balanced delegation

Request Balanced explicitly for separable tasks when the host allows it. Single remains the default even for large PRs. A capable lead verifies evidence and owns the final review. Use one fresh low-effort reader by default, with a separate implementer or visual specialist only when needed. See [routing and constraints](skills/jxhnny-dev/references/balanced.md). Small tasks stay single unless explicitly requested.

Run these commands in the lead, worker and reporting sessions respectively. Replace LEAD_UUID with the value printed by the first command.

```sh
python3 ~/.codex/skills/jxhnny-dev/scripts/usage.py mark review --profile balanced
python3 ~/.codex/skills/jxhnny-dev/scripts/usage.py mark review --parent LEAD_UUID --role reader
python3 ~/.codex/skills/jxhnny-dev/scripts/usage.py team LEAD_UUID
```

The team report includes each linked turn, its model, role, calls, duration and token breakdown. Summary counts each lead phase once. A Balanced run with no worker, pending work or unreliable counters is excluded from completed totals. Registration is explicit. Check the member list against the assignments to catch unregistered workers. Delete the lead and its linked worker files together to remove a run.

Append `--standard-credits` to the team command for a per-model estimate at [Standard rates](https://help.openai.com/en/articles/12642688). Verify the rates in scripts/usage.py before reuse. Only GPT-6.3 Astra and GPT-6 Luna are priced. Incomplete teams or unknown rates give a null total. Account allowances, promotions and speed modifiers are not included.

If an entry marker fails, use `usage.py recover LEAD_TURN_UUID WORKER_THREAD_UUID --role reader` for a completed, fresh direct worker. It verifies parentage and the time window, reads the latest worker turn (or the one selected by `--worker-turn UUID`) and refuses to overwrite existing records. Add `--incomplete-review` only when the review itself stopped before delivery, to keep the usage visible while excluding the run from completed summaries.

## Hybrid review (opt in)

Request a Hybrid review to combine a full Luna read, scoped Astra verification and a read-only TypeScript scan. Follow [the Hybrid workflow](skills/jxhnny-dev/references/hybrid.md). The lead marks review with `--profile hybrid`. Workers and team reports use the same commands as Balanced. Single is still the default.

From a trusted repository root run `node ~/.codex/skills/jxhnny-dev/scripts/hybrid.cjs BASE HEAD` with a locally installed TypeScript package. The script reads Git blobs without a checkout. It flags potential lost property reads, JSX built before another return, nested component declarations, explicit any and debugger statements. Confirm every candidate manually. For tests set NODE_PATH to the trusted node_modules directory and run `python3 -B -m unittest discover -s tests`.

## Single + Script (opt in)

Request Single + Script for one reviewer reading the entire diff and callers, plus the same TypeScript candidate scan used in Hybrid. The review marker is `usage.py mark review --profile single-script`. No worker is expected. The reviewer verifies hints manually and keeps the normal test matrix and reporting. Single without the scan remains the default.

## Hybrid Compact (opt in)

Request Hybrid Compact for a smaller Astra context. The fresh Luna reader owns the complete diff, callers, practices and TypeScript scan. Astra checks the refs, runs the same tests once, verifies risks in targeted source ranges and writes the final report. See [workflow](skills/jxhnny-dev/references/hybrid-compact.md). Register the lead with `usage.py mark review --profile hybrid-compact` and link a reader as for Balanced. Missing workers invalidate completed summaries. Single remains the default.

## Hybrid Compact v2 (opt in)

[Compact v2](skills/jxhnny-dev/references/compact-v2.md) gives the lead the scanner results directly. The reader reports coverage, behavior, practice and dismissed candidates. The lead records one decision per scanner candidate when saving the report. Single remains the default.

For large changes start with `review.py --base BASE --head HEAD --summary`. The directory ranking is an index only. Read all required changes separately.

To prepare a minimal read-only inline handoff use `history.py handoff HOST/GROUP/REPO mr:123 1 3 --revision N --head LIVE_HEAD_SHA --base LIVE_TARGET_SHA`. The optional --base compares the supplied target branch tip with the reviewed base. A mismatch stops handoff. Legacy calls omit it and return base_verified=false. No remote lookup is performed. The packet contains the version and target, selected open anchors and drafts, and IDs skipped with a reason. It never authorizes or performs publication. Verify the provider's latest diff, exact line, side, duplicate threads, account and explicit user authorization before posting. Prior turns remain in context in the same chat. A smaller packet reduces new input, without clearing existing cached context.
