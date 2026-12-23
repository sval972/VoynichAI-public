# E1126 — Both local line laws miss cross-line exact-word recurrence

31October2026. COMPLETE; both RESET and CONTINUOUS have
SAME_DIRECTION_MISMATCH_UNDER. Independent exact seeded replay audit PASS.
Adaptive TRAIN, no new fit or protected/source opening.

## Plain-language explanation

**Question.** Can the two line models reproduce repeated words when they must
generate entire lines, including first words, lengths and word counts?

**Approach.** Generate39complete manuscript-sized cohorts from each frozen law,
separately for each transcription. Supply the original number of line opportunities
per physical group, but generate the words and stopping decisions. Keep whole
generated attempts with at least three words, the common original selection rule.
Measure how often a pair of words from different lines has exactly the same
spelling. Count every pair opportunity, rather than relying only on the fraction
of distinct words, which changes with the number of generated words.

**Finding.** Both laws produce fewer exact cross-line matches than observed,
in both witnesses, outside their fixed39cohort reference envelopes and beyond the
registered practical margin. The manuscript has about7.2–7.6matching pairs per
1000opportunities; generated medians are about4.5–4.9. Both laws also generate too
many words and glyphs per selected line. No generated attempt was censored.

**Why it matters.** CONT's better full-line prediction in E1124/E1125does not make
it an adequate overall writing model. Both fixed short-context laws miss this
recurrence property. The simpler repeated-word fraction looks much closer for
CONT, illustrating why one attractive surface match is insufficient.

**Limitations.** Counts, line lengths, spelling distributions, first-word behavior
and group heterogeneity can all influence recurrence. This comparison cannot
attribute the gap uniquely to lexical memory, copying, topics or meaningful
language. The finite reference envelope uses fixed fitted models, not refitting
uncertainty or a calibrated historical hypothesis test. Related witnesses and
reused training groups are not independent confirmation. No sound, translation,
language, certified novelty or intermediate breakthrough is established.

**Next step.** Separate spelling memory from line stopping. Test the already
qualified empirical whole-word component under complete-line scoring, holding
the common stopping law fixed and retaining CONT as the stronger benchmark.
This is a different target from E1121's conditional spacing ablation; do not
retune its weight or reopen that closed comparison. Address count calibration
separately rather than treating a recurrence improvement as full adequacy.

## Frozen comparison, source and generation contract

[Protocol](../experiments/E1126_FREE_LINE_COLLISION_PROTOCOL.md),
[registration](../data/metadata/E1126_preregistration.json),
code freeze.
Exact E1124CONTcharacter/SPACE/EOS and E1122RESET LM_ONLY_QY/geometric laws.
Reconstruct their existing frozen rows, with no estimator or count update. Each
law stops itself. Rejected complete<3word lines are retained; no target wordslot,
first word, count, glyph string or length enters sampling.39fixed cohorts/model/
view, originalfivefolds and seeds, no selected realization. All accepted/rejected
strings and identities are retained in780fold/cohort gzip checkpoints.

Only E1122derived TRAIN lines, E1124/E1125sealed records and already-linked
E1120TRAINmodel count snapshots.2257observed lines:682ZL/1575IT,43/45groups.
One group per witness has only one eligible line and no cross-line pair. It is
retained with Cundefined and contributes to secondary all-group summaries.
PrimaryCuses all42/44groups with≥2lines, as frozen BEFORE native statistics.
No raw corpus, new source, image, VAL, FINAL, providerTEST or old private pipeline.

C=equal-spelling pairs from DIFFERENT lines / all word pairs from different
lines. Include all words, including generated first words. Compute exact integer
pair totals pergroup, then equal-group mean C. Sample-size scaling is reduced,
not every wordcount or population-composition effect removed. Old coarseR=
1-types/words is descriptive here and cannot replace C.

## Cross-line collision results

Table units are matching pairs per1000opportunities. Brackets are the fixed
39cohort2.5–97.5percentile envelopes, not confidence intervals for a historical
mechanism. Practical margin is1matching pair/1000above the cohort median plus
being outside the envelope, in the SAME direction for BOTH witnesses.

| Witness | Observed C×1000 | RESET median[envelope] | CONT median[envelope] |
| --- | ---: | ---: | ---: |
| ZL | 7.610066 | 4.866407[3.791285,6.628885] | 4.853085[4.224856,6.029476] |
| IT | 7.160215 | 4.525486[4.215483,4.990327] | 4.686763[4.253785,5.105460] |

Every model/view meets the UNDERflag. Observed-minus-median differences are
2.744/2.757ZL and2.635/2.473IT per1000, all>.001in probability units. Thus both
named model versions have SAME_DIRECTION_MISMATCH_UNDER. This is a limitation
of those complete frozen laws, not rejection of all character, word or language
models and not proof that one specific memory mechanism is necessary.

## Counts, lengths and the misleading coarse match

All original groups contribute to these descriptive equal-group means.

| Witness/quantity | Observed | RESET median[envelope] | CONT median[envelope] |
| --- | ---: | ---: | ---: |
| ZL words/line | 7.498941 | 10.399711[9.607823,11.398930] | 10.966753[10.243094,11.840241] |
| IT words/line | 8.267360 | 10.972771[10.503624,11.852698] | 11.369198[10.880434,12.338866] |
| ZL glyphs/line | 37.984291 | 54.879018[50.610699,59.567238] | 57.091120[53.643398,62.263771] |
| IT glyphs/line | 41.151781 | 56.143208[53.704147,61.072432] | 58.025428[54.984936,62.949606] |
| ZL coarseR | .198072 | .181540[.167034,.195311] | .191293[.182362,.207905] |
| IT coarseR | .275753 | .266531[.257099,.272409] | .275012[.264623,.283786] |

CONT's coarseRcontains the observed value in both envelopes, despite its primary
collision discrepancy. More generated words also create more repeated-word
opportunities, which is why these measurements are not interchangeable.

RESET's conditional geometric mean wordcount is mathematically2+1/rhoafter
conditioning on≥3. Its rho was frozen from the existing selected-line counts;
no selection-aware estimator was substituted here. E1125properly normalized
scores without refitting, and cannot by itself establish generative calibration.
CONT's count law is different but also generates overly long selected lines.
Neither mismatch is repaired by trimming or supplying actual word counts.

Selection acceptance rates range .76905–.78256ZLRESET/.78175–.79522ZLCONT and
.78205–.79929ITRESET/.79542–.80787ITCONT. They are compatible descriptively with
E1125's frozen event masses; no extra statistical acceptance gate was selected.
All46335rejected short attempts are retained, not hidden.

## Verification, resources, prior context and closure

Seven scientific source-free checks pass: exact original toy full-line
probabilities/qfirstmasses, causal SPACE/EOS/stopping, deterministic independent
seed/rejection replay, cap-prefix/next-event/rejected preservation, no target
arguments and fold isolation, exhaustive pair enumeration, fixed envelopes and
missing single-line C. Independent native code rebuilds actual words from cuts,
replays every draw using independent rational rows/integer choice, and counts
pairs by accumulation against previous lines rather than production's squared
counters.176046accepted lines/222381total attempts,780checkpoints/6864generated
group paircounts and2257observed identities verified exactly; all39cohorts and
all groups retained. No censor, missing cohort, tolerance or support repair.
Program agreement verifies the defined mathematics, not a human reading.

E027already found joint diversity/neighbor dependence mismatches for two published
copy-generator outputs; E068's prefix intervention did not explain their broad
mismatch. E022compares adjacent-word similarity under conditional exchanges.
Those are different models/targets, not untouched discoveries or permission to
rerun them. E1112/E1118used supplied first-word/slot templates and coarseR.
The narrower contribution here is a verified full-line comparison of these two
fixed local laws under generated counts/lengths, not a novelty claim about
Voynich repetition in general. Their prior scopes remain closed.

Production773.60s (12.89min), above the initial<8minestimate but within900s.
Independent full replay69.14s;9.04MB before final documentation. No limit raised,
seed replaced or run restarted. Producer's repeated output-tree budget checks
differ from the auditor's work; timing is not evidence about historical mechanisms.
Latest actualweekly allowance1%used/99%remaining, secondarynull. No reset, cloud,
contact, push/publication or protected body. Exact generation study CLOSED.
Cycle5block6strategyreview next, then continue the active Goal while allowance remains.
