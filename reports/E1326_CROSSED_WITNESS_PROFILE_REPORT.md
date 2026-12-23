_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1326 — Both coverage and fitted laws matter to the continuation comparison

4 November 2026. Cycle 51 block 1. Freeze `c3e87ed052`.
Primary outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

IT had favored using detailed rules after a word begins, while ZL left
the question unresolved. We matched the manuscript locations that both
transcriptions represented and then scored each version of those lines
with both sets of frozen models. This separates the change in fitted
rules from the change in the text being scored on shared locations.

We matched 679 lines in 43 groups. Matching reduced the earlier gap
between the native comparisons from about .75 to .27 bits per line.
On those shared lines, the IT-fitted models favored continuation more
than the ZL-fitted models did, whichever transcription they scored.
Changing just the text from ZL to IT pointed in the opposite direction
on average, with uncertainty including zero. That uncertainty was too
wide to conclude that the observed text makes a practically negligible
difference, so the frozen fit-linked decision remained unresolved.

The result changes the next question. The two model families were
estimated on different eligible lines. Test whether the fitted difference
persists when each family learns from the same physical locations and
uses the same profile class membership, while retaining its own text.
First verify that suitable TRAIN class records and exact native replay
are feasible. No witness is ground truth. This test identifies no
historical cause, decipherment or intermediate breakthrough.

## Frozen comparison

The cells show mean continuation minus onset in bits per shared line,
with equal physical-group weight. Positive favors continuation.

| Fitted models | ZL observations | IT observations |
| --- | ---: | ---: |
| ZL | −.050911 | −.152406 |
| IT | .330216 | .214797 |

| Change | Mean | Central 95% group-resampling range |
| --- | ---: | ---: |
| Switch to IT observations under ZL fit | −.101494 | [−.249135, .037200] |
| Switch to IT observations under IT fit | −.115419 | [−.254901, .015158] |
| Switch to IT fit with ZL observations | .381127 | [.056510, .675282] |
| Switch to IT fit with IT observations | .367203 | [.036394, .662612] |
| Interaction | −.013925 | [−.104977, .081371] |
| Matched diagonal difference | .265709 | [−.075253, .596872] |

Both fitted-law changes met the positive margin. Neither observation
range was contained within ±.15. Their axis-average effects were
.374165 for the fitted laws and −.108457 for observations. The original
native comparison gave .698062 IT and −.049593 ZL bits per line, a
difference of .747654. The reduction of .481946 after matching includes
coverage and reweighting and is descriptive. The missing counterparts
remain unknown.

Exactly 441 shared tails matched in spelling, 584 shared lines matched
in word count, and 554 tails matched in word lengths. The full matching
ledger retains all 679 pairs, three ZL-only and 896 IT-only locations.
The native diagonal scores reproduced the E1325 means in the original
bits-per-glyph units. The models always use their own fitted profiles and
each observation's exact word lengths. The first word remains latent.

## Verification and closure

Independent sorted matching, row, absorption, shape and class calculations
reproduced the match ledger, score cells and paired draws. Thirty-four
source-free checks passed. Producer time was 80.05 seconds and audit time
was 52.93 seconds. The two numeric and identity packets total 502,127
compressed bytes and contain no spellings or length vectors.

All eight exact derived TRAIN passes are closed. No new fit, raw or
measured 48% used and 52% remaining. The secondary window was unavailable.
