# E1129 — Shared extent improves joint prediction with unchanged line marginals

31October2026. SHARED_JOINT_ADVANTAGE; independent exact-integral audit PASS.
Adaptive derived TRAIN only; no new parameter fit or generation.

## Plain-language explanation

**Question.** Do lines in the same original physical group share a tendency in
their word counts, even when each individual line's distribution stays fixed?

**Approach.** Reuse the winning word-budget law from E1128. One rival redraws
an extent tendency independently for every line; the other draws it once for the
physical group. Both have exactly the same unconditional one-line word-count
and complete-text distributions. Score the whole selected group, charging every
count and every line's contents. Integrate the unknown group tendency rather
than fitting an uncharged mean after seeing the answers.

**Finding.** Sharing improves joint prediction by .320bits/line in ZL and .491in
IT, with positive fixed ranges in both witnesses. Most of the improvement comes
from how excess word counts are allocated among the group's lines. The total-
count component is smaller and remains uncertain in ZL. Single-line groups stay
in the analysis and have exactly zero gain.

**Why it matters.** Marginal line fitting alone misses useful dependence within
these physical groups. A shared extent state is a better fixed joint benchmark
without changing spelling rules or adding fitted group means. This is a narrower
count-dependence constraint, not word meanings or a new language lead.

**Limitations.** Groups can include both sides, multiple pages or foldout pieces;
they need not have one width, writer or topic. Their original number of eligible
line opportunities is supplied to both models. Counts remain transcription-
dependent and selected training data are repeatedly reused. The model is
exchangeable over whole lines and cannot explain their order, syntax, writing
chronology or copying. Conditional forecasts after earlier counts change, while
unconditional marginals remain equal. No unique physical cause, free-generation
adequacy, language, certified novelty or intermediate breakthrough follows.

**Next step.** Take a bounded complementary physical question about typed extents
or repeated wholeword forms, with support/source-history/manual closure checks
before any retrieval/view registration. Count-conditioned generation is another
justified route, but needs a qualified sampler and cannot be substituted with
observed word slots or an unbounded preparation project. Do not retune sharing
strength, reset scope or family after this result.

## Frozen models, source and full-group target

[Protocol](../experiments/E1129_SHARED_WORD_EXTENT_PROTOCOL.md),
[registration](../data/metadata/E1129_preregistration.json),
code freeze,
[candidate decision](../experiments/20261031_CYCLE6_SHARED_EXTENT_DECISION.md).
Only sealed E1128TRAINcount/fullscore records and frozen otherfoldWORDμfits.
All2257lines,682ZL/1575IT,43/45originalphysicalgroups/fivefolds and separate
witnesses. No rawcorpus, image, VAL, FINAL, providerTEST or old sourcebody/private
pipeline. Source/code/output seals and original fit/evaluation group separation
remain checked. Original rawsource audits are reused, not newly counted bodypasses.

For X=K-3, the same old NB2law is Gamma(shape2,rateβ=2/μ)followed byPoisson.
INDEPENDENT redraws the rate perline; SHARED uses one rate peroriginalgroup.
Both retain P0(line|K)from frozen CONT. For Nsupplied eligiblelineopportunities,

  P(group|N)=P_model(X_1,...,X_N) product_i P0(line_i|K_i).

All counts, firstwords, lengths, spaces and glyphs are charged. Group-rate
integration supplies the complexity charge; no new pergroup parameter is fitted.
Canonical source-index order defines the prequential ledger, not an assumed
physical chronology. Each density precedes its own state update. The integrated
Gamma-Poisson law is invariant under every permutation of those whole lines.

For S=sumX_i, exact SHAREDcountprobability is
β²(S+1)!/[(β+N)^(S+2)product_i X_i!]. Countjoint gain equals full-group textgain;
the conditional spelling sum cancels. TOTALS has NB(shape2,rateβ/N)underSHARED
and NB(shape2N,rateβ)underINDEPENDENT. ALLOCATIONgivenS is joint/total; S is
still predicted by the full law, not supplied as an oracle.

## Full, total and allocation results

Positive favors SHARED, bits per original eligibleline within physicalgroup,
then equal groups.2000paired fixed-score whole-group draws/view, seed1129, same
draws for all components. Ranges omit refitting/adaptive selection uncertainty.
The frozen fullgain criterion is>.05with lower>0 in BOTH witnesses; it passes.

| Witness | Full-group gain/line | Total excesscount component | Allocation component |
| --- | ---: | ---: | ---: |
| ZL | .319718[.161209,.479733] | .101307[-.004100,.238398] | .218412[.092035,.339539] |
| IT | .490599[.352520,.658491] | .131587[.024591,.265207] | .359012[.251593,.467965] |

Full=total+allocation pergroup, pooled and every paired draw. The allocation
component is positive with positive ranges in both views; ZLtotal is uncertain.
No component substitutes for the full primary. Negative fullgain12/43ZL and
7/45ITgroups, total26/43and23/45, allocation13/43and7/45; all retained. One
single-line group perwitness contributes zero in every component.

| Witness | INDEPENDENT loss/line | SHARED loss/line | Pooled gain/line | Descriptive equal-group gain/glyph |
| --- | ---: | ---: | ---: | ---: |
| ZL | 91.287930 | 90.968212 | .456694 | .011476 |
| IT | 100.706282 | 100.215683 | .609548 | .013169 |

These are complete selected-group content probabilities GIVENNopportunities,
not a model of all page lines or uncertain/excluded text. The one-line marginal
identity is a mathematical property of the two fixed laws; the different joint
score does not imply a better unconditional first-line spelling prediction.

## Verification, prior context and resources

Eight scientific checks pass before native densities: exact integral versus
prequential probabilities; NB2marginal identity; normalized total/allocation over
all tiny count compositions; before-update/permutation checks; opposite signs
under independent/shared finite teachers with explicit fixture-only conditioning;
full-count/character cancellation, single-line zeros, source/prior/fold isolation,
paired weighting and symmetric thresholds. No generic decoder or external text.

Independent native audit uses exact Fractionrate/factorials and integrated
count/total formulas, stable integer logs and separate aggregation. It verifies
88groups/2257line identities,88first-line marginal checks,2zero-gain singleton
groups, all prequential states/full probabilities and4000paired draws. Maximum
countlogdifference2.075e-12, gain2.822e-12bits, fullgrouplog1.819e-12, within
frozen1e-9. Original priors and one-line probabilities remain unchanged. Program
agreement verifies this mathematics, not independent manuscript testimony.

E179's supplied-length vocabulary cache already demonstrates that exchangeable
scores cannot establish order. E188allocation tests concern wordlabels with
line slots/counts supplied; E1110q-label concentration is a different closed
negative. E1115conditional line-order affinity remains failed. E007/E1058and
LR004limit causal/semantic attribution from group concentration. The present
contribution is this frozen same-marginal joint-count comparison, not a general
novelty claim about manuscript organization or hierarchical count models.

Production4.64s, audit4.01s,0.41MB before final documentation; localCPU, no new
fits/generation/native partial or repair. Latest actualweekly allowance2%used/
98%remaining, secondarynull. No reset, cloud, contact, publication or push.
Exact sharing policy CLOSED; continue the Goal with the next bounded evidence
question, preserving all earlier generation failures and mixture negatives.
