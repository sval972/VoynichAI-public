# W | Prospective check on invented submissions

22 December 2026. No real entries. One binary letter choice and one binary space choice per line, independent fair truths. Identifiers are the collection, sheet and line integers in a fixed loop. Forty new paired synthetic collections per cell, each with 12 sheets and 32 lines per sheet. Use Python Random seeded with the SHA-256 integer of UTF-8 `entries-W-20261222/{collection}`, collections 0–39. Pre-generate 16 independent uniform variates per line in sheet and line order. Share the same draws across all mechanisms. Never count crossed variants as additional independent collections.

**Five histories.** Unless stated otherwise, A and B make independent mistakes at .10 on each choice.

1. Independent with fixed rates.
2. Common line difficulty. Half easy, half hard, with conditional rates .01 or .19 across both people and both decisions, otherwise independent.
3. Opposite preferences. A errs at .16 on true zero and .04 on true one. B reverses these. Conditional error draws independent across people and choices.
4. Linked mistakes within A. With probability .70 A's space mistake indicator is its letter mistake indicator. Otherwise independent. B stays independent.
5. Inherited decision. With probability .50 per choice B takes A's answer, otherwise independent. This breaks the independence of original entries without creating letter-to-space dependence.

**Nuisances and resolution.** Cross literal recording against a B-only policy which records every true or apparent space as absent after entry. Preserve original answers separately. Cross a blind third reading at .05 error with one that sees and takes A half the time per choice and otherwise uses that same third reading. Apply to all choices, only disagreements, or disagreements plus an independent .25 probability of auditing each agreement. Unreviewed agreements stand. Sixty cells. This simulates review selection, and makes no claim about real editorial policy.

**Recorded diagnostics.** For each collection save 00/01/10/11 letter-versus-space tables of raw A errors, raw B errors, raw and recorded disagreements, final errors, and two separate person-versus-person raw error tables by choice. Save counts per sheet for original, recorded, reviewed, consensus, unreviewed shared errors and disagreement losses. Report rates before/after, hidden shared mistakes per decision and their share of final mistakes, and numbers of collections improving on A while still hiding shared mistakes. Equal sheet sizes give equal sheet weight. Report mean and standard error across 40 collections. No inferential screen.

**Deliberately unsafe diagnostic to falsify.** If the recorded disagreement table has absolute cross-product difference divided by N² ≤ .005, an observer declares independence of the two original entries' errors. Count calls by cell. These are false under common difficulty and inheritance because each induces positive cross-person dependence even conditional on a true bit. Report the preference case separately (independent at fixed truth, opposed marginally). Linked mistakes in A violate cross-choice independence while leaving cross-person independence intact. A small observed covariance has no standing as evidence for either independence claim.

Test analytic expected errors, perfect, fully shared and reversed cases, disagreement-only and agreement-only audits. Use a separate contingency and review implementation over tiny cases. Aggregate separately from saved counts. Stop on invalid invariants. No changes from results.
