_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1387 — Does glyph pairing predict across Currier cohorts?

Cycle 63 block 2. Freeze before any new TRAIN file pass.

## Bounded choice

1. Select a full-alphabet comparison with the receiving cohort's ending and
   opening glyph inventories fixed. A transferable interaction favors the
   actual pairings over swaps even when the compact q/y association cannot
   distinguish them. A cohort-specific law can favor a same-cohort fit.
2. Park relaxing the exact-base q/y support gate. E1386 remains closed.
3. Park an inscription reading without independent object and role evidence.

E128 and E1109 test the compact association. E713 tests native junction
ordering and E1266 tests glyphs one position inside fixed junctions. E1317
shows that Currier cohorts can account for much spelling variation. This
endpoint concerns literal junction glyphs, fixed receiving marginals and
transfer of a learned interaction. It supplies neither whole word bases nor
new independent witness evidence.

## Population and matched choices

Use E1165 strict TRAIN EVA frames and the E1142 annotation frame sealed for
E1317/E1386. Keep original group folds and only unanimous A/B classifications
for scoring and fitting. Record all unknown and mixed identities. Use each
within-line boundary, with left word's last literal glyph and right word's
first. Keep SECOND, INTERIOR or LAST from the right word's slot, and capped
length of each word (1, 2, 3, or 4+). In each physical group × role × two
capped lengths cell sort by source index and boundary index. Pair the first
floor(n/2) entries with the next floor(n/2), in order, and retain an odd
remainder as unpaired. Exclude pairs from the same line or with equal glyphs
on either margin. Pair selection never searches for a different counterpart.

For endings a,b and openings x,y, condition on both endings and the unordered
pair of openings. The rivals assign probabilities to (a,x),(b,y) versus
(a,y),(b,x). For any row and column multiplicative factors in a fitted
interaction, both assignments have the same factors, which cancel. The
primary subset is NON_QY, where the y-ending flags are equal or the q-opening
flags are equal, so any single q/y interaction also cancels. All eligible
pairs are secondary. Conditioning on margins does not supply a full line
generator or a history of copying.

## Models and decision

For each donor cohort, role and query fold, count all original junctions in
donor groups outside the query fold. Let W(a,x)=count(a,x)+1/2 for every cell
in the fixed literal alphabet. Assign the actual choice probability
W(a,x)W(b,y) / [W(a,x)W(b,y)+W(a,y)W(b,x)]. Use OTHER and OWN donor cohorts.
NULL is exactly 1/2. No likelihood calibration, context search, or refit.

Before any fit in either view, require each receiving cohort to have at least
60 NON_QY pairs in at least six groups and three folds. For every fold used
for scoring require each donor cohort to contribute at least 200 original
boundaries in five fitting groups. Failure yields support only. Score equal
physical-group bits per pair for OTHER minus NULL and OWN minus OTHER.
Resample 2,000 groups, seeds 1387000–1387003 in view then A/B order, paired
between model contrasts. Bidirectional transfer requires OTHER minus NULL
premium requires OWN minus OTHER >.02 with lower bound >0 for that cohort
in both views. Small premium requires all four ranges within [-.02,.02].
Report those outcomes separately and retain ALL as descriptive. A positive
transfer result concerns a fixed predictive law, not historical origin or
causal attribution to the Currier categories.

## Access and audit

One SHA-bound pass on each of three files per phase. Independently reconstruct
pair assignment and fitting counts by direct exclusion versus total-minus-fold
counts. Verify exactly normalized swap probabilities, row and column
cancellation, the compact q/y control and joint support gating using invented
fixtures. Preserve numeric event identities, matched choices and exclusions.
Cap phases at 90 seconds, 4 MiB decoded per input and 8 MiB combined output.
No raw, protected, image, external or old verifier access. Preserve original
partials and retire unused passes after failure.
