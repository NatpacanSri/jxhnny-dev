# Local review history

Run from the skill directory. Use the same sanitized host/group/repository (strip scheme, credentials and trailing .git) and target every time. Use mr:129, pr:53, branch:feature-x:dev or a stable label for a particular local checkout. The tool hashes the pair to select a private directory under ~/.jxhnny-dev/history/. It needs no network access.

```sh
python3 scripts/history.py latest github.com/owner/repo pr:123
python3 scripts/history.py select github.com/owner/repo pr:123 1 3
python3 scripts/history.py list github.com/owner/repo pr:123
python3 scripts/history.py save github.com/owner/repo pr:123 < snapshot.json
```

Use `report` instead of `save` for a paired Markdown and JSON write as in [report.md](report.md). The optional drafts are private Markdown only.

Pass the complete JSON snapshot on stdin. Prefer a quoted heredoc or pipe over a file in the user's repository. Example with illustrative object IDs:

```json
{
  "revision": 0,
  "base_sha": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "head_sha": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "findings": [
    {"id": 1, "title": "Changing department can show stale employees", "path": "src/query.ts", "line": 18, "severity": "must-fix", "status": "open"}
  ]
}
```

- For an implementation follow-up, reuse the current findings or load latest once. Optional short fix_hint and verify fields on each finding can carry a remedy and acceptance check when the title alone is insufficient. Use no code or raw comments. Older snapshots remain valid.
- Read latest before reviewing. Revision 0 means no snapshot. Use full reviewed Git IDs. For working changes use HEAD for both and add diff_digest (SHA-256 of the reviewed changes including selected untracked files). Skip saving if a trustworthy baseline is unavailable.
- Retain the latest revision number as input. Save increments it and prints the new file path. List returns newest paths first. On conflict reload and reconcile against the actual reviewed commit. Never blindly retry or replace history.
- Keep numeric IDs stable across moves and edits, assign new IDs above the prior maximum and retain earlier entries. Match by underlying problem, then refresh path and line. Keep the last known anchor for removed code. Use severity must-fix, should-fix, suggestion, debt or question. Status is open, fixed, partial, superseded, accepted (explicit waiver), or unverified. Preserve scope and rationale in optional decision. Reconsider a waiver when relevant conditions change.
- After confirmed posting record the server's thread_id as a string. Reconcile live discussions before any retry. An unrelated online thread resolution alone cannot prove a fix.
- Store only concise metadata. Never include code, diffs, secrets, raw comments, links with credentials, or personal data. The field and string checks catch common mistakes only. Keep private history outside shared files and version control.

Select returns requested IDs and adjacent Markdown drafts from the latest revision. Missing drafts return null. Treat the partial result as read-only. Always merge updates into the complete latest snapshot.
