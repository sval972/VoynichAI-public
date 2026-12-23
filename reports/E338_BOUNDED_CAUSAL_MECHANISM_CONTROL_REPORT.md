# E338: bounded full-word mechanism sensitivity controls

Independent arithmetic audit PASS; 5/5 registered gates PASS. The frozen LOCAL predictor detects the full-word edit signal in 4/4 artificial streams. Neither negative role has a LOCAL-over-POOL detection in its four streams. This is supplied two-letter control performance, not manuscript copying, source/key recovery or decipherment. [Protocol](../experiments/E338_bounded_causal_mechanism_control_protocol.md); [validation](../results/E338/v1/validation.json).

## Fixed experiment

Twelve independent seeded worlds each generate 512 consecutive word pairs after one initial RAW word. First 256 pairs fit the predictors; the next 256 are reserved for scoring. Observed previous words may condition predictions, including the boundary previous word, but no reserved target enters parameter or pool fitting. All probabilities include STOP/EOS and generate length. Empty words remain. No finite vocabulary or target-length conditioning is used.

IID words use a/b/EOS probabilities 2/5,2/5,1/5. ENDING_ONLY changes just the first emission toward the preceding last character (7/10 versus 1/10, with EOS1/5); later events use RAW. FULL_WORD_EDIT chooses once per word between ENDING and an edit channel at equal weights. Its interior COPY/DELETE/SUBSTITUTE/INSERT/STOP row is 84/100,5/100,5/100,5/100,1/100; at input end INSERT/STOP are1/5,4/5. Insertion/substitution letters are uniform. Exact integer categorical draws and every event trace are preserved. Limits are typed failures, never truncations or resampling; none occurred.

All learned predictors use the E336 heuristic alignment estimator and E337 context reference, fixed actionalpha1/2, characteralpha1/10, endingstrength20 and editmixture1/4. POOL retains precisely training-parent occurrences matched by length and ending; unsupported LOCAL and POOL both equal ENDING. RAW and standalone EDIT are also reported. No weight/rate/sample/threshold selection follows the outcome.

## Reserved observations

| Generated mechanism | Streams | Reserved pairs | LOCAL gain over ENDING, bits/word | LOCAL gain over POOL, bits/word | Detections over both | Supported / all pairs |
|---|---:|---:|---:|---:|---:|---:|
| IID | 4 | 1024 | -0.030613 | -0.006546 | 0/4 | 981/1024 |
| ENDING_ONLY | 4 | 1024 | -0.060742 | -0.019154 | 0/4 | 990/1024 |
| FULL_WORD_EDIT | 4 | 1024 | 0.865721 | 0.638832 | 4/4 | 965/1024 |

Detection requires more than0.05bits/target improvement over both ENDING and POOL. The positive gate also requires at least3/4worlds and both role means above that margin; specificity requires at most1/4LOCAL-over-POOL detections and mean gain<=0.05in each negative role. These are finite descriptive benchmarks, not calibrated significance tests or a population false-positive bound. All world values, losses, support, known/novel parents and failures are preserved in world grades. Equal-world and token weighting coincide here because every world has256reserved targets. The positive's learned LOCAL mixture improves both references even though its edit weight differs from the true1/2generator; this is one fixed case, not a general estimator guarantee.

- all12_replays_fit_counts_3072_predictions_10_fixtures_exact: **PASS**.
- fullword_positive_ge3_worlds_and_mean_gt005_both: **PASS**.
- each_negative_le1_world_and_mean_le005: **PASS**.
- all_targets_retained_supported_ge3_worlds_shared_fallback: **PASS**.
- operational_producer1200_independent1800_peak1GiB: **PASS**.

## Independent checks and limits

All6,144generated pairs,6,156generated words and31,516event traces replay. The auditor independently reconstructs all fitting alignments, tie counts, action/emission/source/ending/pool counts and3,072reserved predictions (15,360exact word densities), using a backwards suffix path recurrence distinct from the forward producer. All10new generator scientific fixtures pass, including normalization, empty words, copy/change/delete/add paths, early stopping, exact draws, input retention and typed limits. Predictions freeze before role grading. Bit-loss summaries are binary64 with1e-8comparison tolerance; no case is near the margin within that tolerance. Exact densities, rather than rounded losses, are preserved.

Producer26.088s/peak27.72MiB; independentmath22.632s/total66.718s. 36,699prior bindings intact. Both guards closed/no physical storage events. CPUonly/noGPU/Azure/publication/contact/reset or native pair count.

This qualifies sensitivity and two restricted negative laws. Natural grammar, morphology, topic and finite-pool fitting are not represented by these negatives. A positive manuscript result would show a predictive distinction within this comparison, not copying, nonsemantic text, language or sounds. Next source-faithful Latin/English word contrasts from preserved FIT-only boundaries, completion of E333/E334 and internal paper v0.5, then a separately preregistered limited native test if support permits. Do not reopen the old conditional-null or historical context grids.

## Plain-language explanation

**Question.** Can our comparison detect a known dependence on the full previous word without confusing it with a dependence on the ending alone?

**Approach.** Generate three kinds of small artificial text: independent words, words whose first letter depends on the previous ending, and words partly made by copying/changing the previous word. Learn from one part and score a separate part.

**Findings.** The full previous word helps in all four deliberate copying streams. It does not pass the detection margin in either group of four simpler streams.

**Limitations.** Ordinary meaningful language is more complicated than these controls. Success here does not mean the manuscript was copied or has been read.

**Next step.** Check real source-word contrasts, then a small manuscript prediction study with all exclusions and uncertainty retained.
