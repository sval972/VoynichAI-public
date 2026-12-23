# E106 fixed q/y compression protocol v1

2026-09-30. Register before fitting new models. Adaptive development follow-up to E105; no independent confirmation, causality, language or sound claim.

## Data and fixed predictions

Four sources: IT_EVA,IT_STA,ZL_EVA,ZL_STA. Same strict E017 budget512 draws, all five folds x16 repetitions. Reconstruct 1,536 fitting boundary rows from saved E017 model counts; use saved192 evaluation rows/draw. No new text, group selection or main holdout. Unit spellings y and q are literal EVA, or their unique scoped E008 STA codes (expected A2,D1, verify not assume). Other sources are not needed to test this particular model restriction; no cross-language diagnosis.

Predict: average CTX-minus-QY loss is positive in all four sources. Do not predict that QY must equal or beat full EDGE. Report every fold mean and individual-draw sign, the compact/full difference, and contrary results. The q/y focus was motivated before E105 and its prominence is now observed; this is not a newly untouched test.

## Models and equations

Reuse fitted vocabulary+UNK and the E017 alpha=1/2, strength=20 CTX distribution P0(t|c). Binary b=[previous ending is the documented y unit]. Aggregate training counts n(b,c,t), N(b,c). Define YEND P1(t|b,c)=[n(b,c,t)+20 P0(t|c)]/[N(b,c)+20]. This replaces the rich previous-ending category with two categories but still predicts all initial units.

If q is in fitting vocabulary, let p=P0(q|c), r=P1(q|b,c). Define QY(q|b,c)=r, and QY(t!=q|b,c)=(1-r)*P0(t|c)/(1-p). Thus QY changes only total mass assigned to q versus everything else, preserving CTX's conditional proportions among the other symbols including UNK. If q is absent in fitting vocabulary, QY=P0 for every target; never designate UNK as q or inspect evaluation to create a target. Unseen binary context backs off exactly to CTX. All probabilities positive and sum to1. Do not tune strength or choose any other pair.

Retain original CTX and EDGE probabilities, and verify reconstructed originals. Store YEND/QY complete model summaries and evaluated target probabilities. For every distinct evaluation (b,c), verify full-distribution normalization and factorization numerically; store counts checked. No deletion or outcome-dependent resampling. In QY, per-token CTX-minus-QY gain equals the binary q-event log probability ratio; explicitly check this identity, including unknown outcomes.

## Reporting

Primary: mean CTX-minus-QY loss and QY-minus-EDGE loss (positive latter means full EDGE is better). Secondary: CTX-minus-YEND and QY-minus-YEND (positive means YEND better). Include all-target and known-target occurrence-weighted means, 5 fold means, 80 individual-draw summaries, binary joint-cell contributions with counts, and fitted support (q absent, ending y absent, unseen binary contexts). Same192 counts/draw make all-target mean over draws equal pooled mean; known-only requires actual counts. No significance threshold, reference distribution, best-pair search or percentage explained. Do not infer complete grammar when a small model works.

The two models change probability assignment and capacity. A model comparison is not a physical deletion of a historical writing rule. Either outcome informs the next bounded localization test; no new hyperparameter sweep.

## Correctness and operations

Tests: normalized distributions with UNK, exact complement factorization, absent-q fallback even when evaluation is q, unseen-context fallback, different non-q training labels do not alter QY q-event gain when shared CTX q mass is equal, y category correct in STA, empty-training rejection, and exact rational fixture. Independent implementation reconstructs integer tables and rational probabilities for every fit/evaluation, original scores, all summaries and contributions. Verify prior hashes and source selections. Preserve failures.

Expected short local CPU run (under five minutes), <30MB additional output; no GPU, Azure, downloads or held-out material. Plain-language report and local commit. No launch of a prolonged machine-bound job is required.
