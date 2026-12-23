# E1192 — Do address glyphs need a joint emission rule?

Cycle 25 block 2. Registered before implementation and new TRAIN reads.

## Bounded decision

E1191 found that threshold tablets scarcely reduce the observed minimum stock
when each address owns a separate table. A different route to a compact rule is
to share glyph effects across addresses. Test whether the influence of the two
address glyphs can be added in log odds, or whether each pair needs its own
emission law. This changes an explicit mechanism prediction on manuscript text.

E1183 tests adding a third glyph and word age. E1149 adds class-wide biases to
an unchanged joint-context table. E328/E329 shrink joint tables toward a suffix
table; they do not test an interaction-free two-input rule. E1120 scores spaces
given glyphs and count. E107/E108 predict particular boundary outcomes under
other supplied contexts. E713 establishes fine ordering and is a constraint
on the rivals, with no new permutation grid. Reject another length or tablet
count variant and defer physical attribution pending independent observations.

## Frozen evidence and models

Use the exact E1182 E1165-derived TRAIN frames, one producer and one auditor
pass per witness. Both hash lookups missed the bounded index. Manual review
establishes E1165 and the closed E1182, E1183, E1187, E1188 and E1191 scopes.
Same deterministic unit replay, excluded lines, withheld physical folds,
and supplied first word and tail word count. Exclude f2/f7. Use no other
corpus, protected data, image, or external stock. Predict all later glyphs
and stops. The E1182 CONSTANT stop law is shared and cancels from contrasts.

For each fitting fold make a cube T of counts by left state L, right state R,
and emitted glyph C. Add 1/2 per possible cell, as in E1182 FULL, leaving the
structurally absent double-space address at zero. Fit three conditional laws.

- RIGHT pools T over L and uses only R.
- FULL normalizes T within each address (L,R). This is the E1182 glyph law.
- SEPARABLE fits a positive table on the same support with exactly the LR,
  LC and RC margins of T and no three-way log interaction. Start from uniform
  positive allowed cells and scale each margin in turn until maximum relative
  margin error is at most 1e-12 or 5,000 cycles are exhausted. Normalize by
  the LR margin. Its emitted-glyph log odds are the sum of a left-state and a
  right-state contribution. It uses shared effects for all addresses and no
  pair-specific emissions. All three consume the same smoothed counts.

Audit with a different scaling order and initialization in the two-way model,
and verify all three margins, normalized rows, and the no-interaction identity
on log odds. The positive table satisfying these constraints is unique.
Any nonconvergence or identity mismatch closes the study as unassessable. No
new tolerance or smoothing variant after source access. Eight or more new and
inherited scientific checks qualify normalization, absent addresses, exact
margin and interaction fixtures, and reused event replay before access.

## Decision

Keep all admitted events. Use per-group bits per predicted glyph, equal group
weight, 2,000 paired group draws and seeds 1192000 plus view index. Call the
shared rule sufficient at the chosen margin if SEPARABLE gains more than .005
over RIGHT with lower bound above zero, and the lower bound of SEPARABLE minus
FULL exceeds −.005, in both witnesses. Call a joint rule advantageous if FULL
beats SEPARABLE by more than .005 with lower bound above zero in both witnesses.
Otherwise report unresolved. Keep all effects, uncertainty and coverage.

Either positive result discriminates these explicit local predictive laws.
It does not identify physical tablets, a language, or optimal smoothing.
Expected local run under one minute and 16 MiB output, hard limits 600 seconds
and 128 MiB per phase. Preserve partials and close consumed and retired passes.
