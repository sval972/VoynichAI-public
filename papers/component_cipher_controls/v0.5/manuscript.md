# Identifiability and confidence limits in unknown-script inference

Internal methods draft v0.5, 2026-10-08. Unsubmitted and unpublished. Retrospective synthesis of independently audited development studies; no new scientific prediction or corpus analysis. All 237 earlier claim definitions and [v0.4](../v0.4/manuscript.md) remain unchanged. [Exact claim ledger](claim_table.md). No language, cipher family, literal key, sound value or semantic interpretation of Voynich is established.

## Abstract

Exact probability calculations and strong relative confidence do not establish that a proposed unknown-script interpretation is correct. We qualify complete-word inference under supplied writing systems and test source/key ambiguity and whole-family refusal. Four-letter artificial controls recover most observable classes while coherent source/key descriptions remain indistinguishable. A general refusal test fails on many changed-channel cases. A structured alternative improves a fresh strong-change benchmark, yet misses every close-change case despite high relative confidence. An exact fixed-IID detection ceiling limits achievable rejection power; its stronger below-half prediction fails. Separately, a small manuscript training pilot shows that sparse estimation affects representation advantages without establishing physical sign equivalence. Qualified causal word predictors detect deliberate whole-word editing in bounded controls but show no comparable average benefit in selected Latin and English contrasts. These results identify limits and define a narrow next manuscript prediction question. They provide neither a translation nor calibrated confidence in meanings.

## 1. What is supplied, and what remains unknown

The earlier exact inference work sums all labelled writing paths and preserves complete-word stopping probabilities, alternative word ties and incomplete search intervals. Supplied historical rules and source counts qualify calculations; they do not independently identify an unknown writing system. Previous search improvements, failed time budgets and ambiguous word mixtures remain in the inherited ledger and prior edition. The current controls separate observable output distributions from source-letter labels and semantic claims.

E324 has 48 (C238) base hypotheses and 1152 (C239) coherent labelled descriptions. E325 recovers 95 (C255) observable classes among 96 (C244) worlds at its registered final training checkpoint, and improves 93 (C256) reserved joint forecasts. Unique labelled keys remain 0 (C246). Under its uniform alias prior, the single-description posterior cap is [1, 24] (C247), interpreted as numerator/denominator. A recovered class does not select a semantic letter assignment. Individual word orbits depend on the distinct letters they contain; the description cap is not a blanket word-accuracy cap.

All these controls use candidate-specific proper normalization on a fixed finite output window. They are not unbounded manuscript word densities. Writing epsilon is an action weight, not an error probability. Whole-sequence prediction sums candidate products with one shared latent mechanism; multiplying independently mixed one-output probabilities would define a different model. The maximum training-informed versus uniform joint prediction ratio is 48 (C248) for this supplied finite family and entire reserved sequence; it is not a per-output bound or semantic success rate.

## 2. Mathematical validity versus practical refusal

The test divides a proper alternative sequence probability by the maximum included-null likelihood. Under each fixed IID null it is dominated by a valid test process; the ratio itself need not be a martingale. The threshold and single-stream false-refusal guarantee remain those frozen in [E326](../../../experiments/E326_composite_refusal_qualification_protocol.md). No multiple-test or dependent-native guarantee is implied. This uses existing universal-inference mathematics, reviewed against a [primary methods source](https://arxiv.org/abs/2210.01948) in [LR026](../../../reports/LR026_UNIVERSAL_INFERENCE_METHOD_NOTE.md); no novelty theorem is claimed.

E327's original joint power gate is False (C264). Its mathematically correct test misses many changed-channel cases. E331 adds a finite structured numerator; E332 qualifies efficient exact sequence arithmetic. E333 uses already exposed streams with an on-grid alternative containing their changed-channel process. It is adaptive evidence about mechanism sensitivity, not fresh confirmation or a rescue of the original failure. E334 freezes code, seeds and new profiles before E333 grading, then evaluates fresh off-grid and new-source streams.

The table retains all denominators and any registered-checkpoint refusal at the final sample budget:

| Study and test | Included cases refused / total | Changed-channel cases refused / total | Missing-source cases refused / total |
|---|---|---|---|
| Original E327 GENERAL | 0 (C268) / 96 (C267) | 4 (C272) / 48 (C271) | 48 (C276) / 48 (C275) |
| Adaptive E333 HYBRID | 0 (C353) / 96 (C352) | 48 (C365) / 48 (C364) | 48 (C377) / 48 (C376) |
| Fresh E334 HYBRID | 0 (C389) / 96 (C388) | 47 (C413) / 48 (C412) | 48 (C425) / 48 (C424) |

For the fresh HYBRID, strong-change plus new-source refusal is 95 (C438) / 96 (C437). Including close cases, overall outside refusal is 95 (C436) / 144 (C435). **The close-change cases are never removed from the overall denominator.** Their refusal count is 0 (C401) / 48 (C400), while 48 (C403) are confidently assigned an included class and unrefused. One strong-change case also remains unrefused. E334's focused power gate passes by its original definition; it is not broad unknown-system calibration.

GENERAL misses every fresh strong-change case, while STRUCTURED misses every fresh new-source case. Their HYBRID reduces complementary weaknesses. All three retain the close-change misses. Relative class confidence ranks the included candidates; it cannot establish that the true system is among them. Alias descriptions still share their class mass.

## 3. A fixed near-null detection limit

E341 compares each declared close alternative to its same-key included null without new sampling or outcome-based null selection. For normalized positive null p and true q, delta=sum((q-p)^2/p); the IID product divergence is (1+delta)^n-1. Cauchy-Schwarz bounds total variation by half its square root. Any size-alpha refusal event has power at most alpha plus this variation bound, clipped to unity. Exact outward rational root brackets certify the saved products. Any-prefix refusal by n is an event in the full n-observation sample.

At the fixed final budget the outward power ceiling is 51604220389/100000000000, displayed as 51.604220% (C498). The registered below-half quantitative diagnostic is False (C496): its anticipated stronger statement failed. This upper bound rules out near-certain detection for this fixed ideal problem under its size constraint, but is not measured power and does not establish that HYBRID is optimal. It applies to one ideal finite-IID test, not dependent manuscript words, simultaneous tests or semantic correctness. No new sample/rate/bound search follows.

## 4. Limited manuscript representation sensitivity

E329's five-fold readiness remains False (C287). Full documentary exclusions leave groups ['f69', 'f80', 'f88', 'f95'] (C285), with fold support {'0': 0, '1': 1, '2': 0, '3': 1, '4': 2} (C286). No exclusion is relaxed. E330 is a separate limited training-development pilot using 1959 (C288) references and excluding 9331 (C289) old references. Leave-one-physical-group-out models preserve both witnesses, original spelling costs and generated word lengths. This small reused TRAIN population is not fresh generalization or protected evaluation.

The fixed alternatives are RAW; ABBREV_A (f→te, p→ke) and its reversed assignment; ALLOGRAPH_A (f→t, p→k) and its reversed assignment. Neither transformation adopts sounds or physical units. Complete surface-word losses include spelling-channel and stopping costs. Lower loss is better; all fixed arms and both weightings are retained:

| Witness and fixed representation | Additive token mean | Backoff token mean | Additive equal-group mean | Backoff equal-group mean |
|---|---:|---:|---:|---:|
| ZL_strict-v1 RAW | 13.918297 (C293) | 12.796864 (C295) | 13.898598 (C294) | 12.801410 (C296) |
| ZL_strict-v1 ABBREV_A | 13.811692 (C297) | 12.767916 (C301) | 13.741030 (C298) | 12.749434 (C302) |
| ZL_strict-v1 ABBREV_B | 13.816046 (C299) | 12.788937 (C303) | 13.758794 (C300) | 12.775113 (C304) |
| ZL_strict-v1 ALLOGRAPH_A | 13.707836 (C305) | 12.719154 (C309) | 13.685453 (C306) | 12.738796 (C310) |
| ZL_strict-v1 ALLOGRAPH_B | 13.728962 (C307) | 12.713469 (C311) | 13.723374 (C308) | 12.747015 (C312) |
| IT_strict-v1 RAW | 12.479771 (C313) | 11.807792 (C315) | 12.883191 (C314) | 12.220474 (C316) |
| IT_strict-v1 ABBREV_A | 12.375550 (C317) | 11.786855 (C321) | 12.734433 (C318) | 12.176455 (C322) |
| IT_strict-v1 ABBREV_B | 12.398346 (C319) | 11.795055 (C323) | 12.743686 (C320) | 12.181596 (C324) |
| IT_strict-v1 ALLOGRAPH_A | 12.367582 (C325) | 11.777511 (C329) | 12.786168 (C326) | 12.196019 (C330) |
| IT_strict-v1 ALLOGRAPH_B | 12.369144 (C327) | 11.770319 (C331) | 12.788040 (C328) | 12.192435 (C332) |

Proper backoff improves RAW in both witnesses and weighting schemes. Both fixed allograph advantages shrink but remain positive. Sparse estimation is therefore a possible contributor to the earlier representation preference, not its proven sole cause. No physical sign equivalence, abbreviation convention, historical source or translation follows. The [original 2020 paleography review](../../../reports/LR027_ORIGINAL_PALEOGRAPHY_ARTICLE_REVIEW.md) is distinct from the later expansion proposal: method text was reviewed, but figures and hand assignments were not independently replicated. No smoothing, mapping or higher-order grid is reopened.

## 5. A qualified causal prediction question

E336 sums all terminated edit paths for a conditional next-word law. E337 compares the actual previous word with a fitting-parent pool matched on length and ending and weighted by observed frequency. Both mixtures choose the edit component once per whole word; unsupported strata share the same ending-based fallback, retaining every target. Fitting uses a fixed minimum-edit alignment heuristic. Correct scoring does not make that fitting rule a likelihood estimator. [LR028](../../../reports/LR028_STOCHASTIC_EDIT_ESTIMATION_METHOD_REVIEW.md) reviews a [primary stochastic-edit preprint](https://arxiv.org/abs/cmp-lg/9610005v3); its joint string-pair estimation is not adopted for our conditional model.

E338's deliberate full-word-edit control is detected in 4 (C472) / 4 (C470) worlds. IID and ending-only controls each have no detections by the frozen criteria. These are bounded supplied artificial processes, not a population false-positive theorem. E339 retains original Latin/English word boundaries and uses exposed source-FIT groups, with no punctuation or excluded-word bridging. Its arithmetic/readiness pass does not require an edit improvement.

| Source/control | LOCAL gain over ENDING, bits/word | LOCAL gain over matched POOL, bits/word |
|---|---:|---:|
| E338 IID | -0.030613 (C462) | -0.006546 (C463) |
| E338 ENDING_ONLY | -0.060742 (C468) | -0.019154 (C469) |
| E338 FULL_WORD_EDIT | 0.865721 (C474) | 0.638832 (C475) |
| E339 LA | -0.322160 (C484) | -0.010096 (C485) |
| E339 EN | -0.215823 (C489) | -0.003949 (C490) |

The edit mixture worsens prediction versus the ending model in both natural sources, with near-zero negative average gain over the matched pool. All group values and small positive group contrasts remain in the sealed report. Meaningful language may still have full-word predictive information through grammar, morphology, topic, repetition and vocabulary; this contrast cannot identify copying. Differences in corpus population, alphabets and normalization preclude causal interpretation of raw cross-source loss rankings.

## 6. Research decision and limitations

The next prospectively registered study asks whether the actual previous manuscript word helps predict the next beyond a pool matched for length, ending and frequency. It uses only the already selected eligible training references, exact consecutive-token boundaries, both witnesses and all physical groups, with an independent pair-support gate before fitting. A gain would establish a narrow predictive observation; a negative result would constrain this fixed estimator, not refute every copying mechanism. No semantic reading follows either way. Independent physical, historical and semantic constraints remain essential; plant-name resemblance and Hebrew-like positional shapes have not supplied an independently verified anchor.

Internal independent arithmetic is not external replication or peer review. Native validation/final text and image exposure remain governed by the preserved split logs; this edition performs no new corpus analysis. No decipherment percentage is inferred. Novelty, human authorship/responsibility, source redistribution permissions and external review remain unresolved. This draft is unsubmitted and unpublished; no researcher contact or cloud resource is initiated.

## Plain-language explanation

**Question.** How can we tell whether a promising-looking model is actually helping us read the manuscript?

**Approach.** First check its calculations on systems where we know the answers. Hide the labels, leave out possible sources and slightly change the writing process. Preserve every failure. Separately compare models that use the exact previous word with models that use only simpler neighboring-word information.

**Findings.** The calculations work and some artificial patterns are recovered. Equivalent letter labels remain unresolved. The improved warning test detects most strong changes but misses all subtle changes even when confident. A small manuscript pilot also shows that statistical estimation affects which spellings look easier to predict.

**Limitations.** These findings do not assign sounds or translate words. Good predictions can arise from patterns that have several explanations. The mathematical detection bound also failed our stronger initial prediction.

**Next step.** Test the fixed neighboring-word prediction question on eligible manuscript training pages, then pursue independently supported physical or historical constraints rather than treating model confidence as a reading.
