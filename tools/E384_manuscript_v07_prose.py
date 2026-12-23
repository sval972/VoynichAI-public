from pathlib import Path

def manuscript(claims):
    by={c.get('key'):c for c in claims if c.get('key')}
    def f(key):
        c=by[key];v=c['value'];s=f'{v:.6f}' if type(v) is float else str(v)
        return s+' ('+c['id']+')'
    old=Path('papers/component_cipher_controls/v0.6/manuscript.md').read_text(encoding='utf8')
    body='## 1.'+old.split('## 1.',1)[1].split('## 8. Research decision and limits',1)[0]
    text=f'''# Identifiability and confidence limits in unknown-script inference

Internal methods draft v0.7, 2026-10-09. Unsubmitted and unpublished. Retrospective synthesis of completed development studies; no new corpus analysis, experiment or source-pixel inspection. All 746 v0.6 claim definitions and earlier editions remain unchanged. [Exact claim ledger](claim_table.md); [previous edition](../v0.6/manuscript.md). No language, cipher family, literal key, sound value or semantic interpretation of Voynich is established.

## Abstract

Correct inference within a supplied family is a necessary computational achievement but does not demonstrate that an unknown manuscript belongs to that family. Earlier controls expose coherent source/key aliases, refusal misses and a failed native copying contrast. We extend their evidence record to physical recognition and ordered lexical inference. Exhaustively qualified image arithmetic does not make connected components or holes into historical letters. Supplied-template recognition refuses several faint-source forms; a pixel-fate diagnosis identifies lost and detached material without repairing the reader. Exact ordered dictionary inference succeeds on many constructed known-language cases yet returns unique wrong keys after real words are removed. A fixed six-spelling manuscript constraint question has no complete key in any supplied inventory, and a conditional conflict analysis preserves that failure rather than discarding incompatible words. Source-role, picture-name, image-resolution and abbreviation uncertainties remain. These results delimit evidence needed for a reading; they provide no decipherment or calibrated native-language confidence.

{body}
## 8. Physical arithmetic is not physical letter identity

E357 qualifies {f('E357_mask_connectivity_cases')} binary-mask/connectivity cases and {f('E357_gray_scalar_cases')} scalar grayscale cases. E364 independently qualifies {f('E364_mask_connectivity_cases')} mask/connectivity cases and {f('E364_hole_entries_compared')} hole entries. Both test algorithms; neither identifies historical units. On real ink, connected-component, horizontal-gap and loop-count policies fail their registered reading controls. The fixed known Paris word has foreground-eight hole counts {f('E365_word_holes_100')} / {f('E365_word_holes_130')} / {f('E365_word_holes_160')} at the respective gray cutoffs. These counts include every retained hole, not typed vowels or a measured alphabet. No small-hole filter rescues the old failure.

E374 uses a supplied printed reference key, fixed geometry, exact binary normalization and a predeclared acceptance/margin policy. It independently matches {f('E374_all_normalized_source_shapes')} source shapes and {f('E374_all_score_entries')} score entries. The primary results are:

| Cutoff | Cases | Correct accepted | Wrong accepted | Refused | Forced best correct |
|---|---:|---:|---:|---:|---:|
| Darker | {f('E374_primary_100_cases')} | {f('E374_primary_100_accepted_correct')} | {f('E374_primary_100_accepted_wrong')} | {f('E374_primary_100_refused')} | {f('E374_primary_100_forced_unique_correct')} |
| Lighter | {f('E374_primary_160_cases')} | {f('E374_primary_160_accepted_correct')} | {f('E374_primary_160_accepted_wrong')} | {f('E374_primary_160_refused')} | {f('E374_primary_160_forced_unique_correct')} |

Coverage fails at the darker cutoff, despite no wrong accepted result. Forced a→i and c→a are wrong and refused. The smaller-grid sensitivity does not regrade primary coverage. E375 follows every missing reference pixel: {f('E375_pixel_fate_records')} records and {f('E375_missing_reference_pixels')} missing-pixel fates. For a, reference/query dimensions are {f('E375_a_dimensions')}, with {f('E375_a_absent')} absent pixels and {f('E375_a_present_same_owner_other_component')} detached pixels in another same-owner component. For c, dimensions are {f('E375_c_dimensions')}, with {f('E375_c_absent')} absent and {f('E375_c_present_same_owner_other_component')} detached pixels. Large extent loss is an outcome-informed association, not an isolated causal intervention or a repaired recognizer. One-major-component policies can omit physically meaningful fragments; supplied labels and reference identities remain required inputs.

## 9. Ordered lexical correctness and missing-vocabulary false uniqueness

E376's unchanged solver enforces exact order, within-word equality and one shared injective codepoint mapping across words. It preserves all ties, maps only observed cipher characters, and labels capped search CENSORED rather than impossible. Independent injection enumeration matches {f('E376_finite_cases')} tiny finite cases, {f('E376_total_partial_key_entries')} partial-key entries and {f('E376_root_candidate_support_entries')} root supports. A complete zero is a finite-family no-match; a capped zero is not one. Earlier alphagram search permits different letter ordering and is not this test.

E377 constructs {f('E377_design_positive_cases')} supplied-language positive cases and {f('E377_design_omission_cases')} omission cases from the same fitting vocabularies. Sets deliberately share characters; they are not random historical passages or an independent language-recognition benchmark. Separate fixed-order relational joins check {f('E377_runs')} runs. The generating observed key is retained in every positive case, with ambiguity preserved. Omissions remove one real selected word, leaving the query unchanged:

| Inventory | Positive cases | Unique true | Ambiguous positive | Omission cases | Complete no-match | Unique wrong | Ambiguous omission |
|---|---:|---:|---:|---:|---:|---:|---:|
'''
    for view in ('AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'):
        keys=[(view+'_positive_'+x) for x in ('cases','complete_unique_true','complete_ambiguous')]+[(view+'_omission_'+x) for x in ('cases','complete_no_match','complete_unique_wrong','complete_ambiguous')]
        text+='| '+view+' | '+' | '.join(f('E377_'+k) for k in keys)+' |\n'
    text+=f'''
There are {f('E377_example_wrong_runs')} unique wrong omission runs from {f('E377_example_underlying_cases')} underlying cases; they are not independent failures. The literal Latin example changes {f('E377_example_original_true_words')} into {f('E377_example_conditional_wrong_words')} after the actual first word is omitted from the supplied vocabulary. A unique consistent key can therefore be wrong even when the finite solver is exact. This is a concrete limitation, not a native error-rate estimate. The fixed missing-vocabulary uniqueness guarantee fails and is carried forward. Related Bible-derived source inventories, period, genre, spelling and fixed normalization views constrain applicability. No language winner or posterior is inferred.

![Known-language lexical controls with separate positive and omission denominators](figures/known_lexical_controls.png)

Figure: saved constructed-case counts only. Panels retain different denominators and every view; no confidence intervals, native rates or language ranking. Original failed constructor code is preserved with a frozen source-header-only adapter before cases were built.

## 10. Fixed manuscript constraint failure and its smallest conflicts

E371 is a separate outcome-informed documented-role correction: the paired TRAIN graph contains {f('E371_PAIR_cross_illustration_prose_types')} illustration/prose shared types and {f('E371_PAIR_candidate_types')} support candidates. Metadata roles are not certified picture names. The original E368 failure and neutral-L0 diagnosis remain; correcting source semantics does not retroactively change old results.

E378 fixes all six spellings in rank order: okaiin, otol, otaiin, okol, okaly, otaldy. No prefix/vowel deletion, reversal, final-form merge, word-specific repair, dictionary growth or frequency winner is allowed. It retains {f('E378_source_witness_references')} unchanged TRAIN witness references and {f('E378_runs')} complete prefix/view runs. Prefix key counts are:

| Fixed inventory | Prefix one | Two | Three | Four | Five | Full six |
|---|---:|---:|---:|---:|---:|---:|
'''
    for view in ('AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'):
        text+='| '+view+' | '+' | '.join(f('E378_'+view+'_prefix_'+str(n)) for n in range(1,7))+' |\n'
    text+=f'''
All complete full-six results are zero: the prospective support and unique-full-set predictions fail. English okaiin alone conditionally fits really, but adding another fixed spelling makes its shared key impossible in that dictionary. Such an appealing single-word match is not a reading. Partial-key counts may increase when a new cipher character admits multiple extensions; the prefixes never replace the primary full set. Dictionary absences or misidentified codepoint units can alone cause failure. No historical language, transcription or more complex encoding is rejected by this bounded family result.

E379 then freezes an outcome-informed exhaustive diagnosis, retaining {f('E379_cases')} nonempty subset/view cases. All complete solution sets independently match relational joins. The okaiin/otaiin pair is already a minimal conflict in each vocabulary; their only literal difference is the second k/t codepoint. The shorter otol/okol contrast does fit in every vocabulary. The conflict is thus specific to those words and supplied inventories, not a universal impossibility of that contrast. Overlapping subsets are not independent trials, confidence values or language scores:

| Inventory | Positive subsets | Zero subsets | Minimal conflicts | Largest positive size | otol/okol keys |
|---|---:|---:|---:|---:|---:|
'''
    for view in ('AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'):
        text+='| '+view+' | '+' | '.join(f('E379_'+view+'_'+k) for k in ('positive_subsets','zero_subsets','minimal_conflicts','largest_positive_size','pair_2_4_keys'))+' |\n'
    text+=f'''
A minimal zero means its every nonempty proper subset still fits; it does not mean a word is wrong or should be dropped. No positive subset reaches four selected words. Neither choosing an easier subset nor ranking languages by small-set fit rescues E378. The fixed ordered inventory family is closed for native claims. Larger dictionaries or different units require an independently justified new question and known-answer qualification, not silent changes to obtain a positive.

## 11. Source metadata, visible ink and preserved provenance

The permitted E373 diagram panel orientation is supported, while its exact supplied label correspondence and exclusive object binding remain UNKNOWN. The f88v/89r compound includes protected test material and is not requested or viewed under a guessed crop. Native role metadata, clock locators and supplied codepoints cannot certify intrinsic sign boundaries or named objects.

LR041 supplies an institutional medieval botanical reference and source-derived folio/image links, not a semantic crib. Its amended final discovery query is explicitly outcome-informed; initial printed-only results, forbidden object-page fetch and relative-link failure remain preserved. Resolving an advertised anchor against the actual HTML base reaches the folio record without guessing an item identifier. Catalogue expansions and modern plant identifications are not certified original ink or taxa.

E380's primary advertised derivative has dimensions {f('E380_source_actual_size')} and the first complete inscription/abbreviation remains UNKNOWN. Separate caption contexts do not establish independent sources or exclusive modern taxa. E381's first optional image contains {f('E381_actual_pixels')} pixels against a frozen target of {f('E381_size_target')}; its raw-size prediction fails. E382 shows that this existing auxiliary is a closer scene detail but clips the fixed first-caption prefix. Its coverage fails, with {f('E382_whole_views')} whole view, {f('E382_details')} details and {f('E382_requests')} requests in that separate content scope. The target is not switched to another caption. These outcomes distinguish source availability, framing and reading readiness.

The original E355 log's nine passed fixtures do not establish their exact original source version: the original individual binding is absent, {f('E364_gap_original_fixture_version_binding_absent')}. E364 records and reruns the current {f('E364_gap_tests')} fixtures; the non-retroactive qualification flag is {f('E364_gap_not_retroactive_preregistration_repair')}. The original module/source-position comparison results are separately preserved. This version gap is not repaired by a current rerun, a checksum or paper wording.

Before this edition, E383 freshly checks {f('E383_files_checked')} declared immutable files from {f('E383_source_manifests')} prior manifests, totaling {f('E383_bytes_read')} bytes, with status {f('E383_status')}. Protected contents participate only as opaque byte checksums. All matches confirm archive integrity within the frozen scope; they do not prove scientific interpretations, historical authenticity, an originally unbound test version or external replication. New editorial artifacts are separately bound and audited without repeating the full archive scan at each minor checkpoint.

## 12. Research decision and limits

Continue with a source-faithful physical reader that preserves faint and detached material, and a separately qualified, tightly declared interpretation family. The current one-major-component policy and fixed native ordered-dictionary setup remain failed/closed. A new physical policy can be motivated by the pixel-fate diagnosis, but must pass known-source correctness and refusal controls before handwritten-word or native use. Strong within-family fit must retain missing-family alternatives, source/key aliases and physical uncertainty.

All earlier refusal misses, the failed stronger detection ceiling and native copying failures remain in this edition. Internal arithmetic and retention audits are not external replication, independent paleography or peer review. No new corpus aggregate, download, source image view, training run or translation is performed by the paper build. Native validation/final material remains closed under original split/exposure logs; development exposure is not fresh confirmation. No decipherment percentage, established language/cipher family, sounds or meanings follows. Novelty, human authorship/responsibility, source redistribution and external review remain unresolved. The paper is internal, unsubmitted and unpublished; no researcher contact or cloud resource is initiated.

## Plain-language explanation

**Question.** Why can a method look successful while still failing to read the manuscript?

**Approach.** We check calculations on examples with known answers, examine what image processing loses, and require several manuscript spellings to share one consistent rule. We preserve failed tests and compare catalogue wording with the available ink images.

**Findings.** Correct calculations can still produce one wrong dictionary answer when the real word is missing. Our fixed simple substitution setup cannot explain all six chosen manuscript spellings. Some image methods lose faint or detached parts of a sign, and some advertised scans omit or blur the inscription needed for a reading check.

**Limitations.** These failures do not identify Voynich's language or rule out every writing system. The dictionaries are limited, the physical units are uncertain, and the guided image checks are not independent readings. We have not deciphered Voynich.

**Next step.** Build and test a reader that keeps uncertain strokes, then test a clearly defined interpretation rule on known answers before applying it to more manuscript passages. Keep alternative explanations and uncertainty visible throughout.
'''
    return text
