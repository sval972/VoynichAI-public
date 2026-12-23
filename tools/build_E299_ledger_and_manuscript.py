from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E299/v1');P=Path('papers/component_cipher_controls/v0.3');reg=load('data/metadata/E299_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists() and not P.exists();O.mkdir(parents=True);P.mkdir(parents=True);rows=[]
for c in reg['claims']:
 obj=load(c['source'])
 for p in c['path']:obj=obj[p]
 if c['operation']=='value':value=obj
 elif c['operation']=='length':value=len(obj)
 elif c['operation']=='count_true':value=sum(r[c['field']] is True for r in obj)
 elif c['operation']=='sum_true':value=sum(obj.values())
 else:raise ValueError(c['operation'])
 assert value==c['expected'];rows.append(dict(**c,value=value,source_sha256=sha(c['source'])))
dump(O/'claims.json',rows)
table='| ID | Exact value | Claim and denominator | Sealed input |\n|---|---:|---|---|\n'+'\n'.join(f'| {r["id"]} | {r["value"]} | {r["description"]} | [{r["source"]}](../../../{r["source"]}) |' for r in rows)+'\n'
(O/'claim_table.md').write_text(table,encoding='utf-8');(P/'claim_table.md').write_text(table,encoding='utf-8');dump(O/'ledger_frozen_before_manuscript.json',dict(claims=len(rows),ledger_sha256=sha(O/'claims.json'),inherited_claims=83,known_outcomes_editorial_not_predictive=True))
v={r['key']:r['value'] for r in rows if 'key' in r}
get=lambda key:v[key]
labels=('BACKGROUND_ONLY','OLD100/TOP1/LATENT','EXPANDED1000/TOP1/LATENT','EXPANDED1000/TOP3/UNIFORM','EXPANDED1000/TOP3/LATENT')
recovery='\n'.join(f'| {label} | {get("E294_"+label+"_ALL_exact")}/{get("E294_"+label+"_ALL_records")} | {get("E294_"+label+"_CHANGED_exact")}/{get("E294_"+label+"_CHANGED_records")} | {get("E294_"+label+"_UNCHANGED_exact")}/{get("E294_"+label+"_UNCHANGED_records")} | {get("E294_"+label+"_common_support_CANONICAL"):.6f} | {get("E294_"+label+"_wrong_ge99pct")} |' for label in labels)
m=f'''# Auditing supplied information, word support and exact inference in manuscript decipherment controls

Internal methods draft v0.3,2026-10-04. Unsubmitted and unpublished. Preserves [v0.1](../v0.1/manuscript.md), [v0.2](../v0.2/manuscript.md) and all83 earlier exact claim bindings. New results are a retrospective synthesis of independently audited development controls, not new scientific predictions. [Exact claim ledger](claim_table.md). No Voynich translation, language, key, sound values or cipher family is established. Novelty, human authorship/responsibility, external replication and source redistribution permissions remain unresolved.

## Abstract

An executable probability model and successful historical expansion recovery establish different facts from unknown-script decipherment. We extend prior controls separating these tasks. When historical writing topology, ordinary letters and source language are supplied, latent-rate recovery reaches{get('E278_ALL_exact')}/{get('E278_ALL_records')}. This differs in source support and supervision from the unknown-spelling controls and is not a matched causal ablation. In a matched fixed-dictionary study, ten-times larger raw training increases exact recovery from{get('E294_OLD100/TOP1/LATENT_ALL_exact')} to{get('E294_EXPANDED1000/TOP1/LATENT_ALL_exact')} of500; retaining several spelling proposals decreases it to{get('E294_EXPANDED1000/TOP3/LATENT_ALL_exact')}. Source omissions preserve infinite full-data predictive loss. A reverse finite-state calculation marginalizes an open stopped source exactly on{get('E295_complete_observations')} artificial observations, but returns no most-probable whole word. Shared intermediate growth preserves all scientific results and rescues{get('E298_rescued_cases')} synthetic resource-limited cases; full operational readiness still fails. These verified methods and retained negatives identify concrete implementation and identification bottlenecks, not manuscript meanings.

## 1. Supplied information and exposure

Decipherment requires a method that predicts readings and meanings of previously unseen manuscript passages. The practice studies vary what is supplied: writing rules, literal identities, marker units, source language, source prior and dictionary. Target original spellings and action paths are withheld from a declared rate fit, but source models can still use editorial expanded training words and known language identity. Known source/alphabet information is substantial supervision absent from Voynich.

Historical page folds reuse one globally exposed development edition. Repeated words, pages and adaptive method selection are not independent empirical confirmation. Native TRAIN/validation/final roles and documentary exclusions remain preserved; no new native or protected aggregate enters this synthesis. Witness agreement is not physical truth. Editorial expansions are control labels, not independent semantic translations. Model posteriors are conditional numbers, not calibrated translation confidence.

The preceding edition preserves native fixed-book grammar failures, physical gap uncertainty, shuffled hidden-key failures, surface-density negatives and context failures. Their83 original bindings remain unchanged in this ledger; this edition does not repair transcriptions or reopen the failed grids. The [historical-name review](../../../reports/LR025_HISTORICAL_JUNIPER_ENTRY_REPORT.md) narrows a documentary access gap while retaining the unverified plant/word link and original-manuscript limitation; no native sound mapping follows.

## 2. Recovery and better likelihood can diverge

Under supplied historical writing topology and a proper open/lexical source mixture, E278 recovers{get('E278_ALL_exact')}/{get('E278_ALL_records')} originals and{get('E278_CHANGED_exact')}/{get('E278_CHANGED_records')} abbreviated forms. This is a known-rule task. Removing supplied spelling meanings creates a different task. E283 length-only latent fitting recovers{get('E283_LATENT')} versus{get('E283_UNIFORM')} uniform originals despite improved fitting likelihood. E286 spelling proposals give{get('E286_TOPRULE_LATENT')} learned versus{get('E286_TOPRULE_UNIFORM')} uniform and{get('E286_BACKGROUND_ONLY')} background-only. Different priors/support/supervision prevent a causal subtraction of E278 from these totals.

E294 supplies a matched sample-size/inventory comparison: same dictionaries/priors, literal/marker identities, wildcard fallback, bound, optimizer, ridge penalty and held-page evaluation. The small raw training selection is an exact prefix of the ten-times larger sample. Every proposed alternative, including annotation mismatches, is retained. Sample growth also changes the relative effect of the unchanged ridge penalty; it is not an isolated corpus-size intervention. All fits precede evaluation queries; complete vectors are hashed before original answers enter assessment.

| E294 condition | Exact all | Exact abbreviated | Exact unchanged | Finite bits/word | Wrong outputs with model posterior≥99% |
|---|---|---|---|---|---|
{recovery}

Finite values use the same421 positive observations. RAW on that subset is{get('E294_BACKGROUND_ONLY_common_support_RAW'):.6f}bits/word. Full canonical loss remains infinite for every condition;{get('E294_BACKGROUND_ONLY_truth_outside_positive_candidates')} true originals are outside positive candidate sets. The finite subset cannot replace the full500 denominator. Higher likelihood does not establish correct expansions or global optimization. E294 passes{get('E294_gates')} of5 registered predictions; its recovery thresholds fail. Larger-sample TOP1 corrects{get('E294_SAMPLE_TOP1_0_to_1')} originals and loses{get('E294_SAMPLE_TOP1_1_to_0')}; expanding that inventory corrects{get('E294_INVENTORY_EXPANDED_0_to_1')} and loses{get('E294_INVENTORY_EXPANDED_1_to_0')}. Close the bounded rate/restart/inventory grid.

E287's sufficient fixed-prior ceilings{get('E287_BACKGROUND_ONLY')}/{get('E287_PROPOSAL_RULES')}/{get('E287_ORACLE_UNION')} for background/proposals/oracle union are loose answer-informed bounds. They are not attainable accuracies, a decoder or evidence that an optimizer can close the gap. The closed dictionary separately excludes true words regardless of rate fitting.

## 3. Exact evidence under an open source

Let pi(w) be a supplied positive-EOS order-two source and q(y|w) the sum of all labelled writing paths. Observation evidence is Z(y)=sum_w pi(w)q(y|w). Each action consumes1..B originals and emits a nonempty unit. Therefore compatible original lengths are at mostB times observed length, without a supplied true length. At each original position the full denominator is one plus M*min(B,remaining)*epsilon plus all available matching-spelling rule weights. Nonmatching emissions still normalize; literal/rule/background collisions remain separate paths.

Build originals right to left. Keep observation suffix consumed, original suffix length, reversed spelling-automaton state and the first up to two original suffix characters. Prepending a character resolves an interior forward source transition or the final EOS transition; final BOS/short-word factors complete the original forward source product. These are reverse extension potentials, not an independently normalized reverse language model. Failure-link rule outputs and complete remaining suffix length determine availability. Every accepted reverse action-block path corresponds to exactly one forward labelled path with the same weight. Sum mass and first-moment numerators when future consequences agree.

E295 independently checks{get('E295_complete_observations')} exact observation vectors against{get('E295_original_probability_path_terms'):,} original terms and{get('E295_labelled_writing_paths'):,} labelled writing paths. It verifies{get('E295_exact_moment_entries'):,} moments,{get('E295_source_boundary_words')} source boundary/tail checks and{get('E295_scientific_fixtures')} scientific fixtures. All{get('E295_supported_score_checks')} supported derivative scores pass their frozen approximate finite-difference tolerance;{get('E295_unsupported_score_cases')} unsupported cases remain unscored. Principal equalities are rational-exact. Independent arithmetic is internal verification, not external replication.

Exact evidence is distinct from the most probable whole word. Replacing sums with maxima finds a best labelled path, which may lose to a word collecting many paths. No word mode is returned. A dictionary/open residual partition, globally certified word search, floating arithmetic and source/unknown-literal learning require separate qualification. Related-method and primary-reading limitations are retained in [LR024](../../../reports/LR024_FINITE_STATE_EVIDENCE_METHODS_REVIEW.md); generic finite-state marginalization is not claimed novel.

## 4. Correctness and operational readiness remain separate

The original exact method completes{get('E296_complete')}/{get('E296_cases')} synthetic dimension cases and hits{get('E296_resource_limited')} resource limits. These are incomplete computations, not zero evidence. E297 merges growth across incoming states only at fixed observation position, initial original-suffix length and growth depth. Linear extension/scaling/first-moment updates distribute over addition; distinct lengths, denominators, path labels and histories are preserved.

All{get('E297_old_new_scientific_records_equal')} saved scientific vectors remain exactly equal under this reorganization, independently checked on{get('E297_original_probability_path_terms'):,} original terms,{get('E297_source_boundary_words')} source boundaries and{get('E297_scientific_fixtures')} fixtures. Measured intermediate growth states fall from{get('E297_old_total_growth_states'):,} to{get('E297_new_total_growth_states'):,}, strictly in{get('E297_strict_growth_savings')} cases. Counter reductions are not general complexity or wall-time guarantees.

Matched E298 retains identical inputs and caps. It completes{get('E298_complete')}/{get('E298_cases')}, rescues{get('E298_rescued_cases')} earlier limits, loses{get('E298_lost_complete_cases')} old completions and passes{get('E298_gates')} of5 gates. Full resource readiness remains failed with{get('E298_resource_limited')} resource-limited cases. Synthetic dimensions and constant source rows are not actual historical cost measurements. Larger-case arithmetic is not independently enumerated in the resource audit; unchanged qualified kernels, full records and tiny references are checked. No broad historical fit is justified by a partial operational improvement.

## 5. Research implications and limitations

The current control loop supports three decisions: stop simple rate/inventory tuning after bounded negative recovery results; separate missing-word support from weight optimization; and measure exact inference resources before changing numerical representation or fitting a historical corpus. A new registered budget or representation must preserve earlier failed gates instead of relabeling them. GPU availability alone does not establish usefulness for sparse rational inference.

Unknown Voynich literal identities, source language, physical glyph units, historical plant-word association and semantics remain unresolved. Proper normalization cannot select sounds from relabeling-symmetric models. A decipherment claim needs frozen mappings predicting independently selected words/passages and independent historical/semantic checks. No percentage deciphered is measurable from these control accuracies. Negative RAW density and wrong high-posterior outputs remain material limits. Full source/provenance/exposure histories, all failed versions and checkpoints stay preserved.

This edition is an internal research artifact. It has no external peer review, established novelty, author/venue decision or publication authorization. Numerical ledger verification checks stated bindings and document contracts, not historical truth. Source and asset rights must be reviewed before any external redistribution.

## Plain-language explanation

**Question.** What have these experiments taught us about reading the manuscript?

**Approach.** Practice on a historical abbreviation system where correct original spellings exist. Remove some supplied information, compare models under fixed conditions and check calculations independently before trusting them.

**Findings.** More data gave only a small recovery improvement, while more possible abbreviation meanings made recovery worse. We built a correct method that can count possibilities beyond a dictionary, and reduced repeated work, but some larger calculations still stop at their limits.

**Limitations.** The practice language and ordinary letters are known. Those facts are not available for Voynich. Correct arithmetic and confident model output do not tell us the manuscript's language or meanings; no decipherment breakthrough is claimed.

**Next step.** Make the dictionary-free calculation practical under a separately registered study, then test recovery honestly. In parallel, strengthen independent physical and historical clues that can constrain actual manuscript readings.
'''
(P/'manuscript.md').write_text(m,encoding='utf-8')
(P/'readiness.md').write_text('# Internal readiness v0.3\n\nLocal, unsubmitted and unpublished. Numerical ledger audit pending; exact claims are retrospective synthesis, not new scientific predictions. No native reading, known language/key/sound mapping, calibrated confidence, established novelty or external replication. Preserve both earlier editions.\n\nExternal use still requires human authorship/responsibility and AI-use disclosure decisions, complete primary prior-art assessment, independent replication, source/asset permissions, historical/formal review and explicit publication authorization. Full resource readiness remains failed. The next research study must be registered separately.\n',encoding='utf-8')
(P/'audit_status.md').write_text('# Audit status\n\nPENDING independent E299 ledger/document verification.\n',encoding='utf-8')
report='reports/E299_INTERNAL_METHODS_V03_REPORT.md'
Path(report).write_text(f'''# E299: preserved internal methods edition v0.3

Created a new [internal manuscript](../papers/component_cipher_controls/v0.3/manuscript.md) and [exact claim table](../papers/component_cipher_controls/v0.3/claim_table.md), preserving earlier editions and83 inherited bindings. Total{len(rows)} bindings, {reg['new_claims']} newly selected. Known outcomes are retrospective editorial synthesis, not new scientific predictions. Independent ledger/document audit is pending. No new corpus analysis or publication.

The edition separates supplied source/rules from unknown-script identification, modest matched recovery gains from likelihood improvement, full infinite loss from finite subsets, exact open-source evidence from whole-word modes, and shared-growth correctness from remaining resource limits. Primary-source access boundaries, uncertainty and all earlier negatives remain.

## Plain-language explanation

**Question.** What could a paper responsibly say about the completed work?

**Approach.** Link every selected number to saved results and explain the information supplied to each practice decoder.

**Findings.** The new draft explains why better scores and correct calculations do not yet yield a manuscript reading, and documents a verified way to count possibilities beyond a dictionary.

**Limitations.** The language and ordinary letters remain supplied in historical controls. The draft is unpublished, lacks external review and does not claim decipherment or novelty.

**Next step.** Independently audit the ledger/documents, then return to a registered practical implementation and identification study.
''',encoding='utf-8')
dump(O/'build_execution.json',dict(status='pass',claims=len(rows),inherited_claims=83,new_claims=reg['new_claims'],ledger_before_manuscript=True,old_editions_unchanged=True,internal_unsubmitted_unpublished=True,no_new_corpus_analysis=True))
print(dict(status='new edition built',claims=len(rows)))
