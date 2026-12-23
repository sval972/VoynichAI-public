_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2056 — Detectability of two documented changes under the strict spelling screen

## Frozen source and populations

Use one new producer and one audit pass each on
data/processed/E013/v1/aligned_records.jsonl.gz, literal SHA256
3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d.
Source history returns UNKNOWN_IN_INDEX_COVERAGE before registration.
Manually reconcile E013, E2039, E2050, E2054 and E2055. This is
0.9.9, CC BY-SA 4.0. Every preceding scope remains closed. No new
native, protected, raw, image, other historical input or outside access.

Check counts, exclusion reasons, original record identities and
order, literal page/line labels, and reconstruct both recorded
versions from the original spans and unchanged pieces. Keep all
59,158 accepted and 4,068 excluded dispositions and count all
21,615 aligned spans across 21,275 changed observations. On every
changed case where the recorded expansion has two more codepoints,
use the true document spans as the separate comparison label.
The analysis never merges occurrences or alters a source label.

Label both changes DUAL_SEPARATE when there are exactly two altered
spans, each a one-codepoint to two-codepoint replacement with the old
unit absent from its own output, with at least one unchanged codepoint
between them. DUAL_TOUCHING uses the same type of change with adjacent
old sites. One annotated changed span is SINGLE_NARROW (up to three
old units) or SINGLE_BROAD (at least four old units). All other changed
span cases are OTHER. Retain unchanged markers separately within
the reconstructed location accounting.

## Surface screen and calibration

Apply exactly E2055's priority order to the two observed forms.
Retain all five categories. Enumerate every possible pair of
pure one-to-two replacements with at least one old unchanged
codepoint between them and all unchanged flanks intact. The actual
annotated locations must be feasible if the truth label is
DUAL_SEPARATE. The surface rule detects that case only if it
qualifies as SEPARATED under both competing constraints: any
single contiguous rewrite consumes more than three old units,
and no alignment can retain all but at most one old unit.
For a detection, report whether the only permitted pair of sites
exactly equals the documented pair. The comparison for broad
single annotated spans is descriptive because wider annotation
can cover more than one physical action.

Report the complete truth-by-surface table, detected and unique
counts and rates per equal-weight original page. Directions apply
to the strict criterion's rate among DUAL_SEPARATE. The secondary
fully located fraction uses the same denominator. Require at least
30 records in 15 page events before interpreting resampling.
Use 2,000 fixed page draws with seed 2056000 for detection and
2056001 for uniqueness. Subtract .50 and use the established
symmetric .05 margin, positive or negative lower/upper endpoint
around zero, and margin on the point and every one-page deletion.
Equivalence confines all measures. If under support, retain the
finite corpus results and keep the inference unassessable. These
selected codepoint relations do not identify meaning or physical
replacement on the Voynich manuscript.

## Bounds and qualification

Producer accumulates original span positions incrementally and verifies
unchanged blocks. Auditor rebuilds forms and recomputes indexed positions
directly. Both reconstruct alternate site candidates by independent ways
and use E2055's separately checked qualitative classification. Use
outward exact score grid packing at width <=10^-12, preserving original
small counts. Qualify true separated and touching, known narrow alias,
a broad one-span surface alias, signed and incomplete fixtures,
and both entire invented paths and receipt guards before access.
Use local CPU with expected <30 seconds per phase, 220 seconds and
768 MiB caps, 8 MiB decoded results and 1 MiB progress per phase.
Preserve originals on failure and retire unused phases, with no
retry. Verify new outputs without another alignment read.
