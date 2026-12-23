# E017: equal-budget excluded-group boundary prediction, v1

Frozen 2026-09-19 after E016 commit 6bb1e35, before E017 fold support or predictive outcomes. Prior E005–E016 findings are known; this is an exploratory comparison, not untouched-main-holdout confirmation. E017 draft remains preserved.

## Plain-language explanation

Does the preceding word ending help predict the next beginning on source pages excluded from fitting? Give the historical and Voynich controls the same amount of fitting/evaluation text, preserve the fixed unit choices, and compare deliberately small predictors. Artificial independent and coupled examples check what the procedure can recover. No new context-depth search or translation claim.

## Sources, groups and prospective support

Reuse exactly E015 candidate four-word windows and all 16 source/unit configurations. No new source, filtering, grouping, normalization or unit definitions. Native main-train folios use the existing E005 five development folds. Historical source-group IDs are E013 original page-event paths, not printed labels or inferred physical folios. Sort those group IDs by SHA-256 of UTF-8('E017-historical-fold-v1|' + group ID), then assign successive IDs to folds 0,1,2,3,4 cyclically. Record the complete mapping. No text outcome informs assignment.

For each of five excluded-group folds, fitting uses windows from the other four folds and evaluation uses only that fold. A family passes only if every fold has at least 512 fitting windows from at least four source groups and at least 64 evaluation windows from at least two source groups. Preserve all counts and failed gates; omit the whole family if any fold fails. Do not reduce budgets or select favorable folds. Historical levels/units share the same family support and draws. All native text remains in main train; main validation/test are untouched.

Fitting budgets: 128 and 512 windows (384 and 1,536 word-boundary examples). Evaluation: 64 windows (192 boundaries). Per fold use 16 fixed repetitions, indices 0..15. Draw an ordered 512-window fitting sample without replacement with seeded('E017-fit-v1', E015 family fingerprint, fold, repetition); use its first 128 for the smaller nested budget, then sort selected indices for processing. Draw 64 evaluation windows with seeded('E017-eval-v1', fingerprint, fold, repetition), shared across both budgets and all representations. Samples repeat across repetitions; they are not independent manuscripts or confidence replicates. No observed pair crosses an original four-word window.

## Fixed prediction task and models

For each boundary j=0,1,2 in a four-word window, Y is the first unit of the next word, X the final unit of the preceding word. Supplied control context C is (min(3, preceding unit length), min(3, next unit length), j). These are conditional predictions with observed preceding text and supplied next-word length, not predictions of word boundaries/stopping. EVA/STA and historical C/M definitions remain exactly as E015.

Build the output vocabulary only from first-unit outcomes in the fitting examples. Sort observed unit strings, assign IDs 1..K, and reserve ID 0 for any unseen evaluation outcome. Keep the actual unseen unit in an audit field. The predictive alphabet has A=K+1 outcomes, including the never-observed-in-fitting unknown bucket. X retains its actual unit string as a context; an unseen context backs off, without deriving a vocabulary from evaluation text.

For outcome y, fixed additive alpha=0.5 and backoff strength t=20:

U(y) = (n_y + alpha) / (N + alpha*A).
CTX(y|C) = (n_(C,y) + t*U(y)) / (n_C + t).
EDGE(y|X,C) = (n_(X,C,y) + t*CTX(y|C)) / (n_(X,C) + t).

All fit counts use the identical sampled boundary examples. No hyperparameter or vocabulary threshold tuning, feature search, neural fitting or extra history. All probabilities must be positive and normalized. Save complete fitting counts, vocabulary, context totals, nominal capacity (not effective degrees of freedom) and every evaluation probability/loss. New matched-task models do not alter E011's sealed predictors or generations.

Primary paired gain: CTX log loss minus EDGE log loss, bits per boundary. Secondary gains: U minus CTX and U minus EDGE. Save all model losses. Positive gain means improvement by this particular fixed predictor, not true conditional MI, grammar, semantics or a historical cause; baseline/contextual approximation errors differ as derived in the E016 methodological note.

Primary averages include all evaluation boundaries after the declared unseen mapping. Report unseen-target rates, unseen C/(X,C) contexts and previous-end units unseen in fitting. Prespecified sensitivity scores only boundaries with known target units, using the same fitted models and probabilities without renormalization. Keep known counts and pooled known-boundary means; if no known targets, use null and disclose, not an imputed zero. This sensitivity is selected by vocabulary support and not a replacement primary endpoint.

## Summaries and comparisons

Save per-family/configuration/budget/fold/repetition scores and coverage. Main aggregate pools equal-sized evaluation samples over all five folds and 16 repetitions, equivalent to equal-fold weighting here. Report each fold's mean and min/max/linearly interpolated 2.5/97.5 percentiles over the 80 fixed sampling records. These describe conditional resampling variation, not population confidence intervals. Known-target sensitivity pools losses over its actual known-boundary denominator.

Retain all native-minus-historical primary-gain differences at matching nominal budget/fold/repetition indices, with no content or manuscript matching implied. Retain paired historical expanded-minus-abbreviated, native STA-minus-EVA, historical M-minus-C and large-minus-small fitting-budget gains on identical evaluation windows. No p-values, language-family ranking, winner selection or multiple-testing claim. Unequal alphabets, source selection, genres, supplied-length features and model capacity remain limitations even at equal nominal sample counts.

## Fixed synthetic calibration

Use alphabet sizes 8 and 32, coupling eta=0 and 0.25, and 32 independent generator seeds per combination. Each synthetic window has four tokens of exactly four one-codepoint symbols from a declared ASCII alphabet prefix. The first token is IID uniform. For each subsequent token, choose its first symbol equal to the previous token's final symbol with probability eta; otherwise choose uniformly. The other three symbols are IID uniform. Generate 512 fitting windows then 64 independent evaluation windows per realization with seeded('E017-synthetic-v1', alphabet size, eta, repetition). Use nested first-128 and all-512 fitting windows with the same evaluation set; run exactly the same vocabulary/models/features as real data.

Population boundary MI is log2(K) + p_same*log2(p_same) + (K-1)*p_other*log2(p_other), where p_same=eta+(1-eta)/K and p_other=(1-eta)/K. Record it as a truth label, not an expected finite-fit gain. Report every synthetic realization and aggregate gain; do not tune models based on calibration. Eta=0 supplies a known independence control; eta=0.25 supplies recoverable endpoint coupling. Unexpected behavior triggers investigation and restricted interpretation, not deletion or parameter changes within this run.

## Verification and operations

Tests cover fit-only vocabulary and unseen probabilities, exact normalization/backoff, supplied context bins, source-group separation, nested/common sampling, deterministic synthetic generation, eta endpoints/analytic MI, nonempty inputs and gain/known-denominator arithmetic. Independently rebuild all folds/support/samples, counts, probabilities, synthetic streams and score contrasts; preserve previous hashes. Full scalar probabilities can be checked via an independent rational-count formulation. Save all failures under new versions before altering any numerical output.

Expected CPU a few minutes plus independent verification; output tens of MB for compact models/predictions. No GPU, Azure, new package or source download. Notify before running; checkpoint completed configurations, never overwrite partial output, and leave no background job after completion. Finish accessible report, inspected figure, report seal, state and local commit before another experiment or budget stop.
