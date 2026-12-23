# E1351 — Repeat concentration is unresolved across paired uncertain-spacing policies

4 November 2026. Cycle 56 block 1. Freeze `a1d45b6eba`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

We compared two predefined readings of the same 525 Voynich lines.
One splits at uncertain spaces and the other joins across them.
Both retain every glyph. For each reading we asked whether exact
spellings repeat within a line more often than expected from the
physical group's vocabulary. The reference preserves word lengths
and whether a word is first, interior or last.

The joined reading had about 19 extra repeats per 1,000 comparable
same-length pairs, with a range above zero. The split reading had
about eight extra repeats per 1,000, with a range that includes
zero. The paired difference was too uncertain to establish either
a difference or practical equivalence. The result therefore leaves
robustness to these two spacing readings unresolved.

The policies share one transcription and the lines were selected
because their tokenization changes. This result concerns that
panel. The number of eligible pairs changes when words join, so
the raw repeat counts cannot establish the direction of the
adjusted effect. Neither reading is confirmed as physical spacing.
Next screen a test of whether repeated pairs whose word spans are
identical in both policies carry the same concentration signal.
That would use a common set of glyph spans and could separate a
robust core from effects of changing token boundaries. This
block established no intermediate breakthrough.

## Frozen evidence

Per matched same-length pair, with equal weighting over 51 cells
and shared physical-group resamples.

| Policy | All pairs | Same-length pairs | Matched pairs / groups | Observed | Expected | Residual and central 95% range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Split | 25,368 | 4,166 | 3,925 / 39 | .044248 | .035985 | .008263 [−.000793, .018272] |
| Join | 18,321 | 3,023 | 2,834 / 37 | .051313 | .032174 | .019139 [.005996, .034384] |

Both support gates passed. Split minus join was
−.010876 [−.024554, .001378]. The joint positive criterion
missed in split. The paired interval crossed zero and extended
beyond the ±.005 equivalence margin. There were 241 unmatched
same-length pairs under split and 189 under join. All 525
paired identities in 41 groups and 686 source exclusions
remain in the numeric ledger.

## Verification and closure

All 74 focused checks passed. The audit counted exact equal
pairs by direct enumeration, verified the exact role-preserving
references and reproduced the shared group resamples. Producer
and audit took .56 and .41 seconds. Both compressed packets
total 75,787 bytes. Two derived TRAIN passes closed. Weekly
allowance was 51% used and 49% remaining. The secondary
window was unavailable.
