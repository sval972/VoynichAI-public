# E2145. Edge and interior edit constraints both remain open overall

## In plain language

We picked an earlier word for each target using only
words already recorded before it on that page and
in the same line role. The earlier word had to have
examples in the training stock of spellings that
differ at one edge sign and examples that differ at
one interior sign. We then checked the actual target,
allowing either kind of change but keeping length and
the designated edge markers fixed.

Most of the observed differences were at word edges.
The comparison also accounts for which changes the
ordinary spelling models already expect for each
particular earlier word. After that adjustment, the
result did not reliably prefer either restriction
across both spelling baselines and transcriptions.
Too few of the ZL differences were interior changes
when only the immediately preceding word was used.
The tested copying rules remain possible within
these bounds.

The next test keeps the whole count of directed
neighboring signs fixed. It swaps the ends of two
actual words where they share a sign and measures
whether longer context can still tell the original
spellings from the crossed ones.

## Frozen evidence

**OPEN_OR_MIXED**. The closest qualifying anchor
among the previous three same-page same-role slots
is selected without the target spelling or shape.
EDGE includes the first and last two signs of a word
of width at least five. INTERIOR includes every other
position. Variants are exact single replacements with
matching typed width, initial-q and final-y and are
known in the outside-fold vocabulary.

| Witness and scope | Targets / groups | Edge / interior events | Groups with events | Support |
| --- | ---: | ---: | ---: | --- |
| ZL, all | 2,705 / 38 | 31 / 9 | 16 | Pass |
| IT, all | 7,621 / 44 | 86 / 13 | 26 | Pass |
| ZL, immediate | 1,373 / 38 | 15 / 3 | 10 | Insufficient |
| IT, immediate | 3,880 / 44 | 43 / 7 | 21 | Pass |

The observed event counts are pooled. The signed
effects use equal physical-group weight and compare
interior and edge after adjusting for the actual
anchor's reference mass in both categories. Positive
would exceed the edge-only enrichment bound. Negative
would exceed the corresponding interior-only bound
in the opposite direction. All values below are per
1,000 selected targets, with a margin of two.

| Scope | TYPED2 residual [paired range] | GROUP2 residual [paired range] |
| --- | ---: | ---: |
| ZL, all | −0.145 [−1.786, 1.661] EQUIVALENT | −0.597 [−3.127, 1.582] OPEN |
| IT, all | −0.818 [−1.756, −0.037] EQUIVALENT | −1.079 [−2.525, 0.091] OPEN |
| ZL, immediate | Insufficient | Insufficient |
| IT, immediate | −0.653 [−2.028, 0.603] OPEN | −0.737 [−2.726, 0.769] OPEN |

All point estimates are negative. Even the IT
TYPED2 range entirely below zero stays within the
predeclared equivalence margin. There is no signed
exclusion or joint equivalence. Do not equate the
raw predominance of edge events with the paired
test. Observed edge rates are 18.291 and 17.901 per
1,000 ZL/IT, compared with model ranges of 5.417 to
5.795 and 4.335 to 4.561. Observed interior rates are
1.787 and 1.116. Those aggregate marginal diagnostics
are distinct from the per-anchor residual.

The source retains 259/288 first same-page role slots
and 2,036/4,767 targets with earlier words but no eligible
anchor. Lags one, two and three contribute 1,373/806/526
ZL and 3,880/2,256/1,485 IT. No weight on any mixture
component is estimated. The constraint does not apply to
arbitrary additional donors or changes in the baseline
spelling law. This is related adaptive TRAIN evidence,
with no language, physical unit, reading or certified
intermediate breakthrough.

## Verification and closure

Native producer 18.327 s, auditor 17.547 s. Maximum
delta 1.776e−15. Independent checks reconstruct all
opportunities, lag counts, residuals, decisions and
deletions from the recorded output. Both full owned
paths and 84 regressions pass. Both exact strict E008
TRAIN passes close. No protected, historical, raw,
image or external material entered.

[Protocol](../experiments/E2145_NEAR_VARIANT_EDIT_LOCATION_PROTOCOL.md) |
Closure
