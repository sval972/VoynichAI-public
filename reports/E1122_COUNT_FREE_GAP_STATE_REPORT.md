_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1122 — A local cut-state law predicts spacing without a supplied word count

27 October 2026. COUNT_FREE_STATE_SUPPORTED; independent segment audit PASS.
Derived TRAIN only. No certified intermediate breakthrough, language or reading.

## Plain-language explanation

**Question.** Does the short-memory spacing advantage survive when the number
of apparent words is also an answer the model must predict?

**Approach.** Give both systems only the original line with its spaces removed.
One places independent cuts using nearby shapes. The other uses two cut states
to implement the earlier stopped spelling law, with a proper line-stop rule
learned from other training leaves. Both score every possible spacing pattern,
including different word counts. Save predictions before scoring actual cuts.

**Finding.** The state law improves the complete spacing probability by .0476
bits per available gap in ZL and .0211 in IT, with positive fixed resampling
ranges. It also lowers individual-cut error and expected-word-count squared
error in both transcriptions. Its earlier advantage was not dependent on being
given the exact number of words.

**Why it matters.** A finite process with no stored whole-word spelling table
can capture useful manuscript spacing structure beyond the tested independent
gap rule. The word-based calculation has an exact local cut-state representation.
That limits how much apparently word-like segmentation alone can tell us about
meaning or historical words.

**Limitations.** All signs and their order are still supplied. These are reused
training leaves and overlapping transcriptions, with source selection favoring
lines of at least three tokens. Both models still make count errors. Different
count tying, priors and fitting recipes also differ; the result does not isolate
cut dependence as the only cause of the improvement. Nothing identifies a
language, a physical alphabet or an actual historical writing process.

**Next step.** Compare the same state law with an independent cut law having
exactly its predicted cut marginals. This preserves every individual cut score
and expected count, isolating the contribution of joint dependence. Separately
account for count probability and placement conditional on count; no new fit.

## Frozen target and local representation

[Protocol](../experiments/E1122_COUNT_FREE_GAP_STATE_PROTOCOL.md),
[registration](../data/metadata/E1122_preregistration.json),
code freeze.

GAP4_FREE uses unchanged E1120 local Bernoulli probabilities without conditioning
on count. STATE_FREE uses unchanged E1121 LM_ONLY_QY word densities and geometric
count probability rho(1-rho)^(k-1), with rho=(2fitlines+1)/(2fitwords+2). Only
frozen other-fold counts estimate rho. No target count, word length or first
word enters either prediction function. Target cuts are scored after per-line
prediction files have been written.

All 2^(L-1) binary masks are included; no minimum/exact count or candidate-length
cutoff is supplied. The original population nevertheless excludes short/uncertain
lines, so this is not manuscript-wide count calibration. The same 682 ZL and
1,575 IT lines, 43/45 physical groups and five folds remain, with 28,991/70,957
available internal gaps. No raw corpus, new source, image or protected body.

The stopped order2 word law needs only whether the preceding glyph started its
word to choose its next within-word or EOS context. At a cut, finish that word,
charge continuation, and start the next using the fixed q-event factor. These
local 2x2 cut potentials reproduce the entire geometric stopped-word product.
The first/end/singleton and consecutive-cut factors are charged, not omitted.

Native independent unrestricted segment sums match this graph representation.
After production outputs were frozen, conditioning the graph on each original
count also matches E1121's same-k law. The geometric count factor is common at
fixed k and cancels. That audit control uses k; count-free prediction does not.
This is a verified identity between specified mathematical laws, not independent
physical evidence that the writer used either interpretation.

## Proper complete-mask losses

Loss is full-mask bits divided by available gaps within each group, then equal
physical groups. Positive gain favors STATE_FREE. Ranges use 2,000 fixed-score
whole-group draws per witness, no refit; they are not population confidence
intervals or independent manuscript confirmations.

| Witness | GAP4_FREE loss | STATE_FREE loss | Equal-group gain [range] | Pooled gain |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .176624 | .129008 | .047616 [.034238,.064123] | .037814 |
| IT EVA | .166539 | .145398 | .021141 [.013430,.027949] | .019363 |

Both exceed the frozen .01 point margin with lower range>0. All negative groups
remain: 3 of43 ZL and4 of45 IT groups favor GAP4_FREE. No weighting, context,
count prior or state number is selected after outcomes.

## Marginal-cut and count checks

| Witness | GAP4_FREE Brier | STATE_FREE Brier | GAP4_FREE count MSE | STATE_FREE count MSE |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .035195 | .025768 | 1.183822 | .957932 |
| IT EVA | .033621 | .028728 | 1.289773 | 1.154540 |

Both registered joint checks pass. Marginal Brier is gap-weighted within group;
count MSE averages squared errors of each line's expected word count within
group, then equal groups. The complete mask score already charges its count
probability; these checks describe complementary predictive behavior.

Expected-count biases are negative for both laws. ZL improves from -.339750 to
-.216874words/line; IT becomes more negative from -.233396 to -.311433 despite
its lower squared error. Preserve that unfavorable bias movement; a smaller MSE
is not perfect calibration. These are prediction errors against transcription
counts, not decoded linguistic word counts.

## Scientific verification and preserved scope

Seven source-free tests cover exact rational graph/segment weights and all tiny
masks, probability normalization, marginal/expected counts, geometric stopping,
first/end/singleton/consecutive-cut cases, all same-k equivalences, glyph-only
prediction signatures and target-count noninput, support refusal and paired
group/Brier/count scoring. The already qualified LM/EOS/q instruments are reused.

Native audit independently reconstructs every rho/count/model identity, checks
399,792 local factor entries and 99,948 cut marginals, verifies 4,514 complete-mask
densities on 2,257 lines by unrestricted segment sums, and recomputes every group
metric and 4,000 bootstrap draws. Its 2,257 post-output-freeze same-k controls
match the old E1121 probabilities/marginals. It imports no production graph law
or new scoring functions; original raw source verification is reused by hash.

Maximum differences: 2.043e-13 bits/line, 1.706e-13 in cut marginals and 1.706e-13
in same-k log probability, below frozen tolerances. No rescaling or post-native
code/tolerance change. Every prediction file is hash-linked to the later target
evaluation. This verifies the stated input/score contract, not source truth.

Production computation/checkpoint receipt100.50seconds, exit with hashing117.17;
protected source, new alphabet, image, publication, push, contact, cloud or reset.
Old cost failure, original partials, split roles and closed scopes remain intact.

The fixed count-free comparison closes with a positive TRAIN constraint. It
supports a useful local-state representation relative to this independent GAP4
law. It does not establish that dependence alone caused the gain, that all
independent models fail, or that the manuscript was generated without meaning.
The matched-marginal projection is the next discriminating test before making
a stronger dependency claim or spending reserved source evidence.
