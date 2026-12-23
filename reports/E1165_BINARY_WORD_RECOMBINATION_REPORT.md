# E1165 — Independent word-part recombination does not beat the strong baseline

31 October2026, cycle15block4. RECOMBINATION_CRITERION_NOT_MET;
independent fitted-table, probability, rate and bootstrap audit PASS.
Frozen packet329cf5c10e. New TRAINpart fits; no original teacher/profile refit.

## Plain-language account

**Question.** Can independently combining learned word beginnings and endings
predict complete manuscript words better than keeping their original pairing?

**Approach.** Split fitting words at every internal position, giving each word's
possible cuts equal total weight. Compare drawing the two parts independently
with reusing intact words. Both have exactly the same separate part distributions
and first-character probabilities. Learn only from other training groups; sum
every possible split and mix each rule with the strongest spelling baseline.
Charge complete words, first words, lengths and line counts.

**Finding.** The recombination rule does not improve the equal-group score over
the strong baseline in either transcription. Its mean gains are−.008066 and
−.002428bits per original nonspace character. It also trails intact reuse,
by−.007225/−.002207. ZL's fixed ranges are wholly negative for both contrasts;
IT's ranges cross zero. Intact reuse itself has near-zero negative mean gains.

**Why it matters.** This specific productive two-part recipe does not earn a
better explanation of complete word prediction. Simply allowing beginnings and
endings to combine freely does not solve the model gap. Keeping their pairing
does better here, but its weak control result cannot rescue the failed primary.

**Limitations.** Cuts are a recipe, not identified morphemes; one-unit words
cannot use the two-part component, but all remain scored by the mixture. Join
transitions and word-length distributions differ, so this is not a pure test
of information beyond two-character context. TRAIN is adaptive and the witnesses
share a manuscript. No new word meanings, historical rule, language, physical
unit or certified intermediate breakthrough. Free-generation adequacy was not
tested or repaired. Positive pooled exceptions are retained below.

**Next step.** Close the exact parts/donor/cut/mixture/prior/statistic grid without
a different split, inventory, smoothing, rate or subgroup. Further composition
work needs genuinely different evidence or independently constrained rules;
another word-model variant is not justified by this failure alone. Use the next
bounded selection to assess such an evidence route, then execute or park it.

## Complete frozen comparisons

[Protocol](../experiments/E1165_BINARY_WORD_RECOMBINATION_PROTOCOL.md),
summary, audit.
Scores are equal-physical-group bits/original nonspace glyph; ranges are fixed
2000paired group-resampling ranges, not population confidence intervals.

|View|Contrast|Mean|2.5%–97.5% range|Pooled|Negative groups|
|---|---|---:|---|---:|---:|
|ZL EVA|RECOMB−FULL|−.008065845|[−.013986418,−.002112656]|+.000481977|28/43|
|ZL EVA|RECOMB−COPY|−.007224590|[−.013111640,−.001095978]|−.005326514|31/43|
|ZL EVA|COPY−FULL|−.000841255|[−.006065349,+.004532404]|+.005808491|24/43|
|IT EVA|RECOMB−FULL|−.002428230|[−.008673692,+.002728939]|+.004038966|21/45|
|IT EVA|RECOMB−COPY|−.002206943|[−.006032116,+.001980183]|−.003691362|30/45|
|IT EVA|COPY−FULL|−.000221287|[−.004973226,+.004259878]|+.007730328|19/45|

Primary required RECOMB−FULL>.01 AND RECOMB−COPY>.005 with positive lower bounds
in BOTHviews. None of the means meets its margin. COPY−FULL is descriptive only;
no old lexical model is adopted through a changed rate or pooled metric.

All682ZL/1575IT lines,43/45groups,5682/14251words (19933total) were evaluated.
Disjoint query support partitions: unsupported first2/7, intact fitting word
4109/11123, novel positive recombination1404/2763, zero recombination167/358.
One-unit/unknown/zero component cases remain in the complete FULLmixture score.
All ten fit gates passed before effects, including explicit novel recombination
witnesses. Eligible fitting parent counts3676–4842ZL/9115–12044IT and types
1338–1757ZL/2597–3426IT. Every original fitting membership and singleton parent
count is preserved in the fitted records; no target word enters its own fit.

## Mathematical target, audit and scope

The joint part measure J(p,s) from every fitting occurrence and all proper cuts
pushes forward to its intact empirical word distribution. Replacing J by the
product of its marginals defines a normalized finite word law, summing ALL split
paths. Integer common-denominator construction and independent explicit Fraction
joint table give exact identical part marginals and first-character masses.
Both components are reweighted to the unchanged FULLfirst mass per original
class/history/remaining K, with declared FULLfallback for unsupported initials.
Separate Beta(1,1)rates are integrated oncegroup per model, then original A/B
class priors and SAME charged Gamma K-vector law. No supplied target length,
split, first word, class label or query-page memory; old profiles stay immutable.

The audit exactly reconstructs ten fitted tables/memberships/support witnesses,
all2257line identities/19933word components,88group densities,4000paired group
draws/12000contrast values and23,071,304coefficient updates. Independent word
oracle and conditional first sums verify baseline telescoping/count normalizers;
independent unnormalized polynomials plus Beta weights verify rate integrals.
Source/split definitions, JSON, floating libraries and some orchestration are
shared; agreement is a computation check, not another manuscript witness.

Fifteen source-free checks passed, including exhaustive part pushforwards,
ambiguous splits, normalization/first matching, opposed pairing/product controls,
fit leakage/pass guards and reused complete-word/Beta checks. The initial invented
length helper failure is preserved; it occurred before data/timing/freeze and
was corrected to the unchanged registered2000types/max64dimensions.

Known source histories UNKNOWN_IN_INDEX_COVERAGE plus manual E1134/E1153/E1159
closure review preceded registration. NEWone producer+auditor pass per each of
two E1134TRAINslot frames:4passes CONSUMED/CLOSED0. Old scopes remain0and closed.
Original spellings/IDs/pages/groups/folds/checksums/uncertainty stay separate;
old ordinal fields decoded unused. No raw source, E030teacher/E007, images, STA,
VAL/FINAL/providerTEST, source retrieval or original-source rehash at closure.

Forecast89.131s/75.670s passed750s admission; actual36.277s producer/24.466s
audit, below unchanged900s/128MiB/250Mupdate/degree5000caps. No native failure,
censor, changed cap, dropped record, repair or rerun. Exact two-part recipe is
CLOSED. This bounded negative result does not refute every productive grammar,
language, composition or copying process, or establish that words lack meaning.
