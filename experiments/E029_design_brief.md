# E029 design brief: link prefix proposals to final output

## Plain-language explanation

The special previous-ending rule activates, but we do not yet know which proposed changes reach the finished text. Follow those proposals through rejection, mutation and line trimming, without changing the generated output. This will clarify what the program actually does before any rule is removed or tuned.

Freeze the trace design before execution. Build on the exact E026 primary source and E028 observation-only census. Keep seeds19/55/settings/runtime unchanged and require identical raw output again. Track event IDs in separate observation state; avoid modifying GlyphGroup identity, equality, hash or iteration order. Account for source rejection, multiple morphology results, reuse, repeat rejection, final trimming and every accepted emission. Count ambiguous/unlinked events explicitly rather than guessing lineage.

Verify each special proposal has a complete terminal status if claiming survival rates; otherwise report coverage gaps and only supported quantities. A final q-word can originate from other pathways, and multiple proposed candidates may precede one emitted token. Do not equate matching surface strings with causal lineage. No extra RNG calls, dictionary acquisition, native holdout, parameter search or new seed population claim. Bound time/storage and save checkpoints. Any ablation must be separately registered after this trace, preserving all prior negative results.
