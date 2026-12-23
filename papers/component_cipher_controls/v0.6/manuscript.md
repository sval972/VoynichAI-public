_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Identifiability and confidence limits in unknown-script inference

Internal methods draft v0.6, 2026-10-08. Unsubmitted and unpublished. Retrospective synthesis of independently audited development studies; no new scientific prediction or corpus analysis. All 508 v0.5 claim definitions and [v0.5](../v0.5/manuscript.md) remain unchanged; the inherited definitions include the original 237. [Exact claim ledger](claim_table.md). No language, cipher family, literal key, sound value or semantic interpretation of Voynich is established.

## Abstract

Exact probability calculations and strong relative confidence do not establish that a proposed unknown-script interpretation is correct. We qualify complete-word inference under supplied writing systems and test source/key ambiguity and whole-family refusal. Four-letter artificial controls recover most observable classes while coherent source/key descriptions remain indistinguishable. A general refusal test fails on many changed-channel cases. A structured alternative improves a fresh strong-change benchmark, yet misses every close-change case despite high relative confidence. An exact fixed-IID detection ceiling limits achievable rejection power; its stronger below-half prediction fails. Separately, a small manuscript training pilot shows that sparse estimation affects representation advantages without establishing physical sign equivalence. Qualified causal word predictors detect deliberate whole-word editing in bounded controls but show no comparable average benefit in selected Latin and English contrasts. The manuscript prediction question is now completed: the fixed copying predictor fails against the simpler ending model even after qualified conditional MAP fitting. Separate physical and historical pilots expose unresolved unit boundaries, annotation roles and errors in a supplied reference. They provide neither a translation nor calibrated confidence in meanings.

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

## 6. Qualified fitting and the completed manuscript contrast

E342 qualifies conditional expected counts and a prior-regularized MAP step in 315 (C512) exact posterior cases and 6435 (C513) complete paths. E343 qualifies iterative log arithmetic against an independent numeric route, retaining 1 (C520) tolerated negative rounding change. These are local conditional MAP fits under a prior, not maximum likelihood, global convergence or a mechanism identification. Joint-word mixture responsibilities and complete stopping costs are retained.

Fresh supplied E344 controls contain 24 (C522) worlds and 6144 (C523) reserved pairs. The fixed mixture detects 8 (C532) of 8 (C533) deliberate edit worlds, with 0 (C528) IID and 0 (C530) ending-only detections among 8 (C529) worlds each. Its mean reserved improvement over the old heuristic is 0.413707 (C527) bits/word on the deliberate-edit role. The artificial two-letter source laws were supplied; this is bounded fitting adequacy, not a native copying or population specificity theorem.

Source-faithful E345 natural contrasts use 1024 (C534) exposed FIT pairs and retain all models. The mixture's pooled LOCAL gains over ENDING/POOL are -0.303917 (C552) / -0.000619 (C553) in Latin and -0.300674 (C591) / 0.000508 (C592) in English. These are reused development folds, not fresh natural-language tests. Their near-zero pool contrasts and negative ending contrasts do not establish non-copying truth; natural language has many sources of dependence.

E340's original manuscript prediction gate is False (C509). E346 preserves the same 1602 (C538) original TRAIN pairs, both correlated witnesses and every selected physical group. Its registered joint gain gate remains False (C542), despite exact-density and fitting checks. All fixed arms, support/fallback and both weighting summaries remain in the claim appendix. Adjacency in a transcription is not certified physical writing order.

| Witness | Weighting | Fitter | LOCAL over ENDING, bits/word | LOCAL over POOL, bits/word |
|---|---|---|---:|---:|
| ZL | POOLED | HEURISTIC | -0.259603 (C626) | 0.020422 (C627) |
| ZL | POOLED | STANDALONE_MAP | -0.270653 (C628) | 0.014124 (C629) |
| ZL | POOLED | MIXTURE_MAP | -0.223613 (C630) | 0.008044 (C631) |
| ZL | EQUAL_GROUP | HEURISTIC | -0.254893 (C643) | 0.034460 (C644) |
| ZL | EQUAL_GROUP | STANDALONE_MAP | -0.275100 (C645) | 0.023986 (C646) |
| ZL | EQUAL_GROUP | MIXTURE_MAP | -0.187634 (C647) | 0.040396 (C648) |
| IT | POOLED | HEURISTIC | -0.298819 (C665) | 0.006131 (C666) |
| IT | POOLED | STANDALONE_MAP | -0.306943 (C667) | 0.003904 (C668) |
| IT | POOLED | MIXTURE_MAP | -0.247375 (C669) | -0.018776 (C670) |
| IT | EQUAL_GROUP | HEURISTIC | -0.296049 (C682) | 0.009006 (C683) |
| IT | EQUAL_GROUP | STANDALONE_MAP | -0.311158 (C684) | 0.005584 (C685) |
| IT | EQUAL_GROUP | MIXTURE_MAP | -0.235336 (C686) | -0.028859 (C687) |

Positive gain means lower predictive loss for LOCAL. Every ending contrast in this fixed grid is negative; the pool differences are smaller and can change sign between witnesses. A better-trained copying candidate still fails the original predictive question. No smoothing, source, map, iteration or favorable weighting is selected after the outcome. The fixed operator grid is closed; neither failure refutes all copying processes or identifies an underlying language.


The figure displays the exact sealed E346 aggregate paths listed in its data ledger. There are no confidence intervals, significance tests or new native statistics. Both witnesses, both weighting schemes and all fixed fitters are visible; zero marks equal loss, not decipherment.

## 7. Physical and documentary readiness cannot be replaced by model confidence

E349 metadata support comprises 219 (C699) shared calendar loci and 194 (C700) label-type loci across 2 (C701) physical TRAIN groups. These exposed groups remain excluded from E329's original eligible population; no exclusion is relaxed. E350's central-illustration prediction is False (C702); horned quadrupeds are unresolved, not proven absent. Ordinary-script calendar additions do not supply a checked same-stage native crib: LR035 P2 is NOT_READY (C741), with linked researcher accounts rather than independent datings.

E351's original annotation-free single-token rule admits 0 (C706) of 194 (C704) shared labels. E352 separately freezes the source-format distinction: spatial locators and clock-like comments are not automatically uncertain or joined text. Its corrective policy yields 143 (C710) both-plain records, 99 (C712) literal-equal records and 119 (C711) both-single records among 194 (C709). It retains 44 (C714) disagreements among accepted records and 51 (C715) records not accepted in both witnesses. All original broad-readiness predictions remain {'B1': 'FAIL', 'B2': 'FAIL', 'B3': 'FAIL'} (C713). The old zero is not regraded. Literal agreement across Eva-/EvaT witnesses is not independently verified glyph identity or an object name.

E353 selects the first eligible f71r label mechanically before one original-page view; its unique-span and object-binding gates are {'G1': 'PASS', 'G2': 'UNKNOWN', 'G3': 'UNKNOWN'} (C716). Clock syntax is not coordinate ground truth. Native labels can name a figure, star, role or some other element; an illustration does not choose a meaning. No native semantic assignment or pristine confirmation claim follows.

The Fontana historical comparator separates original Munich Cod.icon.242 from Schulte's edited 1910 source and the Paris NAL635 described by Omont. LR037 verifies the original publication identity but retains its unavailable alphabet figure. LR038 independently acquires a publicly hosted original printed table with 23 (C745) labelled forms. The key is supplied, not recovered; a multi-component graphic can represent one letter, and the source describes below-word abbreviation marks. Neither the printed table nor its source metadata establishes handwritten equivalence or a Voynich key. [Source graphic review](../../../reports/LR038_ORIGINAL_HISTORICAL_ALPHABET_GRAPHIC_REPORT.md).

E348's complete physical partition gate is FAIL (C719), with mapping NOT_RUN (C720). E354's supplied-key pilot finds local shape support in 5 (C725) of 7 (C721) candidate gap groups, but its complete-reading gate remains FAIL (C723); mapping is NOT_RUN (C724). These are primed single-observer morphology judgements, not independent paleographic replication. Unknown unit/variant counts stay unknown, not zero solutions or a cipher-family refutation.

E355 audits the entire supplied reference span and rejects both opening-word and all-word exact agreement: FAIL (C727) / FAIL (C728). The reference page reads Oportet where we supplied Aperta, and writes supper where we supplied super. The final source candidate is uncertified, so no complete training truth is adopted. The corrected candidate is a new version; old inputs, freezes and failed readiness results are unchanged. A header-geometry assertion also caught an unfrozen metadata error before comparison; both versions and the failure remain preserved. [Reference audit](../../../reports/E355_HISTORICAL_SUPPLIED_REFERENCE_AUDIT_REPORT.md).

## 8. Research decision and limits

Continue with independently grounded physical units, uncertain reference alignment and prospective readings on known historical systems before expanding a native reader. The original manuscript operator question has been answered for its fixed population/settings and is closed. A hypothesis should predict a not-yet-consulted source span with explicit refusal; a fluent proposed word must not determine its own ink boundaries or editorial spelling.

All earlier identifiability, refusal misses and detection-limit failures remain. Internal arithmetic/retention audits are not external replication or peer review. This edition performs no new corpus analysis, download, manuscript view or experiment. Native validation/final material remains closed under the original split/exposure logs; development pages are not relabelled as fresh confirmation. No decipherment percentage, established language/cipher family, sounds or meanings follows. Novelty, human authorship/responsibility, redistribution rights and external review remain unresolved. The paper is internal, unsubmitted and unpublished; no researcher contact or cloud resource is initiated.

## Plain-language explanation

**Question.** What separates useful research progress from actually reading the manuscript?

**Approach.** We tested calculations on systems with supplied answers, compared stronger copying predictors with simpler patterns, and checked whether the original marks and reference words were reliable enough to support a reading.

**Findings.** The calculations improved, but the manuscript copying model still lost to the simpler ending model. The label-format correction did not establish reliable picture names. A historical alphabet is now available, but character boundaries remain unclear, and our supplied comparison phrase contained errors that are preserved and corrected explicitly.

**Limitations.** Good pattern prediction is not a translation. A printed key for another manuscript cannot be transferred automatically. The physical inspections are primed judgements, and uncertain words cannot become training truth. We have not deciphered Voynich.

**Next step.** Build reading tests around trustworthy sources and explicit uncertainty, freeze predictions before checking a new passage, and use the results to decide which native hypotheses deserve further experiments. Preserve this edition and every negative result along the way.
