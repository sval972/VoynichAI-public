# E1180 — Context advantage survives hiding original word counts

1 November 2026, cycle21block5. COMPLETE / CONTEXT_ADVANTAGE_WITH_COUNTS_HIDDEN;
independent audit PASS. Native freeze 59fe55ef22.

## Plain-language account

**Question.** Did the earlier advantage of context-dependent spelling profiles
depend on receiving the manuscript's original word counts, even after individual
spaces and first words were hidden?

**Approach.** Keep both existing models unchanged. Give them only each line's
letters after its first word, with all spaces removed. Sum over every compatible
word count and space placement under the original shared count law. Predict the
letters, their total length and stopping; keep the original group-excluded fits.

**Finding.** The context model still wins the frozen comparison in both separate
transcriptions: 0.058020 and 0.066799 bits per visible letter, with positive
fixed-fit resampling ranges. All 2,257 lines and 88 groups remain. Nine ZL and ten
IT groups favor the simpler rival; these cases were retained. Independent forward
and reverse calculations agree on the full probability sums and decision.

**Why it matters.** This particular predictive advantage does not require a
query's first-word spelling, individual spaces or original word count. It provides
a bounded constraint against explaining the advantage solely as an artifact of
supplying those annotations to the prediction calculation. It does not show that
annotations had no role in training or selection.

**Limitations.** The models were trained on annotated text. The observed string
still starts at the original second word; line/group identities and the original
selected population are supplied. TRAIN has been used adaptively; the witnesses
are related. Better probability than this rival is not adequate free generation,
a historical process, physical word units, language or meaning. Earlier recurrence
and positional generation failures remain. No intermediate-breakthrough standard
is certified by this result.

**Next step.** At the six-block review, assess one frozen transport to the same
previously used VAL boundary under the existing standing grant. This would test
transport of the count-hidden prediction, not provide pristine confirmation.
End this annotation-dependency sequence after that decision; do not create another
prefix, denominator, count-family or subset menu from these scores.

## Frozen result

Positive gain favors FULL_PROFILE over fixed EMISSION_MAIN_EFFECT. Primary is the
equal original-leaf mean of whole-leaf gain divided by all visible tail letters.

|Witness|Lines / groups|Visible letters|Mean bits/letter|Fixed-fit paired range|Pooled|Negative leaves|
|---|---:|---:|---:|---|---:|---:|
|ZL_EVA|682 / 43|25,823|.058020393|[.036535341,.079144140]|.019094174|9|
|IT_EVA|1,575 / 45|63,791|.066798946|[.046658446,.088246052]|.022116018|10|

Both means exceed .005 and both lower bounds exceed zero. PCG64 seeds
1180000/1180001, 2,000 paired whole-group resamples per witness, linear quantiles.
These ranges condition on fixed fits; they are not independent population or
historical-source confidence intervals. All signs and group denominators remain.

## Proper complete-count calculation

For each unchanged fold/model/class, the unnormalized first-word arrival and
original raw P(K) define L_i(K), summing all tail masks with K−2 cuts. Original
K is absent from every new query record. All compatible K=3..len(G)+1 are summed;
the old 64-entry query cache and sampler's 256 implementation cap are not support
limits. Largest needed finite count is 109. Original caches through 64 and arrival
mass were checked, not replaced by a new model or a normalized arrival.

The line polynomial has coefficients L_i(K)/(K−3)!. Multiply the complete positive
polynomials in log space and integrate their coefficients against the original
shared Gamma(shape2,rate2/mu) moments. One Lambda and one original A/B class are
shared per leaf. Independent per-line count marginals would be a different law.
No small-coefficient pruning, factorial underflow, FFT, beam or latent-count cutoff.

All 358,456 final raw line/count coefficients, 349,428 conditional coefficients,
340,752 final group-polynomial coefficients and corresponding Gamma terms,
352 component leaf probabilities, 176 class mixtures and 4,000 bootstrap draws
are preserved and audited. Producer uses forward cut polynomials/sequential log
convolution; auditor uses reverse polynomials/balanced coefficientwise products.
Exact rational tiny cases and analytic controls qualify the shared count integral.

## Execution and provenance

Two preparation blocks ended with execution, not indefinite tooling. Source-only
stage read three named derived TRAIN inputs once per producer/auditor, produced
new G-only records and extended the same count kernels; six passes CLOSED0.
Complete actual-parameter/invented-string cost test passed; two passes CLOSED0.
Native then read only the three new derived files, six passes CLOSED0. All old
sources, original partials, uncertainty, split roles and closed scopes are unchanged.

Native producer 57.578 seconds; auditor 87.677 seconds; 4,571,789 decoded input
bytes per phase. Producer outputs 21,136,210 compressed bytes. No refit, original
teacher/corpus/metadata, raw transcription, protected data, STA, image, external
source, old consumer/verifier or nested binding traversal. Original TRAIN source
projection explicitly decoded its input JSON, including fields later discarded;
this is not a claim of zero first-word/count bytes at that preparation stage.

Protocol experiments/E1180_WORD_COUNT_HIDDEN_PROTOCOL.md; result tree
results/E1180/{source,cost,native}; stage-specific registrations, source identities,
checksums, pass logs, immutable freezes and closures in data/metadata/E1180_*.
Official allowance after audit: core26% used /74% remaining, secondary unavailable.
Goal unfinished; continue through cycle21 review and the next justified action.
