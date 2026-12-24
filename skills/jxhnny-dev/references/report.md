# Review delivery

Default to concise Thai with natural English technical terms. Lead with the merge recommendation and decisive reason. Use Request Changes for confirmed blockers, Needs Verification for unresolved material gaps without a confirmed blocker, Approve with Suggestions for nonblocking advice, Approve only with adequate coverage. For partial/local reviews qualify the verdict. Never submit a verdict to a provider merely from this assessment.

Use stable plain numbers across chat, report, history and posting. Order by impact. Give each substantial finding a short behavior-focused headline, clickable path and line at the reviewed revision, trigger → consequence → concrete fix. Add a tiny diff only if clearer. Group small suggestions in a compact table. Include a short "จุดที่อยากให้คุณดูซ้ำ" when judgment is useful, with exact locations, why they matter and a specific check or decision. Keep existing debt and business questions separate. Mention strengths only if specific and useful. End with actual coverage, checks and missing verification. Omit empty headings. When clean say what was checked and what risk remains.

- Must Fix: demonstrated bug/regression, explicit mandatory rule violation, confirmed introduced dead code, or serious maintainability cost with concrete evidence.
- Should Fix: clear improvement with meaningful cost if deferred.
- Suggestion: optional refinement. Style preferences alone rarely block.
- Keep severity distinct from confidence. Label verified vs inferred and provide supporting evidence. Performance findings distinguish measured, high-risk, potential and optional.

For Quick, Standard and Deep save one private JSON snapshot after verification unless the user opts out or no reliable revision exists. Read-only dry runs without persistence skip all files. Quick presents results in chat only. Standard and Deep give a short chat answer and a private Markdown report outside the checkout (user's chosen output location or adjacent to private history). Include revision, scope, evidence, confidence, fixes, targeted human checks, verification and paste-ready Thai comments for Must/Should. Follow comments.md for drafts. Do not post automatically.

Example chat entry:

**1. เปลี่ยนแผนกแล้วตารางอาจแสดงข้อมูลเดิม** · ต้องแก้
`useEmployees.ts:18` — ถ้าเปลี่ยนแผนกแต่ยังอยู่หน้าเดิม key จะไม่เปลี่ยน ให้เพิ่ม `departmentId` ลงใน query key แล้วทดสอบสลับแผนกบนหน้า 2

For re-review lead with changed status by original number, remaining blockers, new findings with new IDs, and checks made against the latest head.
