---
id: sotd-post-match-validator
title: SOTD post-match validator (forward-only)
enabled: true
owner: goal:sotd-canonical-product-catalog
mode: task
schedule:
  kind: daily
  timezone: '@user.current'
  time: 11:35:28
timeout_secs: 7200
delivery:
  - chat_id: cb2a7a82-5389-428b-9380-dcb02ff5eb26
metadata:
  tags: [cron:timing-window:3600s]
  originating_chat_context_json: '{"chat_id":"cb2a7a82-5389-428b-9380-dcb02ff5eb26","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false,"device_id":"5ac1ab52-3f96-4dd6-afc1-3407e0e9949e"}'
  presentation_locale: en-US
---
Forward-only post-match validator, reopened by Jim 2026-12-05. Work in ~/workspace/goals/sotd-canonical-product-catalog/hidden_files/post_match_validator/ and read its README.md first.

1. Run `python3 validator_state.py intake`. This diffs current matched files against the 2026-12-05 baseline and cache; backlog strings in the baseline are out of scope. If intake batch is 0 and review queue has no pending items, end with no chat report.
2. If pending_input.jsonl is non-empty, delegate flagging to subagent(s), slices of at most 100 items. Each flagger reads ONLY its assigned input items (field, string, matched entry id/brand/product/status, method, tier) — no catalog, knowledge files, labels, or other slices. Verdict schema: CONFIRM / FLAG_WRONG / FLAG_UNCERTAIN, error_class (multi-as-single / wrong-brand / brand-right-product-wrong / format / other; null unless FLAG_WRONG), confidence certain|probable, one-line reason, idx preserved. Write pending_verdicts.jsonl, then run `python3 validator_state.py record pending_verdicts.jsonl`. Live credit never changes on a flag.
3. Review up to 25 pending queue items (FLAG_WRONG first) from review_queue.jsonl against catalog.db (via sotd_db.py) and ~/workspace/sotd/knowledge/. Dismiss wrong flags. Apply only 100%-confidence catalog/matcher fixes under normal catalog rules (respect .catalog.lock, re-fetch before writing, export_json after writes, verify in DB). Anything below 100%, needing a split mechanism, or needing Jim's ruling stays queued via review-update with status needs_mechanism / needs_decision / deferred and a concrete note. Record every reviewed item with `python3 validator_state.py review-update <id> <status> <note>`.
4. Do NOT validate baseline/backlog strings and do not start backlog tranches; those need Jim's separate go-ahead.
5. Report briefly only if new strings were validated, flags were reviewed/fixed, or items are blocked needing mechanism/decision: counts validated, confirmed, flagged, dismissed, fixed, still queued. Verify counts with `python3 validator_state.py status` before reporting.
