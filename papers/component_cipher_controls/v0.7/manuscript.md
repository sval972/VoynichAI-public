_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Identifiability and confidence limits in unknown-script inference

Internal methods draft v0.7, 2026-10-09. Unsubmitted and unpublished. Retrospective synthesis of completed development studies; no new corpus analysis, experiment or source-pixel inspection. All 746 v0.6 claim definitions and earlier editions remain unchanged. [Exact claim ledger](claim_table.md); [previous edition](../v0.6/manuscript.md). No language, cipher family, literal key, sound value or semantic interpretation of Voynich is established.

## Abstract

Correct inference within a supplied family is a necessary computational achievement but does not demonstrate that an unknown manuscript belongs to that family. Earlier controls expose coherent source/key aliases, refusal misses and a failed native copying contrast. We extend their evidence record to physical recognition and ordered lexical inference. Exhaustively qualified image arithmetic does not make connected components or holes into historical letters. Supplied-template recognition refuses several faint-source forms; a pixel-fate diagnosis identifies lost and detached material without repairing the reader. Exact ordered dictionary inference succeeds on many constructed known-language cases yet returns unique wrong keys after real words are removed. A fixed six-spelling manuscript constraint question has no complete key in any supplied inventory, and a conditional conflict analysis preserves that failure rather than discarding incompatible words. Source-role, picture-name, image-resolution and abbreviation uncertainties remain. These results delimit evidence needed for a reading; they provide no decipherment or calibrated native-language confidence.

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


## 8. Physical arithmetic is not physical letter identity

E357 qualifies 131072 (C747) binary-mask/connectivity cases and 1331 (C748) scalar grayscale cases. E364 independently qualifies 131072 (C755) mask/connectivity cases and 10081 (C756) hole entries. Both test algorithms; neither identifies historical units. On real ink, connected-component, horizontal-gap and loop-count policies fail their registered reading controls. The fixed known Paris word has foreground-eight hole counts 4 (C766) / 40 (C767) / 2 (C768) at the respective gray cutoffs. These counts include every retained hole, not typed vowels or a measured alphabet. No small-hole filter rescues the old failure.

E374 uses a supplied printed reference key, fixed geometry, exact binary normalization and a predeclared acceptance/margin policy. It independently matches 138 (C774) source shapes and 5382 (C776) score entries. The primary results are:

| Cutoff | Cases | Correct accepted | Wrong accepted | Refused | Forced best correct |
|---|---:|---:|---:|---:|---:|
| Darker | 23 (C779) | 19 (C780) | 0 (C781) | 4 (C782) | 21 (C783) |
| Lighter | 23 (C784) | 23 (C785) | 0 (C786) | 0 (C787) | 23 (C788) |

Coverage fails at the darker cutoff, despite no wrong accepted result. Forced a→i and c→a are wrong and refused. The smaller-grid sensitivity does not regrade primary coverage. E375 follows every missing reference pixel: 46 (C789) records and 1883 (C790) missing-pixel fates. For a, reference/query dimensions are [[47, 24], [22, 24]] (C792), with 337 (C795) absent pixels and 60 (C796) detached pixels in another same-owner component. For c, dimensions are [[35, 22], [35, 11]] (C797), with 174 (C800) absent and 24 (C801) detached pixels. Large extent loss is an outcome-informed association, not an isolated causal intervention or a repaired recognizer. One-major-component policies can omit physically meaningful fragments; supplied labels and reference identities remain required inputs.

## 9. Ordered lexical correctness and missing-vocabulary false uniqueness

E376's unchanged solver enforces exact order, within-word equality and one shared injective codepoint mapping across words. It preserves all ties, maps only observed cipher characters, and labels capped search CENSORED rather than impossible. Independent injection enumeration matches 98304 (C802) tiny finite cases, 144384 (C803) partial-key entries and 184320 (C805) root supports. A complete zero is a finite-family no-match; a capped zero is not one. Earlier alphagram search permits different letter ordering and is not this test.

E377 constructs 128 (C850) supplied-language positive cases and 768 (C851) omission cases from the same fitting vocabularies. Sets deliberately share characters; they are not random historical passages or an independent language-recognition benchmark. Separate fixed-order relational joins check 896 (C848) runs. The generating observed key is retained in every positive case, with ambiguity preserved. Omissions remove one real selected word, leaving the query unchanged:

| Inventory | Positive cases | Unique true | Ambiguous positive | Omission cases | Complete no-match | Unique wrong | Ambiguous omission |
|---|---:|---:|---:|---:|---:|---:|---:|
| AR_LETTERS | 32 (C808) | 31 (C809) | 1 (C812) | 192 (C813) | 191 (C816) | 1 (C815) | 0 (C817) |
| EN_LETTERS | 32 (C818) | 31 (C819) | 1 (C822) | 192 (C823) | 192 (C826) | 0 (C825) | 0 (C827) |
| HE_FINAL | 32 (C828) | 30 (C829) | 2 (C832) | 192 (C833) | 188 (C836) | 3 (C835) | 1 (C837) |
| LA_EXPANDED | 32 (C838) | 31 (C839) | 1 (C842) | 192 (C843) | 191 (C846) | 1 (C845) | 0 (C847) |

There are 5 (C855) unique wrong omission runs from 3 (C856) underlying cases; they are not independent failures. The literal Latin example changes ['abram', 'aram', 'amram', 'merear', 'mare', 'meam'] (C853) into ['auram', 'aram', 'amram', 'merear', 'mare', 'meam'] (C854) after the actual first word is omitted from the supplied vocabulary. A unique consistent key can therefore be wrong even when the finite solver is exact. This is a concrete limitation, not a native error-rate estimate. The fixed missing-vocabulary uniqueness guarantee fails and is carried forward. Related Bible-derived source inventories, period, genre, spelling and fixed normalization views constrain applicability. No language winner or posterior is inferred.


Figure: saved constructed-case counts only. Panels retain different denominators and every view; no confidence intervals, native rates or language ranking. Original failed constructor code is preserved with a frozen source-header-only adapter before cases were built.

## 10. Fixed manuscript constraint failure and its smallest conflicts

E371 is a separate outcome-informed documented-role correction: the paired TRAIN graph contains 71 (C770) illustration/prose shared types and 6 (C771) support candidates. Metadata roles are not certified picture names. The original E368 failure and neutral-L0 diagnosis remain; correcting source semantics does not retroactively change old results.

E378 fixes all six spellings in rank order: okaiin, otol, otaiin, okol, okaly, otaldy. No prefix/vowel deletion, reversal, final-form merge, word-specific repair, dictionary growth or frequency winner is allowed. It retains 150 (C858) unchanged TRAIN witness references and 24 (C857) complete prefix/view runs. Prefix key counts are:

| Fixed inventory | Prefix one | Two | Three | Four | Five | Full six |
|---|---:|---:|---:|---:|---:|---:|
| AR_LETTERS | 3 (C861) | 3 (C862) | 0 (C863) | 0 (C864) | 0 (C865) | 0 (C866) |
| EN_LETTERS | 1 (C867) | 0 (C868) | 0 (C869) | 0 (C870) | 0 (C871) | 0 (C872) |
| HE_FINAL | 5 (C873) | 25 (C874) | 0 (C875) | 0 (C876) | 0 (C877) | 0 (C878) |
| LA_EXPANDED | 8 (C879) | 4 (C880) | 0 (C881) | 0 (C882) | 0 (C883) | 0 (C884) |

All complete full-six results are zero: the prospective support and unique-full-set predictions fail. English okaiin alone conditionally fits really, but adding another fixed spelling makes its shared key impossible in that dictionary. Such an appealing single-word match is not a reading. Partial-key counts may increase when a new cipher character admits multiple extensions; the prefixes never replace the primary full set. Dictionary absences or misidentified codepoint units can alone cause failure. No historical language, transcription or more complex encoding is rejected by this bounded family result.

E379 then freezes an outcome-informed exhaustive diagnosis, retaining 252 (C885) nonempty subset/view cases. All complete solution sets independently match relational joins. The okaiin/otaiin pair is already a minimal conflict in each vocabulary; their only literal difference is the second k/t codepoint. The shorter otol/okol contrast does fit in every vocabulary. The conflict is thus specific to those words and supplied inventories, not a universal impossibility of that contrast. Overlapping subsets are not independent trials, confidence values or language scores:

| Inventory | Positive subsets | Zero subsets | Minimal conflicts | Largest positive size | otol/okol keys |
|---|---:|---:|---:|---:|---:|
| AR_LETTERS | 17 (C887) | 46 (C888) | 9 (C889) | 3 (C891) | 10 (C892) |
| EN_LETTERS | 9 (C895) | 54 (C896) | 12 (C897) | 2 (C899) | 2 (C900) |
| HE_FINAL | 23 (C903) | 40 (C904) | 14 (C905) | 3 (C907) | 18 (C908) |
| LA_EXPANDED | 16 (C911) | 47 (C912) | 10 (C913) | 2 (C915) | 2 (C916) |

A minimal zero means its every nonempty proper subset still fits; it does not mean a word is wrong or should be dropped. No positive subset reaches four selected words. Neither choosing an easier subset nor ranking languages by small-set fit rescues E378. The fixed ordered inventory family is closed for native claims. Larger dictionaries or different units require an independently justified new question and known-answer qualification, not silent changes to obtain a positive.

## 11. Source metadata, visible ink and preserved provenance

The permitted E373 diagram panel orientation is supported, while its exact supplied label correspondence and exclusive object binding remain UNKNOWN. The f88v/89r compound includes protected test material and is not requested or viewed under a guessed crop. Native role metadata, clock locators and supplied codepoints cannot certify intrinsic sign boundaries or named objects.

LR041 supplies an institutional medieval botanical reference and source-derived folio/image links, not a semantic crib. Its amended final discovery query is explicitly outcome-informed; initial printed-only results, forbidden object-page fetch and relative-link failure remain preserved. Resolving an advertised anchor against the actual HTML base reaches the folio record without guessing an item identifier. Catalogue expansions and modern plant identifications are not certified original ink or taxa.

E380's primary advertised derivative has dimensions [398, 600] (C922) and the first complete inscription/abbreviation remains UNKNOWN. Separate caption contexts do not establish independent sources or exclusive modern taxa. E381's first optional image contains 224400 (C925) pixels against a frozen target of 955200 (C927); its raw-size prediction fails. E382 shows that this existing auxiliary is a closer scene detail but clips the fixed first-caption prefix. Its coverage fails, with 1 (C929) whole view, 0 (C930) details and 0 (C931) requests in that separate content scope. The target is not switched to another caption. These outcomes distinguish source availability, framing and reading readiness.

The original E355 log's nine passed fixtures do not establish their exact original source version: the original individual binding is absent, True (C760). E364 records and reruns the current 9 (C759) fixtures; the non-retroactive qualification flag is True (C761). The original module/source-position comparison results are separately preserved. This version gap is not repaired by a current rerun, a checksum or paper wording.

Before this edition, E383 freshly checks 42797 (C933) declared immutable files from 419 (C935) prior manifests, totaling 6581155000 (C934) bytes, with status PASS (C932). Protected contents participate only as opaque byte checksums. All matches confirm archive integrity within the frozen scope; they do not prove scientific interpretations, historical authenticity, an originally unbound test version or external replication. New editorial artifacts are separately bound and audited without repeating the full archive scan at each minor checkpoint.

## 12. Research decision and limits

Continue with a source-faithful physical reader that preserves faint and detached material, and a separately qualified, tightly declared interpretation family. The current one-major-component policy and fixed native ordered-dictionary setup remain failed/closed. A new physical policy can be motivated by the pixel-fate diagnosis, but must pass known-source correctness and refusal controls before handwritten-word or native use. Strong within-family fit must retain missing-family alternatives, source/key aliases and physical uncertainty.

All earlier refusal misses, the failed stronger detection ceiling and native copying failures remain in this edition. Internal arithmetic and retention audits are not external replication, independent paleography or peer review. No new corpus aggregate, download, source image view, training run or translation is performed by the paper build. Native validation/final material remains closed under original split/exposure logs; development exposure is not fresh confirmation. No decipherment percentage, established language/cipher family, sounds or meanings follows. Novelty, human authorship/responsibility, source redistribution and external review remain unresolved. The paper is internal, unsubmitted and unpublished; no researcher contact or cloud resource is initiated.

## Plain-language explanation

**Question.** Why can a method look successful while still failing to read the manuscript?

**Approach.** We check calculations on examples with known answers, examine what image processing loses, and require several manuscript spellings to share one consistent rule. We preserve failed tests and compare catalogue wording with the available ink images.

**Findings.** Correct calculations can still produce one wrong dictionary answer when the real word is missing. Our fixed simple substitution setup cannot explain all six chosen manuscript spellings. Some image methods lose faint or detached parts of a sign, and some advertised scans omit or blur the inscription needed for a reading check.

**Limitations.** These failures do not identify Voynich's language or rule out every writing system. The dictionaries are limited, the physical units are uncertain, and the guided image checks are not independent readings. We have not deciphered Voynich.

**Next step.** Build and test a reader that keeps uncertain strokes, then test a clearly defined interpretation rule on known answers before applying it to more manuscript passages. Keep alternative explanations and uncertainty visible throughout.
