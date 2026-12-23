_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1343 — Too few donor choices distinguish context-weighted reuse

4 November 2026. Cycle 54 block 3. Freeze `de35b8e191`.
Outcome `UNASSESSABLE_DONOR_CONTEXT`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether an earlier Voynich word is more likely to recur
when both occurrences follow the same kind of ending. Three models
would have spread the same fixed reuse chance over the same earlier
words. One favors matching endings, one favors opposite endings,
and one treats all eligible occurrences equally. The recipient's
first glyph and length were supplied to each model.

There were hundreds of targets with an eligible prior word. Most
could not distinguish the rules. For example, if the pool contains
only one spelling, reweighting occurrences cannot change its total
probability. Only 28 ZL and 81 IT targets had donor distributions
that could differ. The minimum was 100 in each reading. The test
stopped before fitting or scoring the spelling models. Whether
ending context affects reuse remains open.

This constraint applies to the registered same-line, same-length
and same-first-glyph pools. Widening those pools would change the
prediction. The next block should screen a different source of
evidence. One bounded option is to check whether an already
admitted TRAIN image panel can distinguish visible joining to a
word's own interior from joining across a recorded boundary.
That would constrain a graphic interpretation, with source history
and exact permission checked before any page access. If suitable
evidence is unavailable, park the option and choose a distinct
TRAIN mechanism. No intermediate breakthrough was established.

## Frozen support

| Reading | Eligible targets | Nonempty pools | Distinguishing targets | Groups with distinguishing targets | Observed reuse among those targets |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 4,917 | 725 | 28 | 14 | 9 |
| IT EVA | 11,766 | 1,727 | 81 | 24 | 31 |

The minimum was 100 distinguishing targets and 15 physical groups
per reading. ZL fell short on both criteria. IT fell short on target
count. The last column is descriptive and does not estimate a
relative advantage. Both ledgers retain all eligible target identities,
including fallback cases, and 12/108 excluded line identities.

## Verification and closure

All 42 focused checks passed, including an end-to-end invented
comparison, fold isolation, suffix normalization and donor mass
conservation. The audit rebuilt each prefix independently and
reproduced all 16,683 target records and the absence of scores.
The two compressed packets are byte-identical, 113,869 bytes
each. Producer and audit took .65 and .88 seconds. Four TRAIN
remaining. The secondary window was unavailable.
