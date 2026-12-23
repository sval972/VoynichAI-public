_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1358 — The word-budget advantage is unresolved at fixed glyph length

4 November 2026. Cycle 57 block 3. Freeze `5bc4237613`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

The continuous generator produced both longer lines and more
words than Voynich. We calculated how many words it expects
when given the actual glyph length, summing over all possible
glyphs and cuts. We also tested the earlier word-budget model.
A model that changes only the chance of a line's glyph length
leaves this conditional forecast unchanged.

At the actual lengths, neither model showed the registered
pattern of predicting too many words. The equal-group means
instead point to underprediction of about .14 to .16 words per
line. Neither model met the preset near-zero criterion. The
word-budget model's count score was slightly higher, but the
gain was uncertain and below the preset point margin. This
shifts attention toward the generated line extent as a source
of the original excess word count. The test does not quantify
its contribution to the unconditional gap.

The calculation uses existing TRAIN fits and receives the
actual glyph length. It leaves open the behavior of RESET,
which was part of the archived comparison, and establishes
no full-line generator, physical length, or language evidence.
Next assess an exact decomposition of the earlier complete-line
word-over-glyph budget advantage. The frozen conditional scores
can separate its glyph-length marginal contribution from its
word-count contribution at fixed length. Check the exact group
and line identities before registration. No intermediate
breakthrough was established.

## Frozen evidence

Equal physical-group means. Intervals are the central 95% of
the paired group resamples. Residuals are observed minus expected.

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| WORD minus CONTINUOUS, bits per line | .003453 [−.020985, .029689] | .009774 [−.012948, .029649] |
| CONTINUOUS residual, words per line | .158873 [.005852, .325512] | .143957 [.001414, .286267] |
| WORD residual, words per line | .162971 [.013117, .324564] | .142722 [.001635, .296036] |

The calibration decisions are unresolved under the registered
overproduction and near-zero rules. Pooled CONTINUOUS residuals
were −.019014/−.006611 ZL/IT and WORD .034706/.036006. These
different weightings do not substitute for the group analysis.
All 682/1,575 lines in 43/45 groups remain. Maximum observed
nonspace lengths were 78 and 114, below the frozen limit of 256.

## Verification and closure

All 100 focused checks passed. A test-only comparison initially
passed integer dictionary keys to a helper that expects strings.
The fixture was corrected before freeze or source access. The
audit summed path masses backward with separately rebuilt rows
and checked the collapsed eligible glyph masses independently.
Every complete conditional count vector normalized. The
producer and audit took 12.93 and 10.89 seconds. Both compressed
outputs total 2,514,718 bytes. Four TRAIN frame and 40 frozen
48% remaining. The secondary window was unavailable.
