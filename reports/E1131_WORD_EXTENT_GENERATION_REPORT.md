# E1131 — Proper word extent does not close the recurrence gap

31October2026, cycle7block1. COMPLETE; both INDEP_WORD and SHARED_WORD have
SAME_DIRECTION_MISMATCH_UNDER. Independent complete replay/audit PASS.

## Plain-language account

**Question.** Earlier short-context models produced too few exact word matches
across lines. Could the problem be explained by their line stopping/count law?

**Approach.** Generate complete text with the better-scoring word-count models
from E1128/E1129. One draws a new extent for each line; the other shares an extent
across the original physical group. They use identical conditional spelling
rules. Both generate their own counts, letters, lengths and first words. Supply
only the original eligible-line opportunities and fold/group bookkeeping, then
compare 39 complete generated cohorts per model and transcription witness.

**Finding.** Both models still generate too few exact word matches across lines
in both witnesses. Observed rates are about7.2–7.6 per thousand possible word
pairs, while generated medians are about4.4–4.7. The observed values also exceed
the frozen upper cohort envelopes. Sharing extent broadens count variation but
does not remove this miss. All draws and unfinished-attempt checks replayed.

**Why it matters.** The improved proper count/joint scores did not suffice for
this concrete word-recurrence evidence. These exact extent versions leave an
inadequacy in the complete generator. Better likelihood alone is insufficient.

**Limitations.** Generated group-balanced mean counts still tend to be high;
other count laws have not been excluded. Conditional spelling, group-specific
content, transcription conventions and selection remain possible contributors.
Related witnesses and adaptive TRAIN reuse are not independent confirmation.
No historical copying, lexical meaning, language, sound or key is established.
This is a model constraint, not a certified intermediate breakthrough.

**Next step.** Decide whether the remaining miss persists when both models are
explicitly conditioned on the original line counts. Their conditional spelling
laws then coincide, giving a clean diagnostic of spelling versus residual count
calibration. Such a new test must label supplied counts as supplied information;
it cannot replace these free cohorts or be called a repaired complete generator.

## Frozen primary result

Group collision is exact equal-word pairs across DIFFERENT lines divided by all
cross-line word pairs, averaged equally over groups with at least two lines.
42ZL/44ITprimary groups; one singleton group in each view is retained, Cundefined.
Numbers below are per1,000cross-line word pairs. Cohort intervals are the fixed
2.5%–97.5% empirical39cohort envelopes, not claims of independent-source confidence.

|View/model|Observed|Generated median|Cohort envelope|Flag|
|---|---:|---:|---:|---|
|ZL INDEP_WORD|7.610|4.739|3.695–5.825|UNDER|
|ZL SHARED_WORD|7.610|4.607|3.668–5.962|UNDER|
|IT INDEP_WORD|7.160|4.452|4.023–4.747|UNDER|
|IT SHARED_WORD|7.160|4.398|4.008–4.810|UNDER|

All four also exceed the frozen .001 observed-minus-median practical margin;
margin is not distance beyond the envelope. Both witnesses have the same flag
for each named model. All39cohorts/group denominators/negative cases retained,
no intermediate seed selection, model/shape/context/cap/tolerance/source repair.
Original E1126cohorts and CONT summaries preserved and linked by exact hash.

Secondary group-balanced mean words: observed7.499ZL/8.267IT, INDEP medians
8.328/9.044, SHARED8.280/8.998. Shared envelopes include observed mean words,
but generated mean glyph counts remain high and R also below the observed
envelopes. These are descriptive checks, not rescue/acceptance outcomes. Count
means were fit by original selected-line populations, not to this balanced-group
summary; do not interpret this aggregation difference as a new fit or error.

## Proper generation and verification

Gamma(shape2,scaleμ/2), K=3+Poisson(λ), μunchanged otherfold E1128WORDmean.
Independent λperline versus one λperoriginal physicalgroup. Then draw complete
CONT line conditional on generatedK using solved absorption harmonics. SPACE
and forced nextglyph sampled jointly; countdecrement only at SPACE. No observed
wordcount, glyphstream, length, prefix, firstword or wordtemplate to sampler.
No empirical wordtable or newfit. Conditioning probability P_CONT(K) charged in
the full law; these are exactly the previously scored word-budget laws to the
declared floating numerical precision, not oracle-given-count complete laws.

Seven scientific checks include tiny-law analytic count/line probabilities,
alltiny-path telescoping, conditional validity/censors, Gamma-Poisson marginal
and shared moments, nonconstant snapshots and independent backward-Neumann
seed replay. Source-free forecast199.401s/64.84MB passed before native; original
2000line timing/tenkernels retained. Actual production101.110s (exit108.48s),
audit118.496s,176046generatedlines/780checkpoints/6864groupstatistics verified;
11.44MBproduction outputs beforefreeze. All below original900sphase/128MiBcaps.
No censors, dropped/oversized lines or restart.

Independent original-row construction, backward Neumann rather than dense solve,
complete count/Gamma/spelling/RNGstate replay, direct source-row probability and
previous-line collision accumulation agree. Maximum conditional trace difference
1.137e−13nats; direct telescoping residual5.685e−13; production transition
normalization residual<=1.666e−15. At most88Neumanniterations. Reported final
floating iteration tail0.0 reflects floating stabilization, not a theorem of
zero infinite-series or rounding error. Shared numerical libraries/definitions
and common source transcriptions limit independence. Python3.13.15/NumPy2.3.2.

Only sealed derived TRAIN/model/count artifacts used; no rawcorpus, protected
text, source/page/image access, installation/cloud/push/contact/publication.
Protocol experiments/E1131_WORD_EXTENT_GENERATION_PROTOCOL.md; registration/code
freeze/qualification data/metadata/E1131_*.json; complete/audit/outputfreeze under
results/E1131. Exact original seed/model/observable comparison CLOSED; a future
conditional diagnostic requires separate registration and cannot replace it.
Latest actualweekly2%used=98%remaining, no secondary core window. Goal ACTIVE.
