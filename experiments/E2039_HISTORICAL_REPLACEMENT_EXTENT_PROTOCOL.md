_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2039 — Unique replacement sites and exact spans of documented expansion

## Fixed source and question

Karl Gunnar Johansson, Menota, CC BY-SA 4.0. Exact archive
`data/processed/E013/v1/aligned_records.jsonl.gz`, SHA256
3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d.
One producer and one auditor pass. Rebuild every accepted literal
word from common chunks and paired annotation spans. Preserve
63,226 original dispositions, with 59,158 accepted, 4,068
excluded and 21,275 marked changed across 123 source page events.
Reproduce E2027's 8,929 other widths, 1 whole-word pure insertion
and 12,345 one-longer no-insertion comparisons. The same historical
work has extensive prior exposure. Its older exact accesses
remain closed. No Voynich input, image, raw source, external
retrieval, prior numeric ledger or protected role.

## Operation and marker truth

Use the abbreviated spelling as the short word only when the
expanded has exactly one more literal codepoint. Require the
short word to have at least two codepoints for the replacement
test. First exclude the possibility of any single insertion.
For a short index i, the longer prefix before i and the suffix
after its two-unit fragment must match the shorter flanks.

If positions i and j with i less than j both qualify, the
longer prefix retained through short position i matches by
position j. The suffix starting two places after i matches by
position i. Removing longer position i+1 would yield the short
word. A replacement-only relation therefore has at most one site,
and each of its two new units differs from the removed unit.
Qualify the direct enumeration and the independent prefix/suffix
implementation against this property before intake.

Store the unique site when it exists. For a comparison with one
changed marker, calculate its original bounds in both spellings
and test whether the same operation lies inside the marker.
An exact marker must have one short and two long codepoints
whose boundaries coincide with the operation. A broader
compatible marker remains a separate category. Multiple
changed marks and surface-only matches remain separate. Keep
all unassessed widths and absent surface relations. This is an
editorial span test over codepoints and preserves the distinction
between letters, annotated text and physical glyphs.

## Frozen measurements

1. **COVERAGE:** Fraction of the 12,345 one-longer noninsertion
   records with an exact one-to-two marker. Compare with .50.
   This tests whether the exact intervention accounts for most
   of E2027's no-insertion scope.
2. **EXACT_EXTENT:** Fraction of complete replacement-only surface
   matches with an exact marker. Compare with .95 for the
   high-fidelity interpretation of a literal site.
3. **EDGE_MINUS_INTERIOR:** Difference in exact-marker fractions
   between literal first-or-last replacement sites and interior
   sites on the same original pages. Use the smaller count by
   page for support and give each supported page equal weight.
   The margin is .05. This tests how well the surface site
   identifies marker extent at different word positions.

Use 100 eligible or matched events across 25 pages for each
support gate. For the two absolute measures compare equal-page
mean, every deletion and all endpoints of the central 95% range
with the cut. Label ABOVE, BELOW, OPEN or UNASSESSABLE.
For edge-minus-interior use 2,000 fixed-fit page resamples and
all deletions. Direction requires mean and all deletions beyond
the margin and the range wholly on that side of zero. Equivalence
requires every summary inside ±.05. Seeds 2039000, 2039001 and
2039002 follow the order above. Report scope levels separately.
The exact-span outcomes concern this recorded editorial convention.

Qualify exact-span, wider-span, multiple-marker, no-site and insertion
controls, a complete invented source in both phases, the real
producer receipt and relevant regressions. Proof fixtures include
all short binary strings of widths two to four and corresponding
longer strings. Hard 100 s and 768 MiB per local phase. Checkpoint
by page plus bounded source progress. Archive cap 4 MiB decoded
and progress cap 1 MiB per phase. Preserve original partials.
No native retry or scope change. Verify output and receipts only.
