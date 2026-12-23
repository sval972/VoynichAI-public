# E068 - Removing the previous-ending prefix branch

## Plain-language explanation

We removed just the special rule that favors a q-like prefix after a particular ending. Everything else in the copying program stayed fixed. We then generated two complete texts and compared the same measurements used earlier.

The raw neighboring-word dependence became lower in both runs. But the randomized comparison changed too: dependence above that reference did not consistently fall. It increased slightly in11 of12 representation/sample-size averages and decreased slightly in one. The manuscript remained substantially above the altered program on this measure.

So this single branch does not explain the earlier broad mismatch. The result also shows why it is risky to reason directly from a line of code to a whole-text statistic. Many later choices change after even a small edit. This does not prove that all copying systems fail, identify a language, or decipher any word.

## Frozen intervention and preservation

The [protocol](../experiments/E068_prefix_ablation_protocol_v1.md) defines BASE and NO_SPECIAL only. One guard disables the j0/previous-dy/draw<90 branch; ordinary prefix selection uses the already-drawn random value. No new random call, probability tuning, source/config/seed change or native data access. Seventeen observation lines and the single guard can be removed to recover all30 original Java sources exactly.

BASE19/55 reproduce E026 text and E067 traces byte for byte. NO_SPECIAL19 repeats exactly in text and trace. The first differing trace record is a prefix proposal: record1,153 for seed19 and236 for seed55. Generated text first differs at line18 and3 respectively. Later random states and words are not aligned counterfactual pairs. The first divergent rows and lines are preserved in the lineage results.

## Mechanism and narrow surface results

Actual special-branch uses drop from162/103 to0/0. Counterfactual trigger opportunities in altered trajectories are181/175; the ordinary ladder still chooses q40/41 times on those opportunities. Thus removing the special preference does not remove every q-producing pathway. Total generated words change from10,823 to10,617 and10,468 to10,764.

For the literal within-line surface event "previous word ends dy; next word begins q," the conditional-rate difference P(q|dy)-P(q|not-dy) changes from-0.005910 to+0.002328 in seed19 and-0.002354 to+0.004657 in seed55. These describe different whole trajectories, not a paired direct effect on individual boundaries. The surface suffix is distinct from the generator token predicate. All four exact2x2 tables and unsmoothed rational rates are retained; no p-value or claim of meaningful language follows.

## Broad registered comparison

Reuse unchanged E027/E015 scoring: disjoint four-word windows,128/256-window samples,32 samples/budget,100 within-window right-edge references, EVA and both fixed STA maps. BASE reuses sealed statistics because its text is identical. Overlapping sample-index differences are descriptive bookkeeping, not independent experiments.

| Metric | NO_SPECIAL minus BASE mean range across12 groups | Positive groups | Native minus NO_SPECIAL mean range across48 groups |
|---|---:|---:|---:|
| Mean units/word | -0.218689 to +0.099915 | 10/12 | +0.129639 to +0.646240 |
| Distinct-word fraction | -0.063416 to +0.019531 | 6/12 | +0.021820 to +0.128540 |
| Unit unigram entropy | -0.148473 to -0.023020 | 0/12 | +0.080576 to +0.267912 |
| Within-word conditional entropy | -0.197895 to -0.013212 | 0/12 | -0.027905 to +0.319114 |
| Raw neighboring-edge MI | -0.043630 to -0.008267 | 0/12 | +0.168139 to +0.232554 |
| MI minus registered reference | -0.000629 to +0.005814 | 11/12 | +0.129526 to +0.167538 |

The preregistered directional expectation that removing this branch would lower reference-relative dependence in both seeds is not supported. Eleven of12 means increase by at most0.005814bits/boundary; one decreases by0.000629. These small descriptive shifts do not show the branch is ineffective or that the reference is a universal null model. Raw edge MI decreases in all12 means, illustrating why raw and reference-relative endpoints must remain separate.

Native minus altered-generator reference-relative means remain positive in all48 groups, ranging0.129526 to0.167538bits/boundary. Every1,536 sample-index difference remains positive; the smallest is0.033809. Raw-MI differences likewise remain positive throughout, minimum0.041975. No new significance/independence claim is attached to these reused, dependent samples.

At256 EVA windows, NO_SPECIAL reference-relative MI is-0.001208 for seed19 and-0.001259 for seed55, compared with BASE-0.006279 and-0.005201. The saved strict-native E027 values are0.144014 ZL and0.150201 IT. These are development-only controlled comparisons, not held-out confirmation. All ablation contrasts; all native contrasts.

## Interpretation and next question

E067 resolved a small direct proposal-survival footprint; E068 shows that whole-trajectory consequences spread beyond those surviving words. Neither justifies attributing the generator mismatch to a single rule. The program remains a useful explicit alternative mechanism, constrained by its joint failures rather than rejected solely for one edited feature. No parameter was tuned to close the gap.

Close this branch of rule tuning. The next high-value work is a targeted [primary-source and reproduction-gap audit](../experiments/E069_design_brief.md) before revising the internal methods manuscripts. Full original-paper access and the closest reproduction package remain explicit publication-readiness gaps.

## Verification and resources

Twenty lineage/surface tests and25 existing metric/unit tests pass. Independent checks cover555,671 events,21,546 prefix choices,37,876 within-line boundaries,42,672 emitted words, the single executable guard,17 observation insertions and30 source files. Every ordinary-prefix choice is reconstructed from its draw and already-tried prefixes. Decimal arithmetic independently checks binary MI. All2,533 prior unique hashes remain intact. [Combined validation](../results/E068/v1/validation.json).

The full new numerical battery comprises384 sample analyses and38,400 reference tables, with all windows, mappings, selections, shuffled tables, metrics and contrasts independently reconstructed. Production took43.88seconds; numerical verification42.87seconds. Original generator execution was bounded by60seconds/process. No GPU/Azure. One hand-written surface fixture initially omitted a second non-dy/non-q boundary; its correction record preserves the pre-corpus failure. Production arithmetic was unchanged.
