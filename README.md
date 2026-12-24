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

## Examples

- `$jxhnny-dev เพิ่มตัวกรองแผนกในหน้าพนักงาน ต่อ API และตรวจตอนเปลี่ยนหน้า`
- `$jxhnny-dev refactor EmployeeTable โดยรักษา behavior เดิม`
- `$jxhnny-dev review uncommitted changes`
- `$jxhnny-dev deep review <PR or MR URL>`
- `$jxhnny-dev ตรวจ PR เดิมอีกครั้ง เทียบกับข้อที่เคยทัก`
- `$jxhnny-dev โพสต์ inline เฉพาะข้อ 1 และ 3 ของ PR นี้`

Standard review is the default. Publishing requires an explicit request and provider access. Python 3 runs the local history helper. See [history](skills/jxhnny-dev/references/history.md) for its schema. Private references and history live outside this checkout under ~/.jxhnny-dev. Keep private data out of the shared skill.
