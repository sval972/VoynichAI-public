# E1039 — Prospective compressed-container overflow handling

22October2026, before qualification/freeze/launch or actual TRAIN decoding.
Preserve the original protocol/forecasts unchanged. This clarifies retention on
the compressed admission cap, not permission to admit a larger record ledger.

The writer enforces the frozen compressed cap while writing, retains at most
cap+1bytes solely to record overflow, closes its handles and records the exact
retained byte hash/count with status INCOMPLETE_CONTAINER. It never labels that
prefix as a complete gzip stream or decoded scientific record prefix. No decode
or matrix/duplicate aggregate from it is admitted; both predictions remainNone.
All retained bytes are preserved; no truncation/rewrite/retry/cap increase.
Decoded/record admission caps and scientific predictions remain unchanged.
Owned qualification will exercise overflow and strict rejection of truncated,
trailing, concatenated and receipt-inconsistent gzip containers before release.
