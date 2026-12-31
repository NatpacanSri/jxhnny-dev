# Inline comments

For a posting request, check the correct account and target access with a small metadata read first. Reuse a known working authenticated route. On explicit SSO, permission or login failure, use another already-authorized route if available. If access requires the user, stop at the specific unblock step. Avoid repeated browser sign-in attempts, waiting loops and screenshots. Never change accounts globally. Once access returns, resume from the failed step.

For review-to-post handoff with saved drafts, use `python3 scripts/history.py handoff HOST/OWNER/REPO mr:123 1 3 --revision N --head LIVE_HEAD_SHA --base LIVE_TARGET_SHA` from the skill directory. Use the reviewed revision and current provider tips. Compare like refs: the target branch tip is distinct from the merge base and GitLab diff position SHAs. If base_verified is false, verify the target manually before posting. On drift recheck affected behavior and refresh the snapshot first. Send only the explicitly selected wording, anchors and target/version to the posting step. This read-only packet is never authorization. Keep skipped IDs visible. Reconcile changed refs, missing drafts and non-diff anchors individually. Check existing threads and live provider diff positions even when the packet matches. Do not pass source files, full reports or test logs. Avoid creating another worker solely for posting.

Use selected drafts already in context if no saved packet is applicable. Otherwise run `python3 scripts/history.py select HOST/OWNER/REPO pr:123 1 3` from the skill directory. This read-only view is partial. Never save it as a snapshot. Verify revision, content and anchors. A null draft needs the relevant report section or the user's wording. Read only selected hunks and matching threads, filter paginated responses locally, then batch writes where supported. Skip broad code analysis and tests for posting only.

## Drafting

Draft in friendly Thai teammate language. State the issue and why it matters, suggest a small action. Keep short for simple points. Omit internal IDs, AI report metadata, badges and emoji in public text. Use the user's requested language if different. Give the smallest actionable fix supported by the reviewed code in the same inline comment. When code makes the fix clearer, use the repo's actual names, types and conventions. Keep simple fixes brief. If the right fix depends on unknown requirements, ask a focused question instead of guessing.

- For a verified, complete replacement of the anchored range, use a fenced `suggestion` containing only the replacement with exact indentation.
- For partial examples or changes spanning multiple locations, use a short language-tagged code fence and explain any required changes elsewhere. Label assumptions and avoid presenting untested examples as verified patches.
- Preserve fixes and code fences when posting selected drafts. Respect exact wording supplied or approved by the user.

## Publishing

Publish only on explicit instruction (including a direct review-and-comment request). Resolve selected numbers, exclusions and wording against the exact private report. Check account, repo, current diff/version, target line and existing pending/published threads before writing. Re-read drifted hunks, skip fixed issues, duplicates and ambiguous anchors. Never attach to an unrelated line or silently fall back to a general comment. Do not expose private notes or unrelated changes.

- GitHub: prefer available review connector with COMMENT, current commit_id, file_comments with path, line and side (RIGHT added/context, LEFT removed), optional start_line/start_side. Batch selected comments. For explicitly requested pending review use supported draft API without submitting, preserving existing drafts.
- GitLab: create a discussion per selected diff hunk using latest version base_sha, start_sha, head_sha, position_type=text, old_path/new_path and appropriate old_line/new_line. Use supported draft notes when requested. Check provider-specific suggestion syntax and permissions.
- Verify returned thread IDs/URLs and line placement. Record successes promptly. After timeout or partial failure re-read threads before retrying only missing ones. Report posted, skipped and blocked items with links or actionable drafts. Never approve, request changes formally, resolve discussions, apply suggestions or merge unless separately instructed.
