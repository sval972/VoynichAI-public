# E1080 — Owned qualification revision before actual input

The original qualification stopped at a wrong fixture expectation: one target
label was absent and another canvas label missing, so neither target had a
complete-label absence. Both implementations returned the registered unknown
answer. Preserve the original code, failed guard and owned fixture bytes.

Fresh v2 uses a nested fixture namespace, expects unknown for that case, and adds
a complete-inventory absence combined with unsupported painting to check False
precedence. A new owned-only ledger disagreement fault changes a private ledger
field without changing the public summary, tested in both actor positions. No
selector, scientific outcome rule, actual source, target, cap or image is changed.
The lifecycle now requires the fresh v2 qualification guard before freezing.
