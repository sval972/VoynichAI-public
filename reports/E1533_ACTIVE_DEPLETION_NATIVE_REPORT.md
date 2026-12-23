_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1533 — Avoiding active repeats creates far too many related forms

5November2026, cycle93block3. **PROFILE_PREDICTIVE_ONLY, AUDIT_PASS**.

## Plain-language account

We asked whether a family mechanism could avoid its excessive exact repetitions by refusing to actively select a form already seen on the line. A separate background branch could still repeat any word. We compared that fixed rule with selection with replacement and with the plain spelling-profile model. All three shared the same page-level profile, background spelling laws, first-word probabilities and supplied tail sizes.

Avoidance removed the huge excess of exact repetition, but moved the error elsewhere. It generated about177/171single-substitution pairs per1,000word pairs, versus about20/18observed. It also generated far too many lines with multiple nearby matches. Its predictions of real words remained clearly worse than the plain profile, both overall and on unfamiliar spellings. The separate audit agreed.

This tests a genuinely different memory rule, rather than another coupling strength. It shows why suppressing duplicate proposals is not sufficient: normalizing the remaining active choices concentrates probability on other related forms. The result constrains this fixed mechanism, not all copying, morphology, memory or meaningful writing. The plain profile still generates too few repeats and relatives. None is a complete manuscript generator, and no result meets the intermediate-breakthrough standard.

Next park this exact depletion/replacement branch, including strength, proposal, history-window, source and limit variations. A bounded primary-source review can ask whether a named published reading supplies an executable fixed rule for a different scientific test. Do not turn that review into open-ended source acquisition or invent meanings from model scores.

## Complete predictive comparisons

Equal-physical-group bits per original noninitial tail word,2,000paired fixed-fit group resamples perstratum. Positive means the first named law predicts better.

| Contrast | ZL ALL | IT ALL | ZL unfamiliar | IT unfamiliar |
| --- | --- | --- | --- | --- |
| DEPLETION minus REPLACE | -0.018115 [-0.073258, 0.034743] | -0.021206 [-0.050913, 0.009845] | +0.077237 [-0.014993, 0.183910] | +0.020974 [-0.025800, 0.073830] |
| DEPLETION minus PROFILE | -0.373496 [-0.429531, -0.312742] | -0.422413 [-0.454329, -0.386417] | -0.373797 [-0.490849, -0.231849] | -0.523162 [-0.575891, -0.450114] |
| REPLACE minus PROFILE | -0.355381 [-0.401849, -0.303270] | -0.401206 [-0.430607, -0.372649] | -0.451034 [-0.516432, -0.375054] | -0.544135 [-0.596174, -0.489001] |

PROFILE beats both rivals by the frozen>.01margin with positive reversed ranges in ALL andNOVEL in BOTHviews. DEPLETION-minus-REPLACE is unresolved; its unfamiliar-word point advantage does not pass either positive-range requirement. Do not select that subset as success. PROFILE loses its recurrence-adequacy gate, hence PREDICTIVE_ONLY.

All682ZL/1575ITlines,5000/12676tailwords,1300/2557unfamiliar words and43/45groups remain. Every group has unfamiliar targets, so no group disappears from that stratum. Query annotations are withheld from fitting and prediction. Actual first manuscript words are decoded in the input but excluded; the tested process starts its seen-form history at the first scored tailword, not at an integrated unknown earlier word.

## Generation reveals the changed failure

Equal-group means over39coupled full-corpus cohorts perlaw/view. First two columns per1,000unordered tailpairs; third per1,000tails. Each original tailcount stays fixed; generated spellings and lengths are predicted, including rare forms.

| View / law | Exact repeats | One-substitution pairs | Tails with at least2adjacent exact/one-substitution matches |
| --- | ---: | ---: | ---: |
| ZL_EVA observed | 9.275905 | 19.655157 | 30.013522 |
| ZL_EVA PROFILE | 5.802700 | 10.721431 | 5.487435 |
| ZL_EVA REPLACE | 240.390235 | 23.373623 | 398.947969 |
| ZL_EVA DEPLETION | 2.675110 | 176.581278 | 189.224824 |
| IT_EVA observed | 9.842565 | 17.847283 | 25.339924 |
| IT_EVA PROFILE | 5.855220 | 11.005965 | 6.260408 |
| IT_EVA REPLACE | 241.171468 | 23.861890 | 443.943510 |
| IT_EVA DEPLETION | 2.610172 | 170.850755 | 215.902914 |

Every model fails the frozen joint3diagnostic gate. For DEPLETION, observed repeats exceed all39cohorts and observed substitution rates fall below all39cohorts in BOTHviews. It predicts too few repeats and roughly ninefold too many single-substitution relatives. The replacement family instead predicts about240repeats per1,000pairs. Merely moving its active mass away from seen forms does not recover the observed balance. The independent profile underpredicts both pair counts and multiple-match tails.

Secondary covariance/current means for DEPLETION are about.154/1.264 and1.428/-.322per1,000tailjunctions versus observed29.291/28.504 and22.704/21.118. These are diagnostics, not a new decision or an independent discovery. No explicit facing table was added. Depletion can be order dependent; its current was measured rather than assumed zero. E1524’s facing-count attribution still limits what current alone adds.

## Mechanisms and limits

REPLACE and DEPLETION share the original stationary Metropolis single-substitution kernel and exactly half fresh/half active probability. A latent parent resets perline; A/Bspelling class persists perpage for every rival. The active depletion branch excludes every distinct prior observed form, whether originally emitted actively or freshly, and falls back to background only when its finite support is truly exhausted. All parents are analytically integrated through a finite incoming-neighbor correction; no parent is selected from actual words.

The first-word marginal is commonB; later DEPLETION word marginals change. These were never falsely called matched whole-word distributions. Its predictive loss includes the consequences of that changed distribution. The laws supply counts/line boundaries and page identities; they are conditional artificial components, not a complete historical process. Literal25EVAcodepoints are uncertain transcription units, not established physical letters or sounds. The two witnesses are related and TRAIN has been used adaptively; fixed-fit resampling omits exposure, representation and refitting uncertainty.

Page-class filtering yields exact complete-page densities and was checked by direct sums/telescopes. Total ALLdensity is invariant to whole-line order. Unfamiliar-word conditional increments use the frozen ascending source-index order and are not invariant to that ordering; no temporal writing interpretation follows. Currier annotations inform only other-fold class fits, and unknown/mixed target groups stay scored. No score, coherence or software agreement is a translation.

## Verification, resource exception and closure


One documented ordinary-local-compute planning exception waived the earlier1200sforecast admission heuristic before any manuscript input, using already authorized routine execution. The actual1800s/1GiBguards were NOTraised. E1530remains PARKED_COST, its costpasses stay closed and plannedE1531remains unregistered/unexecuted. No old pass, model source or protected scope was reopened. No scientific gate or mechanism changed. Actual producer378.03s/auditor631.59s, sampled working peaks225.9/337.7MB, all within guards.

Six NEWderived TRAIN passes, oneproducer+auditor each of E1165ZL/ITframes andE1142metadata, are CLOSED. No raw transcription, image, protected ledger, external body, cloud or researcher contact. All original uncertainty/partials and unrelated failures remain. The later exploratory near-mass sweep retains its late-code-freeze label; it is not an original qualification repair.

The source comparison is not a reconstruction of Timm’s full generator. E025helper review, E026restricted build, E027negative output comparison and E028prefix trace already exist. Cycle92’s E024-based missing-helper deferral was stale and is explicitly corrected in the E1533protocol without rewriting that old review or claiming prior novelty.

Freeze `5f317271619989428d42ed21fc2aeb8784850bc4`. Protocol experiments/E1533_ACTIVE_DEPLETION_NATIVE_PROTOCOL.md; planning authority data/metadata/E1533_routine_planning_exception.json; closure data/metadata/E1533_exposure_and_closure.json.
