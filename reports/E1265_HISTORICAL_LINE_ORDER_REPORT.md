_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1265 — The historical ordering control also remains unresolved

4 November 2026. Cycle 39 block 1. Freeze `c2859c889d`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether the word-pair rules tested on Voynich lines detect
every alternative kept the run's words, its complete first and last
words, and the length and endpoint glyphs at each position. The test
compared 105 runs that had alternatives in both the abbreviated and
expanded readings.

The directed rule scored above equal weighting on average in both
readings. It did not reliably beat the unordered rule, and the
expanded reading's comparison with equal weighting still included
zero. No rule met the frozen joint criterion. This shows that the
fixed-inventory test can be inconclusive even in known writing.
The result limits what we can infer from the earlier Voynich result.

Next check a different prediction on the manuscript. Ask whether
the glyphs just inside two adjacent word edges jointly predict
order beyond the fixed junction glyphs and the separate preferences
of each side. This can use evidence from pairs of whole words that
never recur.

## Frozen evidence

| Contrast, bits per run | FAC, marks retained | DIPL, marks expanded |
| --- | ---: | ---: |
| Directed minus unordered | .01882 [−.02438, .06097] | .02017 [−.02075, .05950] |
| Directed minus uniform | .08563 [.00141, .16178] | .07742 [−.00675, .15398] |
| Unordered minus uniform | .06681 [−.00578, .12710] | .05724 [−.01671, .11915] |

The paired FAC-minus-DIPL gain for directed over uniform was .00821
[−.00659, .02395]. Both readings met the support gate. There were
122 mutable FAC runs and 159 mutable DIPL runs, including 105
common runs in 63 original page events. Pair weights varied among
55 FAC and 57 DIPL common runs, in 38 page events per reading.
No run exceeded the computational cap. All 11,347 runs, 59,158
accepted pairs and 4,068 exclusions remain in the ledger.

The audit independently validated the paired alignments, enumerated
permitted orders and rebuilt the fitted pair counts and resamples.
Both receipts and output hashes were verified. Four derived historical
archive passes are closed. The analysis concerns one edition and
its conservative runs, which can be shorter than physical lines.
The readings have separate allowable order sets. Neither this result
nor E1264 identifies a language or an intermediate breakthrough.
