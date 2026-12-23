# E1304 — Generic neighbors and donor bridges remain hard to distinguish

## Plain language

We compared two rules for predicting words that differ from
an earlier donor by exactly two glyphs. One rule favored any
candidate with a similar spelling on an earlier line. The
other favored candidates only when that similar spelling
also connects the candidate to the donor. Both rules were
tested on all original pairs, including those with no
earlier neighbor.

The broader rule scored a little better in both transcriptions,
but the uncertainty ranges include zero. The comparison does
not identify which rule predicts better. A distinct next
question is whether the presence of an earlier neighbor helps
predict a previously unattested spelling without being given
the two-change relationship to a specific donor.

## Frozen results

Freeze `71a01742ea`. All 1,492 ZL and 17,850 IT pairs were
retained across 29 and 41 groups. Of these, 646 and 8,740
had a generic neighbor without a bridge. A further 429 and
3,027 had no earlier one-change neighbor. The E1300 bridge
scores and E1303 coverage counts were reproduced.

| Contrast, bits per pair | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| NEIGHBOR minus BRIDGE | +.01372 [−.06244, +.08072] | +.02066 [−.01025, +.05004] |
| NEIGHBOR minus BASE | +.07085 [−.01709, +.15102] | +.04923 [+.00559, +.09207] |
| BRIDGE minus BASE | +.05712 [+.00212, +.11719] | +.02857 [+.00314, +.05831] |

The means weight physical groups equally. The pooled
NEIGHBOR minus BRIDGE gains were +.02942 and +.03691.
Observed generic-neighbor counts were 1,063 and 14,823,
against BASE expectations of 913.71 and 13,733.34. There
were 417 and 6,083 observed bridges, against 333.99 and
5,493.28 expected. No law beat both rivals in both witnesses.
The registered outcome is `UNRESOLVED`. The test leaves
spelling mechanism and meaning open. No intermediate
breakthrough follows.

Six owned checks and both metadata preflights passed.
Producer 46.68 s, independent audit 54.57 s. Four derived
TRAIN frame and twelve archive passes closed. See
[the protocol](../experiments/E1304_NEIGHBOR_VERSUS_BRIDGE_PROTOCOL.md)
and the closure.
