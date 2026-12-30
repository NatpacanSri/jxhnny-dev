# Review delivery

Lead with Request Changes for confirmed blockers, Needs Verification for material gaps, Approve with Suggestions for nonblocking advice or Approve with adequate coverage. Qualify partial reviews. In Thai chat give stable numbers, impact, clickable file/line, remedy and a specific human check when useful. Close with coverage and limitations. Omit empty sections, duplicate drafts and repeated code. Re-review leads with changed statuses and new issues.

Write once from the skill directory. Skip persistence on opt-out or unreliable baseline. Pipe one quoted JSON document to `python3 scripts/history.py report HOST/GROUP/REPO pr:123` for Standard/Deep. Quick uses `save` without report. Use the latest revision, complete stable ID set and full base/head SHAs. Include diff_digest for local work. Example shape:

```json
{"revision":0,"base_sha":"…","head_sha":"…","findings":[{"id":1,"title":"อาการและผลกระทบ","path":"src/List.tsx","line":18,"severity":"should-fix","status":"open","verify":"เงื่อนไข หลักฐาน และความมั่นใจ","fix_hint":"วิธีแก้"}],"report":{"verdict":"Approve with Suggestions","drafts":{"1":"ฝาก…ครับ เพราะ…"},"human":"ไฟล์ บรรทัด และสิ่งที่ควรดูซ้ำ","coverage":"ตรวจอะไรแล้ว ผล และส่วนที่ยังขาด"}}
```

Use must-fix for concrete blockers, required violations or confirmed new dead code, should-fix for material improvements, suggestion for optional refinements, debt for existing issues and question for unclear intent. Keep severity distinct from confidence. Draft friendly Thai comments for active Must/Should using [inline drafting](comments.md#drafting). Save the full comment, including any fix and fenced example, in `report.drafts` so it survives handoff. Human checks optional. Keep metadata fields to 300 characters each. The renderer writes private sibling Markdown with drafts and JSON without them. Never post automatically. See [history](history.md) for conflicts and status changes.
