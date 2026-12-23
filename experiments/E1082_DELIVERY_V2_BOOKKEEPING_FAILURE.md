# E1082 — Preserve delivery v2 exclusive-output collision

Owned v2 completed the two-target checks and reached the final metadata write,
which refused the existing v1 output with FileExistsError. Its guard is1, not
a completed qualification pass. Preserve all v1/v2 code, fixtures and logs; no
source capture/view or scientific outcome was involved. Fresh v3 uses its own
nested fixture root and distinct metadata output. No consumer/schema/rule/cap/
target changes. Freeze must require v3 metadata and terminal guard0.
