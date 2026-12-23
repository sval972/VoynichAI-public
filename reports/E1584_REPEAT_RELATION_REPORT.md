# E1584 — Broader recurrence preference improves scores below the frozen margin

## Plain-language account

**Question.** Can a word model account for repetition simply by preferring words
it has already seen? Does also favoring spellings that differ from an earlier
word by one sign help explain the manuscript?

**Approach.** Both alternatives preserved the same length and edge-mark
probabilities and left spellings outside their active inventory unchanged.
Within an affected set they kept the baseline's relative word preferences.
This compared categories of possible spellings without choosing a specific
donor or mutation path. Both predicted complete words and generated lines.

**Finding.** The broader preference improved average prediction over the
baseline in both transcriptions, by .0072 and .0050 bits per word. Those gains
fell below the .01 margin. It generated more one-sign relatives than the
baseline but still too few. Exact-repeat preference passed the repeat check
in ZL only. None of the models passed the joint test.

**Limit.** The test covers only the specified finite augmentation, recurrence
classes and fitting budget. It supplies no historical copying operation or
meaning. TRAIN has been reused and the two readings are related.

**Next step.** Park the tested reweighting. Use the separately recorded Currier
reading to check whether agreed EVA repeat positions carry the same equality
relationships in a third recording convention.

## Frozen results

`UNRESOLVED_REPEAT_RELATION`, `AUDIT_PASS`, freeze `478334307b`. All 2,257
lines and 17,676 tail words remain. Opportunity support was 401 lines in 41
groups for ZL and 1,031 lines in 44 groups for IT. The largest stock was
44,188 spellings, with 420 ZL and 912 IT evaluation words in the augmentation.
No observed or augmentation attempt was unmappable. The two alternatives fit
one scalar each, ranging .25–1 for EXACT and .5 in every fold for RELATION.

| All-word contrast, bits per tail word | ZL EVA | IT EVA |
| --- | ---: | ---: |
| RELATION − BASE | .007211 [.002817, .012146] | .004999 [.002343, .007750] |
| RELATION − EXACT | .002692 [−.001211, .006448] | .002600 [.000236, .005086] |
| EXACT − BASE | .004518 [.001156, .008293] | .002399 [−.000462, .004963] |

For fitting-unfamiliar words, RELATION minus BASE was .003812
[−.001754, .011879] and −.001854 [−.005633, .002896]. EXACT minus BASE was
.000301 [−.001516, .002490] and −.003727 [−.006422, −.001206]. These fixed-fit
group ranges and secondary strata cannot replace the all-word margin.

Generated one-substitution relative rates per 1,000 in-line pairs were
10.094 and 10.802 for BASE, 9.939 and 10.131 for EXACT, and 11.024 and 11.899
for RELATION, against observed 19.655 and 17.847. Exact-repeat rates for EXACT
were 7.851 and 7.547, against observed 9.276 and 9.843. All three passed the
joint-length order screen in both witnesses. All missed familiarity, same-page
cross-line repeats and one-sign relatives. The only additional check passed
was ZL's exact in-line repeats under EXACT. There is no predictive winner,
jointly adequate law or intermediate breakthrough.

## Verification and scope

Both scoring implementations agreed within `6.939e-18`. Support, fit grids,
all 114 final cohort hashes and all exact fields match. The audit saved its
complete candidate first. Producer 156.223 s / 219,975,680 bytes peak.
Auditor 169.611 s / 218,812,416 bytes peak. Eight exact TRAIN or rule passes
consumed and closed. No protected results informed features or thresholds.
No raw transcription, protected input, images, retrieval or retry.
[Protocol](../experiments/E1584_REPEAT_RELATION_PROTOCOL.md) and
closure.
