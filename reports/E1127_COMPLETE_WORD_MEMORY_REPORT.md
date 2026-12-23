# E1127 — The fixed whole-word mixture does not earn a full-line advantage

31October2026. FULL_LINE_CRITERION_NOT_MET; independent exact-word audit PASS.
Adaptive TRAIN only. No new fit, generation, source or protected access.

## Plain-language explanation

**Question.** Can restoring the existing whole-word frequency table improve
complete-line prediction while the stopping rule stays fixed?

**Approach.** Reuse the original half-frequency-table/half-character word prior,
its matched q-event probabilities and the same geometric line stopping. Compare
proper complete-line probabilities with the character-only stopped-word law and
the stronger continuous separator law. Include glyphs, spaces, all words and the
line ending. Condition only on the common three-word selection threshold.

**Finding.** The mixture loses about .042/.043bits per glyph against CONT in both
witnesses, with negative fixed resampling ranges. Against LMRESET its point gains
are negative, but their ranges cross zero. The registered improvement fails.
Stopping and selection terms cancel exactly in the MIX-versus-LM comparison,
so that particular difference concerns spelling probabilities rather than a
changed count rule.

**Why it matters.** A stored word-frequency table at this fixed weight is not an
earned full-line improvement, even after the local generators' repetition failure.
The recurrence gap does not automatically justify this particular lexical prior.
The stronger continuous benchmark remains. This does not show word frequencies,
long structure, semantic language or every memory mechanism irrelevant.

**Limitations.** The empirical weight, smoothing and context recipe are fixed;
their failure is version-specific. These are reused selected training lines and
related transcriptions, not fresh confirmation or historical writing systems.
Full-line likelihood alone would not establish generation adequacy. No new MIX
generation or recurrence conclusion was produced here. No language, meaning,
novelty certification or intermediate breakthrough is established.

**Next step.** Close the exact mixture contrast without a weight search. Assess a
bounded stopping/count question separating selection-related mean calibration
from count-distribution shape, with a stronger comparator and differing forecasts.
Check completed work first. A physical whole-word identity observation remains
the complementary candidate, with its own support/source-history gates.

## Frozen models and full-line accounting

[Protocol](../experiments/E1127_COMPLETE_WORD_MEMORY_PROTOCOL.md),
[registration](../data/metadata/E1127_preregistration.json),
code freeze,
[candidate decision](../experiments/20261031_CYCLE6_CANDIDATE_DECISION.md).

Only sealed E1120v2MIXword factors, E1121LMword factors, E1122derived TRAIN/count
records, E1124full-line probabilities and E1125selection normalizers.2257lines,
682ZL/1575IT,43/45physical groups and originalfivefolds. No E030raw source/cache,
images, VAL, FINAL, providerTEST or E1117unit repair. Manifests and linked source/
model identities are checked; raw source audits are reused rather than reopened.

MIXRESET uses the exact old50/50WordPrior and qevent adjustment, not a new
dictionary. LMRESET removes empirical spellings but matches first/later qevent
masses. Both use the SAME original geometric rho, so their line probabilities
charge rho(1-rho)^(k-1) times all complete-word densities, including the first.
Unique SPACE separation defines a proper line law. Evaluating observed word
factors is not supplying word slots to this charged joint distribution.

Primary eligibility E={k≥3}; both reset laws have P(E)=(1-rho)^2, CONTuses its
independently audited E1125mass. MIXoverLM eligible gain equals its unconditioned
gain and the sum of complete-word logdensity ratios; all stopping terms cancel.
CONT's word/glyph/space/EOS law is reused unchanged. No actual first word, count,
length or unspaced glyph string is supplied as a conditioning oracle.

Original fitting vocabularies span1346–1765ZL/2606–3435ITforms across folds;
wordLMorder2rows189–203/230–247. Every unfamiliar word retains proper LMfallback;
none is removed. Complete words/first words and all negative groups remain.

## Results

Positive favors MIXRESET, bits/original EVAglyph. Divide within physical group,
then equal groups.2000paired fixed-score group draws/view, seed1127, same draws
for all three related contrasts. Ranges omit refitting/adaptive history uncertainty.

| Witness | MIX over LMRESET | MIX over CONT | CONT over LMRESET |
| --- | ---: | ---: | ---: |
| ZL | -.008145[-.017355,.000868] | -.042337[-.055773,-.026956] | .034192[.022170,.045194] |
| IT | -.004592[-.010252,.001103] | -.043046[-.054930,-.031629] | .038454[.029546,.047611] |

Both MIXcontrasts must exceed.01 with positive lower range in BOTH witnesses;
they do not. These are related algebraic contrasts, not independent tests:
MIXoverLM=MIXoverCONT+CONTOverLM. The unchanged CONTbaseline point gains match
E1125; new paired draws do not replace E1125's originally published ranges.

| Witness | LMRESET eligible loss | CONT eligible loss | MIXRESET eligible loss | Pooled MIX over LM / CONT |
| --- | ---: | ---: | ---: | ---: |
| ZL | 2.497912 | 2.463720 | 2.506057 | -.008063 / -.057756 |
| IT | 2.534016 | 2.495562 | 2.538608 | +.001483 / -.055505 |

IT's pooled MIXoverLMsign is positive while its equal-group point is negative;
both retained. MIXoverCONT is negative36/43ZL and38/45ITgroups; MIXoverLM
negative28/43and26/45. No weighting, subgroup, qendpoint, conditional mask or
coarse recurrence statistic substitutes for the failed full-line criterion.

## Verification, resources and closure

Five source-free scientific checks cover exhaustive toy complete-word factors
and full-line probabilities, exact qmass matching/unseen fallback/geometricevent,
source/support refusal, bothwitness joint thresholds, fold isolation and paired
accounting. Independent native audit evaluates every word with exact empirical+
character rational probabilities, then checks original saved matrices, complete
baselines, source/cut/word identities, selection and count cancellation.2257line
identities/19933word-density pairs/4000paired draws verified. Maximum wordlog
difference4.264e-14, gain2.985e-13bits, stopping cancellation3.349e-13bits. Old
seals remain unchanged; no post-native repair, tolerance change or target drop.
Numerical agreement verifies the defined model, not an independent manuscript reading.

Production52.69s, audit21.49s,3.17MB before final documentation; localCPU only.
Latest actualweekly allowance1%used/99%remaining, secondarynull. No reset, cloud,
contact, publication or push. Exact fixed full-line mixture contrast CLOSED.
Continue Goal through the next bounded decision, not another mixture variant.
