# E1793 — The cross-line edit excess survives removal of one leading q

## In plain language

One leading q is an established cue for predicting spelling. We
asked whether the cross-line surplus of similar words could be
explained by variation in that cue plus exact copying. We took
off one leading q wherever a spelling had a remainder, without
changing the words' positions or which pairs were compared. The
copy model could then match the new exact-repeat rate.

The observed one-edit rate still exceeds the copy-only ceiling
in both transcriptions and both ways of counting signs. Removing
q turns 541 former one-edit pairs into exact matches. It also
brings more formerly distant pairs to one edit apart. The
surplus therefore survives this particular normalization.
Next check whether it also survives a stricter agreement rule
that uses only lines with identical complete retained tails.

## Frozen evidence

**EXCESS_AFTER_LEADING_Q_REMOVAL**, byte-identical **AUDIT_PASS**.
Every comparison retains 68,600 pairs across 41 groups. Exact
matches rise from 1,696 to 2,237. One-edit counts rise from
4,813 to 6,063 in EVA and 5,379 to 6,600 in STA1. The
respectively 1,791 and 1,762 newly near pairs originate in the
old two-or-more-edits category.

| Reading and units | Normalized observed edit rate | Matched copy-only upper bound | Smallest full/deletion gap |
| --- | ---: | ---: | ---: |
| ZL EVA | .089566 | .048907 | .030338 |
| ZL STA1 | .114050 | .066334 | .038019 |
| IT EVA | .089566 | .059680 | .019510 |
| IT STA1 | .114050 | .081194 | .023146 |

All panels clear the same .005 guard and margin as E1784.
The normalized laws add the original fitted probabilities when
forms merge. Archived leading spans verify the removed atom
for 956 ZL and 2,127 IT strict tail occurrences. Every known
canonical remainder in the fold stocks has the same STA1
sequence as the corresponding contraction.

This is a robustness result within adaptive aligned TRAIN.
It rules out the specified explanation using variation in
one leading q and exact copying. It supplies no historical
prefix identity, translation or certified intermediate
breakthrough. Both derived TRAIN passes are closed.
Producer 26.89 seconds, auditor 51.85 seconds, under 102 MB.
[Protocol](../experiments/E1793_LEADING_Q_EDIT_ROBUSTNESS_PROTOCOL.md)
and closure.
