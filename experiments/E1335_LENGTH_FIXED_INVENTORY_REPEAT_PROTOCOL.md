# E1335 — Does the within-line inventory account for exact repeats at fixed lengths?

4 November 2026. Cycle 52 block 5. Prospective TRAIN comparison.

E1334 expected roughly 24 adjacent repeats where both transcriptions
showed about 49, even with exact lengths supplied. Test whether assigning
the observed line's words uniformly within their lengths accounts for the
gap. This preserves word multiplicities and every length position while
removing order within the allowed slots. An excess after this reference
supports a residual adjacency constraint. Small residual intervals would
support a sufficient inventory reference for this statistic, while leaving
the mechanism that produced the inventory open.

E1209 studied exact repeats with full inventory and endpoint constraints
but allowed length positions to change. E1287 fixed lengths for one- and
two-glyph variants, a different event from exact identity. Here use
E1334's exact same-word target, matched physical locations and fixed-length
CHOICE baseline. No new copy fit, other lags, or protected transport.

## Frozen comparison

Admit both original E1165 TRAIN frames and match the same 679 lines in
43 groups as E1334. Preserve all adjacent pairs within the visible tail,
including fixed zero and fixed one. No actual first word enters the
calculation. LENGTH allocates the exact multiset of a line's tail words
uniformly among positions of equal literal EVA length. LENGTH_ENDPOINT
also preserves the first and last glyph at every position. Expectations
use without-replacement equality probabilities within each cell. The
audit counts labeled pairs independently. Different cells cannot share
an exact word. Record support and matched identities. Validate observed
counts, same-length pair counts and group denominators against E1334.

Primary residual is observed minus LENGTH expectation per line, with equal
physical-group weight. Require at least 20 mutable adjacency opportunities
across eight groups per witness for interpretation. A mutable opportunity
has probability strictly between zero and one. Excess requires both means
above .01 and both lower limits above zero. Deficit uses the mirror rule.
Inventory sufficiency at the chosen resolution requires both residual
intervals wholly inside ±.01 and both inventory-minus-CHOICE means above
.01 with positive lower limits. Otherwise unresolved. LENGTH_ENDPOINT
residuals and mutable counts are descriptive. Keep all outcomes, with
paired 2,000 PCG64 group draws (1335000 and 1335001) and linear central
95% intervals. Record exact rational order residuals and pooled counts.
Neither reference predicts the observed inventory.

## Source boundaries

Four SHA lookups were unknown within bounded coverage. Manual reconciliation
uses E1165, E1209, E1287 and E1334. Each phase may read both exact E1165
TRAIN frames and its own E1334 numeric archive once. No original annotation,
raw or protected material, images, external access or nested verifier.
Qualify with exhaustive owned assignments. Local CPU, expected under one
minute per phase, 180 seconds and 16 MiB maximum per phase. Log exclusive
starts, preserve original failures and retire unused passes. Retain only
aggregate statistics and safe identities.
