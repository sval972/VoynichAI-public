"""Readable retrospective prose; all new displayed outcome values carry claim IDs."""
from fractions import Fraction as F
def manuscript(rows):
 d={r['key']:r for r in rows if 'key' in r}
 def show(key):
  r=d[key];v=r['value'];display=f'{v:.6f}' if isinstance(v,float) else str(v)
  return f"{display} ({r['id']})"
 def bare(key):return d[key]['value']
 refused=['| Study and test | Included cases refused / total | Changed-channel cases refused / total | Missing-source cases refused / total |','|---|---|---|---|']
 refused.append('| Original E327 GENERAL | '+show('E327_in_family_any_refused')+' / '+show('E327_in_family_worlds')+' | '+show('E327_channel_outside_any_refused')+' / '+show('E327_channel_outside_worlds')+' | '+show('E327_source_outside_any_refused')+' / '+show('E327_source_outside_worlds')+' |')
 for e,label,channel,source in (('E333','Adaptive E333 HYBRID','channel_outside','source_outside'),('E334','Fresh E334 HYBRID','strong_channel','new_source')):
  def rate(role):return show(f'{e}_{role}_HYBRID_any_checkpoint_refused')+' / '+show(f'{e}_{role}_HYBRID_worlds')
  refused.append(f'| {label} | {rate("in_family")} | {rate(channel)} | {rate(source)} |')
 native=['| Witness and fixed representation | Additive token mean | Backoff token mean | Additive equal-group mean | Backoff equal-group mean |','|---|---:|---:|---:|---:|']
 for view in ('ZL_strict-v1','IT_strict-v1'):
  for arm in ('RAW','ABBREV_A','ABBREV_B','ALLOGRAPH_A','ALLOGRAPH_B'):
   values=[show(f'E330_{view}_{est}_{arm}_{metric}') for metric in ('bits_per_token','equal_group_bits_per_token') for est in ('ADDITIVE','BACKOFF')]
   native.append(f'| {view} {arm} | '+ ' | '.join(values)+' |')
 contrast=['| Source/control | LOCAL gain over ENDING, bits/word | LOCAL gain over matched POOL, bits/word |','|---|---:|---:|']
 for role in ('IID','ENDING_ONLY','FULL_WORD_EDIT'):contrast.append(f'| E338 {role} | {show("E338_"+role+"_mean_LOCAL_over_ENDING_bits")} | {show("E338_"+role+"_mean_LOCAL_over_POOL_bits")} |')
 for lang in ('LA','EN'):contrast.append(f'| E339 {lang} | {show("E339_"+lang+"_token_weighted_LOCAL_over_ENDING_bits")} | {show("E339_"+lang+"_token_weighted_LOCAL_over_POOL_bits")} |')
 cap=F(*bare('E341_maximum512power_ceiling'));cr=d['E341_maximum512power_ceiling']['id']
 return f'''# Identifiability and confidence limits in unknown-script inference

Internal methods draft v0.5, 2026-10-08. Unsubmitted and unpublished. Retrospective synthesis of independently audited development studies; no new scientific prediction or corpus analysis. All 237 earlier claim definitions and [v0.4](../v0.4/manuscript.md) remain unchanged. [Exact claim ledger](claim_table.md). No language, cipher family, literal key, sound value or semantic interpretation of Voynich is established.

## Abstract

Exact probability calculations and strong relative confidence do not establish that a proposed unknown-script interpretation is correct. We qualify complete-word inference under supplied writing systems and test source/key ambiguity and whole-family refusal. Four-letter artificial controls recover most observable classes while coherent source/key descriptions remain indistinguishable. A general refusal test fails on many changed-channel cases. A structured alternative improves a fresh strong-change benchmark, yet misses every close-change case despite high relative confidence. An exact fixed-IID detection ceiling limits achievable rejection power; its stronger below-half prediction fails. Separately, a small manuscript training pilot shows that sparse estimation affects representation advantages without establishing physical sign equivalence. Qualified causal word predictors detect deliberate whole-word editing in bounded controls but show no comparable average benefit in selected Latin and English contrasts. These results identify limits and define a narrow next manuscript prediction question. They provide neither a translation nor calibrated confidence in meanings.

## 1. What is supplied, and what remains unknown

The earlier exact inference work sums all labelled writing paths and preserves complete-word stopping probabilities, alternative word ties and incomplete search intervals. Supplied historical rules and source counts qualify calculations; they do not independently identify an unknown writing system. Previous search improvements, failed time budgets and ambiguous word mixtures remain in the inherited ledger and prior edition. The current controls separate observable output distributions from source-letter labels and semantic claims.

E324 has {show('E324_base_hypotheses')} base hypotheses and {show('E324_labelled_hypotheses')} coherent labelled descriptions. E325 recovers {show('E325_correct_observable_classes_192')} observable classes among {show('E325_worlds')} worlds at its registered final training checkpoint, and improves {show('E325_improved_uniform_worlds_192')} reserved joint forecasts. Unique labelled keys remain {show('E325_unique_labelled_keys')}. Under its uniform alias prior, the single-description posterior cap is {show('E325_single_description_cap')}, interpreted as numerator/denominator. A recovered class does not select a semantic letter assignment. Individual word orbits depend on the distinct letters they contain; the description cap is not a blanket word-accuracy cap.

All these controls use candidate-specific proper normalization on a fixed finite output window. They are not unbounded manuscript word densities. Writing epsilon is an action weight, not an error probability. Whole-sequence prediction sums candidate products with one shared latent mechanism; multiplying independently mixed one-output probabilities would define a different model. The maximum training-informed versus uniform joint prediction ratio is {show('E325_joint_reweighting_cap')} for this supplied finite family and entire reserved sequence; it is not a per-output bound or semantic success rate.

## 2. Mathematical validity versus practical refusal

The test divides a proper alternative sequence probability by the maximum included-null likelihood. Under each fixed IID null it is dominated by a valid test process; the ratio itself need not be a martingale. The threshold and single-stream false-refusal guarantee remain those frozen in [E326](../../../experiments/E326_composite_refusal_qualification_protocol.md). No multiple-test or dependent-native guarantee is implied. This uses existing universal-inference mathematics, reviewed against a [primary methods source](https://arxiv.org/abs/2210.01948) in [LR026](../../../reports/LR026_UNIVERSAL_INFERENCE_METHOD_NOTE.md); no novelty theorem is claimed.

E327's original joint power gate is {show('E327_joint_refusal_control_pass')}. Its mathematically correct test misses many changed-channel cases. E331 adds a finite structured numerator; E332 qualifies efficient exact sequence arithmetic. E333 uses already exposed streams with an on-grid alternative containing their changed-channel process. It is adaptive evidence about mechanism sensitivity, not fresh confirmation or a rescue of the original failure. E334 freezes code, seeds and new profiles before E333 grading, then evaluates fresh off-grid and new-source streams.

The table retains all denominators and any registered-checkpoint refusal at the final sample budget:

{chr(10).join(refused)}

For the fresh HYBRID, strong-change plus new-source refusal is {show('E334_strong_and_new_any_checkpoint_refused')} / {show('E334_strong_and_new_worlds')}. Including close cases, overall outside refusal is {show('E334_outside_all_any_checkpoint_refused')} / {show('E334_outside_all_worlds')}. **The close-change cases are never removed from the overall denominator.** Their refusal count is {show('E334_close_channel_HYBRID_any_checkpoint_refused')} / {show('E334_close_channel_HYBRID_worlds')}, while {show('E334_close_channel_HYBRID_class_confident_unrefused')} are confidently assigned an included class and unrefused. One strong-change case also remains unrefused. E334's focused power gate passes by its original definition; it is not broad unknown-system calibration.

GENERAL misses every fresh strong-change case, while STRUCTURED misses every fresh new-source case. Their HYBRID reduces complementary weaknesses. All three retain the close-change misses. Relative class confidence ranks the included candidates; it cannot establish that the true system is among them. Alias descriptions still share their class mass.

## 3. A fixed near-null detection limit

E341 compares each declared close alternative to its same-key included null without new sampling or outcome-based null selection. For normalized positive null p and true q, delta=sum((q-p)^2/p); the IID product divergence is (1+delta)^n-1. Cauchy-Schwarz bounds total variation by half its square root. Any size-alpha refusal event has power at most alpha plus this variation bound, clipped to unity. Exact outward rational root brackets certify the saved products. Any-prefix refusal by n is an event in the full n-observation sample.

At the fixed final budget the outward power ceiling is {cap.numerator}/{cap.denominator}, displayed as {100*float(cap):.6f}% ({cr}). The registered below-half quantitative diagnostic is {show('E341_joint_ceiling_diagnostic_pass')}: its anticipated stronger statement failed. This upper bound rules out near-certain detection for this fixed ideal problem under its size constraint, but is not measured power and does not establish that HYBRID is optimal. It applies to one ideal finite-IID test, not dependent manuscript words, simultaneous tests or semantic correctness. No new sample/rate/bound search follows.

## 4. Limited manuscript representation sensitivity

E329's five-fold readiness remains {show('E329_joint_readiness_pass')}. Full documentary exclusions leave groups {show('E329_eligible_train_groups')}, with fold support {show('E329_eligible_fold_support')}. No exclusion is relaxed. E330 is a separate limited training-development pilot using {show('E330_selected_references')} references and excluding {show('E330_excluded_references')} old references. Leave-one-physical-group-out models preserve both witnesses, original spelling costs and generated word lengths. This small reused TRAIN population is not fresh generalization or protected evaluation.

The fixed alternatives are RAW; ABBREV_A (f→te, p→ke) and its reversed assignment; ALLOGRAPH_A (f→t, p→k) and its reversed assignment. Neither transformation adopts sounds or physical units. Complete surface-word losses include spelling-channel and stopping costs. Lower loss is better; all fixed arms and both weightings are retained:

{chr(10).join(native)}

Proper backoff improves RAW in both witnesses and weighting schemes. Both fixed allograph advantages shrink but remain positive. Sparse estimation is therefore a possible contributor to the earlier representation preference, not its proven sole cause. No physical sign equivalence, abbreviation convention, historical source or translation follows. The [original 2020 paleography review](../../../reports/LR027_ORIGINAL_PALEOGRAPHY_ARTICLE_REVIEW.md) is distinct from the later expansion proposal: method text was reviewed, but figures and hand assignments were not independently replicated. No smoothing, mapping or higher-order grid is reopened.

## 5. A qualified causal prediction question

E336 sums all terminated edit paths for a conditional next-word law. E337 compares the actual previous word with a fitting-parent pool matched on length and ending and weighted by observed frequency. Both mixtures choose the edit component once per whole word; unsupported strata share the same ending-based fallback, retaining every target. Fitting uses a fixed minimum-edit alignment heuristic. Correct scoring does not make that fitting rule a likelihood estimator. [LR028](../../../reports/LR028_STOCHASTIC_EDIT_ESTIMATION_METHOD_REVIEW.md) reviews a [primary stochastic-edit preprint](https://arxiv.org/abs/cmp-lg/9610005v3); its joint string-pair estimation is not adopted for our conditional model.

E338's deliberate full-word-edit control is detected in {show('E338_FULL_WORD_EDIT_positive_detections')} / {show('E338_FULL_WORD_EDIT_worlds')} worlds. IID and ending-only controls each have no detections by the frozen criteria. These are bounded supplied artificial processes, not a population false-positive theorem. E339 retains original Latin/English word boundaries and uses exposed source-FIT groups, with no punctuation or excluded-word bridging. Its arithmetic/readiness pass does not require an edit improvement.

{chr(10).join(contrast)}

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
'''
