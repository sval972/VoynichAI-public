"""Retrospective prose: preserve v0.5 body and bind every new numerical outcome."""
from pathlib import Path

def manuscript(claims):
    index={c['key']:c for c in claims if 'key' in c}
    def show(key):
        c=index[key];v=c['value'];s=f'{v:.6f}' if type(v) is float else str(v)
        return f"{s} ({c['id']})"
    old=Path('papers/component_cipher_controls/v0.5/manuscript.md').read_text(encoding='utf-8')
    old=old.replace('Internal methods draft v0.5, 2026-10-08.','Internal methods draft v0.6, 2026-10-08.',1)
    old=old.replace('All 237 earlier claim definitions and [v0.4](../v0.4/manuscript.md) remain unchanged.','All 508 v0.5 claim definitions and [v0.5](../v0.5/manuscript.md) remain unchanged; the inherited definitions include the original 237.',1)
    old=old.replace('These results identify limits and define a narrow next manuscript prediction question.','The manuscript prediction question is now completed: the fixed copying predictor fails against the simpler ending model even after qualified conditional MAP fitting. Separate physical and historical pilots expose unresolved unit boundaries, annotation roles and errors in a supplied reference.',1)
    assert old.count('## 6. Research decision and limitations')==1
    old=old.split('## 6. Research decision and limitations')[0]
    causal=f'''## 6. Qualified fitting and the completed manuscript contrast

E342 qualifies conditional expected counts and a prior-regularized MAP step in {show('E342_posterior_cases')} exact posterior cases and {show('E342_enumerated_complete_paths')} complete paths. E343 qualifies iterative log arithmetic against an independent numeric route, retaining {show('E343_tolerated_negative_binary64_objective_changes')} tolerated negative rounding change. These are local conditional MAP fits under a prior, not maximum likelihood, global convergence or a mechanism identification. Joint-word mixture responsibilities and complete stopping costs are retained.

Fresh supplied E344 controls contain {show('E344_worlds')} worlds and {show('E344_reserved_pairs')} reserved pairs. The fixed mixture detects {show('E344_FULL_WORD_EDIT_detections')} of {show('E344_FULL_WORD_EDIT_worlds')} deliberate edit worlds, with {show('E344_IID_detections')} IID and {show('E344_ENDING_ONLY_detections')} ending-only detections among {show('E344_IID_worlds')} worlds each. Its mean reserved improvement over the old heuristic is {show('E344_mean_MAP_gain')} bits/word on the deliberate-edit role. The artificial two-letter source laws were supplied; this is bounded fitting adequacy, not a native copying or population specificity theorem.

Source-faithful E345 natural contrasts use {show('E345_evaluation_pairs')} exposed FIT pairs and retain all models. The mixture's pooled LOCAL gains over ENDING/POOL are {show('E345_LA_MIXTURE_MAP_POOLED_ENDING')} / {show('E345_LA_MIXTURE_MAP_POOLED_POOL')} in Latin and {show('E345_EN_MIXTURE_MAP_POOLED_ENDING')} / {show('E345_EN_MIXTURE_MAP_POOLED_POOL')} in English. These are reused development folds, not fresh natural-language tests. Their near-zero pool contrasts and negative ending contrasts do not establish non-copying truth; natural language has many sources of dependence.

E340's original manuscript prediction gate is {show('E340_joint_native_contrast_pass')}. E346 preserves the same {show('E346_evaluation_pairs')} original TRAIN pairs, both correlated witnesses and every selected physical group. Its registered joint gain gate remains {show('E346_primary_gate')}, despite exact-density and fitting checks. All fixed arms, support/fallback and both weighting summaries remain in the claim appendix. Adjacency in a transcription is not certified physical writing order.

| Witness | Weighting | Fitter | LOCAL over ENDING, bits/word | LOCAL over POOL, bits/word |
|---|---|---|---:|---:|
'''
    for view,label in (('ZL_strict-v1','ZL'),('IT_strict-v1','IT')):
        for weighting in ('POOLED','EQUAL_GROUP'):
            for fitter in ('HEURISTIC','STANDALONE_MAP','MIXTURE_MAP'):
                causal+=f"| {label} | {weighting} | {fitter} | {show(f'E346_{view}_{fitter}_{weighting}_ENDING')} | {show(f'E346_{view}_{fitter}_{weighting}_POOL')} |\n"
    causal+='''
Positive gain means lower predictive loss for LOCAL. Every ending contrast in this fixed grid is negative; the pool differences are smaller and can change sign between witnesses. A better-trained copying candidate still fails the original predictive question. No smoothing, source, map, iteration or favorable weighting is selected after the outcome. The fixed operator grid is closed; neither failure refutes all copying processes or identifies an underlying language.

![All fixed native contrasts, with witnesses and weighting schemes retained](figures/native_fixed_contrasts.png)

The figure displays the exact sealed E346 aggregate paths listed in its data ledger. There are no confidence intervals, significance tests or new native statistics. Both witnesses, both weighting schemes and all fixed fitters are visible; zero marks equal loss, not decipherment.

## 7. Physical and documentary readiness cannot be replaced by model confidence

'''
    physical=f'''E349 metadata support comprises {show('E349_shared_loci')} shared calendar loci and {show('E349_shared_labels')} label-type loci across {show('E349_group_count')} physical TRAIN groups. These exposed groups remain excluded from E329's original eligible population; no exclusion is relaxed. E350's central-illustration prediction is {show('E350_primary_prediction')}; horned quadrupeds are unresolved, not proven absent. Ordinary-script calendar additions do not supply a checked same-stage native crib: LR035 P2 is {show('LR035_P2')}, with linked researcher accounts rather than independent datings.

E351's original annotation-free single-token rule admits {show('E351_both_clear_single')} of {show('E351_shared_Lz')} shared labels. E352 separately freezes the source-format distinction: spatial locators and clock-like comments are not automatically uncertain or joined text. Its corrective policy yields {show('E352_both_plain')} both-plain records, {show('E352_plain_equal')} literal-equal records and {show('E352_both_single')} both-single records among {show('E352_labels')}. It retains {show('E352_plain_disagree')} disagreements among accepted records and {show('E352_not_both_plain')} records not accepted in both witnesses. All original broad-readiness predictions remain {show('E352_gates')}. The old zero is not regraded. Literal agreement across Eva-/EvaT witnesses is not independently verified glyph identity or an object name.

E353 selects the first eligible f71r label mechanically before one original-page view; its unique-span and object-binding gates are {show('E353_gates')}. Clock syntax is not coordinate ground truth. Native labels can name a figure, star, role or some other element; an illustration does not choose a meaning. No native semantic assignment or pristine confirmation claim follows.

The Fontana historical comparator separates original Munich Cod.icon.242 from Schulte's edited 1910 source and the Paris NAL635 described by Omont. LR037 verifies the original publication identity but retains its unavailable alphabet figure. LR038 independently acquires a publicly hosted original printed table with {show('LR038_printed_correspondences')} labelled forms. The key is supplied, not recovered; a multi-component graphic can represent one letter, and the source describes below-word abbreviation marks. Neither the printed table nor its source metadata establishes handwritten equivalence or a Voynich key. [Source graphic review](../../../reports/LR038_ORIGINAL_HISTORICAL_ALPHABET_GRAPHIC_REPORT.md).

E348's complete physical partition gate is {show('E348_G2')}, with mapping {show('E348_G4')}. E354's supplied-key pilot finds local shape support in {show('E354_supported_group_count')} of {show('E348_original_gap_groups_retained')} candidate gap groups, but its complete-reading gate remains {show('E354_G3')}; mapping is {show('E354_G4')}. These are primed single-observer morphology judgements, not independent paleographic replication. Unknown unit/variant counts stay unknown, not zero solutions or a cipher-family refutation.

E355 audits the entire supplied reference span and rejects both opening-word and all-word exact agreement: {show('E355_P2')} / {show('E355_P3')}. The reference page reads Oportet where we supplied Aperta, and writes supper where we supplied super. The final source candidate is uncertified, so no complete training truth is adopted. The corrected candidate is a new version; old inputs, freezes and failed readiness results are unchanged. A header-geometry assertion also caught an unfrozen metadata error before comparison; both versions and the failure remain preserved. [Reference audit](../../../reports/E355_HISTORICAL_SUPPLIED_REFERENCE_AUDIT_REPORT.md).

## 8. Research decision and limits

Continue with independently grounded physical units, uncertain reference alignment and prospective readings on known historical systems before expanding a native reader. The original manuscript operator question has been answered for its fixed population/settings and is closed. A hypothesis should predict a not-yet-consulted source span with explicit refusal; a fluent proposed word must not determine its own ink boundaries or editorial spelling.

All earlier identifiability, refusal misses and detection-limit failures remain. Internal arithmetic/retention audits are not external replication or peer review. This edition performs no new corpus analysis, download, manuscript view or experiment. Native validation/final material remains closed under the original split/exposure logs; development pages are not relabelled as fresh confirmation. No decipherment percentage, established language/cipher family, sounds or meanings follows. Novelty, human authorship/responsibility, redistribution rights and external review remain unresolved. The paper is internal, unsubmitted and unpublished; no researcher contact or cloud resource is initiated.

## Plain-language explanation

**Question.** What separates useful research progress from actually reading the manuscript?

**Approach.** We tested calculations on systems with supplied answers, compared stronger copying predictors with simpler patterns, and checked whether the original marks and reference words were reliable enough to support a reading.

**Findings.** The calculations improved, but the manuscript copying model still lost to the simpler ending model. The label-format correction did not establish reliable picture names. A historical alphabet is now available, but character boundaries remain unclear, and our supplied comparison phrase contained errors that are preserved and corrected explicitly.

**Limitations.** Good pattern prediction is not a translation. A printed key for another manuscript cannot be transferred automatically. The physical inspections are primed judgements, and uncertain words cannot become training truth. We have not deciphered Voynich.

**Next step.** Build reading tests around trustworthy sources and explicit uncertainty, freeze predictions before checking a new passage, and use the results to decide which native hypotheses deserve further experiments. Preserve this edition and every negative result along the way.
'''
    return old+causal+physical
