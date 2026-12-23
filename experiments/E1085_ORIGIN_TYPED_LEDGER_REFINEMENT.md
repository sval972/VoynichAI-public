# E1085 — Typed full-ledger comparison before source

The original owned origin qualification caught numeric1 in B's Boolean match
field passing a Python dictionary equality against A's True. The returned URI
was unchanged, so URI equality alone missed the malformed complete ledger.
Preserve original gate, qualification, fixtures and failed guard. A separate
owned counterexample reproduces the original acceptance and corrected refusal.

Use canonical typed JSON comparison for entire proof projections, plus an exact
integer type on the zero-source-request count. Fresh v2 adds False-for-zero and
True-for-one controls at both record positions in a separate fixture namespace.
No source-reference algorithm, grammar, expected URI or scientific target changes.
No actual source reference was resolved, and no document GET or parse occurred.
