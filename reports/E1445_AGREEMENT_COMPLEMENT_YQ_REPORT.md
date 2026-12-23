# The agreement-trained y cue transfers in IT, with ZL unresolved

4 November 2026. Cycle 75 block 1. E1445 frozen at `5d729d14a6`.
UNRESOLVED, AUDIT_PASS.

## Plain-language account

The previous study recovered the known link between a word ending
in `y` and the next word beginning with `q`. Both transcriptions
agreed at every junction that study retained. We trained the same
forecast on those agreed junctions and tested it on the excluded
junctions in each transcription. Each forecast used only other
training folios. The excluded words stayed in their original
transcription and were never aligned with another witness's words.

The cue improved prediction in IT. In ZL the pooled gain was nearly
the same, but the uncertainty interval crossed zero when each
physical group received equal weight. Both transcriptions had
enough cases, and the joint rule remains unresolved. A next test
can compare the results on the same manuscript loci, to see how
much the different coverage matters.

## Observations

Scores are y-model minus BASE, in bits per supported target with
equal physical-group weights and paired 95% resampling intervals.
The pooled column weights each supported target equally.

| Witness | Eligible complement | Supported (groups) | Supported q openings | Equal-group gain and interval | Pooled gain |
|---|---:|---:|---:|---:|---:|
| ZL | 1,086 | 1,007 (35) | 181 | .01140 [−.06056, .07018] | .05362 |
| IT | 8,736 | 8,017 (44) | 1,309 | .05356 [.03513, .07230] | .05266 |

Both passed the registered support gate. Supported means that the
off-fold agreement training data contained at least five examples
of each y flag in the exact length-and-role cell. Empty remainders
excluded 5 ZL and 31 IT cases before support assessment.

| Exclusion reason | ZL supported / eligible | ZL pooled gain | IT supported / eligible | IT pooled gain |
|---|---:|---:|---:|---:|
| Witness missing at locus | 28 / 32 | .12408 | 6,987 / 7,627 | .05189 |
| Word counts differ | 683 / 739 | .06046 | 734 / 794 | .06343 |
| Local remainder spellings differ | 296 / 315 | .03118 | 296 / 315 | .04433 |

Reason-specific values are descriptive. Their different
denominators make comparisons sensitive to coverage and weighting.
The audit verified all 3,909 original agreement identities and
7,818 prior score vectors, and reproduced all 9,024 supported
complement scores. Six exact TRAIN-derived passes closed.

## Inference and next decision

IT gives evidence that the cue extends beyond the strict
agreement subset in that witness. ZL does not clear the same
criterion, and the study cannot establish joint transport.
The witnesses are not independent manuscript samples. This
result falls below the intermediate breakthrough standard.

Next screen a coverage attribution on saved numeric scores.
Match shared locus IDs with supported complement targets in both
witnesses, preserve reasons and original positions, and give both
the same locus and physical-group weights. Do not align the
individual words at rejected loci. If the witness contrast shrinks
under equal coverage, that favors a coverage explanation for the
former gap. A remaining gap would still have multiple possible
causes, including which words each witness retains within a locus.
