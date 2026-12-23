# E1107 — Earlier boundary context does not improve the fixed whole-word predictor

26 October 2026. Independent source/count/probability audit PASS. Primary and
lexical secondary criteria FAIL. Adaptive TRAIN only; no accepted reading,
language, physical glyph identity or historical mechanism follows.

## Plain-language explanation

**Question.** Is the next word's beginning more predictable if we remember an
earlier word ending, even after knowing the entire intervening word?

**Approach.** Compare a simple ending-based predictor, one that also knows the
intervening word, and one that also remembers the earlier ending. Learn from
other training folios, keeping two transcriptions and two symbol conventions
separate. Count every prediction, including unfamiliar contexts.

**Finding.** Remembering the earlier ending makes prediction worse in all four
views. Knowing the full intervening word also gives no consistent improvement
over its ending. The extra information does not pay for the additional context
estimates under this fixed method.

**Why it matters.** This reduces the priority of this particular persistent-
context predictor. It gives no new reason to replace the compact boundary
baseline with a word-memory model.

**Limitations.** Sparse contexts and the chosen estimator can hide real
dependencies. The pages have been studied repeatedly, and both transcriptions
describe the same manuscript. This is not proof that the text has no longer
memory, grammar or meaning. No independent confirmation was used.

**Next step.** Close the fixed hierarchy without tuning. Test a different
manuscript constraint: whether a transcribed physical line boundary resets
the established neighboring-sign relation. First require demonstrably consecutive
eligible line records; do not bridge omitted or ambiguous lines.

## Frozen comparison and evidence

[Protocol](../experiments/E1107_WORD_SCREENING_PROTOCOL.md), registration and
code-freeze hashes precede scoring. The first revised-roadmap packet selected
this question after checking three candidates against completed branches.
E107's q/y flags, E022 similarity controls and E340/346 edit operators are
different questions; their results and closures remain unchanged.

For A,B,C, target=first(C), earlier context=last(A). All models receive capped
lengths of B/C and a coarse positional role. EDGE knows last(B); LEX also
knows complete B; STATE additionally knows last(A). REMOTE adds last(A) to
EDGE as the predeclared lower-dimensional diagnostic. All are normalized
categorical hierarchies with fixed additive-half pooled smoothing and strength20.
They do not generate words, lengths, boundaries or layout.

| View | Targets / physical groups | STATE over LEX, equal-group bits | 95% group bootstrap range | LEX over EDGE |
| --- | --- | ---: | --- | ---: |
| ZL EVA | 4318 / 43 | -0.016887 | [-0.025766, -0.006847] | -0.001734 |
| ZL STA | 4318 / 43 | -0.013455 | [-0.023429, -0.001951] | -0.002355 |
| IT EVA | 11101 / 45 | -0.024831 | [-0.030971, -0.018183] | -0.006967 |
| IT STA | 11101 / 45 | -0.024264 | [-0.031845, -0.016105] | -0.014353 |

Positive means improved prediction. Primary requires >0.01 bits and positive
lower bound in all four views; it fails in all four. Secondary uses the same
criterion and fails in all four; its ranges all cross zero. Token-weighted
STATE gains are respectively -0.020787/-0.018047/-0.028418/-0.028594.
REMOTE gains are -0.048197/-0.051785/-0.036785/-0.055574, all negative.
Complete CTX/EDGE/LEX/REMOTE/STATE losses, folds/groups and complexity are in
summary.json. EDGE itself slightly worsens
equal-group ZL STA relative to CTX here; this new population and fixed alphabet
do not replace or regrade E128's frozen compact-q-event result.

LEX has a seen fitting context on 2673/2631 of4318 ZL targets and7880/7805
of11101 IT targets. STATE support falls to1936/1796 and6146/5812. All unsupported
rows use exact backoff and remain scored. These counts show why a negative
predictive result cannot establish conditional independence or detectability
for arbitrary state mechanisms. Bootstrap resamples saved group means without
refitting; ranges omit adaptive design and parameter-fitting uncertainty.

## Verification, preservation and resources

Eight source-free tests pass, including exact rational probabilities, all-output
normalization, unseen-context backoff, evaluation immutability, barriers and
balanced local/persistent controls. The strong persistent control yields the
predeclared positive response; this is measurement qualification, not native power.

The independent auditor imports no production functions. It reconstructs every
triple from original E030 TRAIN rows, all physical-group fold isolation and
139773 fitted count rows, then checks154190 target probabilities and47664 full
normalizations with Fraction arithmetic. Maximum probability disagreement is
2.22e-16. It independently recomputes group/fold losses, support and24000
bootstrap contrast draws. [Audit](../results/E1107/v1/audit.json) passes.

Production7.54seconds; audit24.85seconds, CPU only. No cap extension, retry,
source acquisition, held-out text, image, installation, cloud, contact or reset.
Original source identities match E713's bindings; original words/units,
memberships and E005 folds are unchanged. Row probabilities, models, negative
groups, exposure receipt and terminal outputs are retained project-locally.

## Scientific decision

Close E1107's model/strength/context grid. This is a bounded negative model
result, not an intermediate breakthrough. It narrows a concrete implementation
without selecting H002 or H004. The next empirical decision should change the
kind of evidence, rather than add another context level or word/lag sweep.
