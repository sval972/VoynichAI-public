# E1371 — A shared substitution family improves projected line scores

4 November 2026, cycle 60 block 1. Producer EDIT_WINS. Original audit incomplete.

## Plain-language account

We compared three ways to predict the words on a line. One redraws a word family for every word. One shares an exact spelling across the line. The third shares a family of words linked by single-glyph substitutions. All three give each individual word the same overall probability, so any score difference comes from how they combine words.

The shared substitution family scored better than both controls in both transcriptions. The independent calculation matched the verdict and all line records within tolerance. It then stopped when it counted two fewer negative-scoring ZL groups in a secondary diagnostic. Several producer group scores were effectively zero, where floating-point rounding can change a sign.

The primary score margins are large compared with that numerical tolerance. The original audit remains incomplete, and the next generation protocol should explicitly verify whether the decision is stable before testing whether this model produces the observed concentration of related words.

## Producer results

Equal-group means and paired 95% ranges, in bits per original tail slot. The models know how many tail slots there are. A slot whose spelling is absent from its fitting vocabulary is projected to UNKNOWN and contributes zero to the contrast.

| Contrast | ZL | IT |
|---|---:|---:|
| Shared substitution family minus redraw | +.033420 [.002919, .072766] | +.030549 [.007019, .056563] |
| Shared substitution family minus shared exact spelling | +.042288 [.025514, .063641] | +.056297 [.039157, .077238] |
| Shared exact spelling minus redraw | −.008868 [−.035311, .025073] | −.025748 [−.043118, −.006609] |

The fitting vocabulary covered 3,700 of 5,000 ZL and 10,119 of 12,676 IT slots. All 2,257 lines remain in the analysis. The pooled EDIT-over-REDRAW gains are smaller, +.016803 and +.004682 bits per slot. Nineteen groups in each view have a negative producer EDIT-over-REDRAW gain.

## Audit status and limits

The producer summed over possible line families. The auditor independently updated family probabilities one word at a time. The recursive verifier compared the outcome and both views, including every line score, before failing at the ZL EDIT-minus-EXACT count of negative groups (9 versus 11). The owned producer result has five ZL groups within (10^{-9}) bits per slot of zero on that contrast. Each line score matched within (10^{-9}) bits, and each line has at least one slot. Dividing group sums by slot counts therefore bounds any group score change at the same scale. Averaging and interpolating the same bootstrap draws preserves that bound. This bound is much smaller than the margins for the frozen win criterion. It does not settle the tie diagnostic or replace the failed original receipt.

Four TRAIN frame passes are closed under freeze `26a59ca8a1`. The model supplies tail counts, hides unknown literal spellings and treats word order as exchangeable. It has not demonstrated recurrence calibration, a historical production process, language or a reading. This is below the intermediate-breakthrough standard.
