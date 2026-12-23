_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2416 | Can IT word contacts predict which ZL row carries a doubtful division?


## Distinct question and prior evidence

[E003](../reports/E003_SPACING_REPORT.md) showed that splitting versus joining supplied doubtful spaces reversed a line-end contrast on 529 marked lines. [E1167](../reports/E1167_WITNESS_GAP_ACCOUNTING_REPORT.md) attributed most of one mean difference to the 896 IT-only lines. [E1328](../reports/E1328_FIXED_COUNT_LOCATION_REPLACEMENT_REPORT.md) replaced 611/679 fitting locations at fixed face counts with unresolved effect. [E2129](../reports/E2129_OPTIONAL_CUT_PROJECTION_REPORT.md) used 300 exact nested shared tapes out of 529 affected loci and supplied the candidate locations and group counts. [E2141](../reports/E2141_CONTINUOUS_OPTIONAL_SPACE_REPORT.md) supplied candidate spaces and retained counts, with 338 sites on 246 lines. Here no such positions are given. Determine whether contacts on a strict IT line forecast any recorded ZL uncertainty, relative to a comparable unmarked line. Earlier selection and spacing reports and registry search yielded no duplicate. No test of physical gaps or of the better editor.

## Fixed opportunity


There are 3,035 pairs in 334 mixed strata on 43 sheets, at most 663 disjoint by lines. Outer folds have 576, 724, 444, 1,122 and 169 pairs. Enough for a held-sheet comparison, with substantial dependence. Pairs cover 1,790 distinct lines and 14,768/19,502 strict IT windows. No word features were read for this preflight. Only the original guarded reader may supply strict IT features. No ZL predictor fields, words or position data.

## Fixed laws

Use IT literal lowercase alphabet abcdefghijklmnopqrstuvxyz from the reader. Baseline per row is zero-based rank among all IT ordinary rows of the face divided by max(1, number of such rows minus one), its square, total literal length, first and last word lengths, a raw word length histogram (1 through 9, 10+), raw sign counts and two separate marginal counts L,R over word divisions (last sign left, first sign right). For m divisions add (actual ordered contact counts − LRᵀ/m)/√m. Separately substitute the next cyclic right sign for each right sign, with the identical centering and scaling. No intercept, using first row minus second row. Fit baseline alone, baseline plus contact, baseline plus displacement. Structural keys never enter the features.

Use the five fixed E2412 sheet folds. Weight each training sheet equally and all pairs on a sheet equally. Divide each baseline column by its weighted root mean square fitting difference, setting zero columns to zero. No centering or further scaling. For each model separately minimize weighted mean natural log loss plus λ times squared coefficient norm divided by two. Choose λ from .001, .01, .1, 1 by pooled mean inner held loss over sheets on the four fitting folds rotating one out, larger λ on exact ties. Refit on all four and predict the untouched fifth. Use double precision, suppress columns identically zero in fitting differences only. Require max absolute penalized gradient ≤1e−8 for every fit. Stop on integrity error. Check the implementation on inventions and freeze code before either control or manuscript comparisons.

## Decision and reporting

Mean paired log loss in bits per sheet then equal sheets. Report sign accuracy from the fitted logit, ties at zero get half. Compute gains as baseline and placebo losses respectively minus contact loss. Require at least .01 bits per pair over baseline and strictly positive gain over displacement, both gains strictly positive under every single assessment-sheet omission at fixed fits. Report original split summaries averaging within sheet first. Resample full sheets with replacement 2,000 times, together across models, with NumPy PCG64 seed 24162026 over lexically sorted sheet keys. Endpoints are sorted draws 51 and 1,950 one-based. No significance claim. Audit arithmetic independently from saved logits, decisions, identities and omissions. No refitting after results.


## Frozen controls

Use 20 independent PCG64 seeds [2416,20261221,law,replicate] per law (law 0 planted, 1 nuisance only, 2 omitted cause, replicates 0–19). Each dataset has 40 sheets in five folds by sheet number modulo five, two faces per sheet. Each face has six rows per width 5, 7 and 9 words, in that order. Sample a balanced random permutation of ± signs independently for left and right at the even number m of divisions. Use a and b for + and −. The exterior signs are c. For an independent fair row variable T=±1 insert one extra c inside every word if T is positive. This nuisance is recoverable from word length or single signs. First rank zero, last rank one on each face. Generate independent Bernoulli marks conditionally. Apply the same pairing, tuning and decision.

* Plant. Log odds .7T + 1.25 times the sum of products of touching ± signs divided by √m. Both margins fixed.
* Nuisance. Log odds .7T alone.
* Omitted cause. Additional independent fair U=±1. With probability .8 replace the right sequence by U times the left sequence. Log odds .7T + 1.4U. Conditional on U,T, contacts have no causal role. The resulting association is a specificity challenge, not a statistical null or third gate.

Require ≥16/20 plant calls and ≤1/20 nuisance calls. Report 95% Wilson ranges over independent seeds, effects and omitted-cause results. Preserve failure and do not tune.
