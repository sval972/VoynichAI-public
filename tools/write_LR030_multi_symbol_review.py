from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
R=Path('results/LR030');assert not (R/'review.json').exists()
reg=load('data/metadata/LR030_scope_registration.json');assert sha(reg['scope'])==reg['scope_sha256']
summary='Rozanova and Temerev’s August2026 preprint distinguishes transcription symbols, tokens and separators from linguistic units. It reports recurring multi-symbol structure under alternative segmentation, weak adjacent token-identity information and stronger edge information. The exact preferred scale changes in cross-fitting. Fixed-substitution exclusion is restricted to tested source structures; the calibrated attack leaves several encoding families untested and misses a respaced cipher control. The authors distinguish learned segments from linguistic units. Their gap analyses share image and locator dependencies; the small direct-ink check is weaker than coordinate discrimination and sensitive to estimator choices. These results neither identify a language nor provide a decoder.'
assert len(summary.split())<=180
a=load(R/'acquisition_receipt.json');pages=load(R/'text_pages.json')
mentions=[dict(pdf_page=p['pdf_page'],mentions=sorted(set(re.findall(r'(?<![A-Za-z0-9])f[0-9]{1,3}[rv](?:[0-9])?',p['text'],re.I)))) for p in pages if re.search(r'(?<![A-Za-z0-9])f[0-9]{1,3}[rv]',p['text'],re.I)]
dump(R/'documentary_exposure_review.json',dict(status='documentary_only',exact_folio_regex= r'(?<![A-Za-z0-9])f[0-9]{1,3}[rv](?:[0-9])?',exact_folio_regex_matches=mentions,regex_absence_not_proof_of_no_native_examples=True,all_folio_ancillary_filename_listing_is_metadata_only=True,native_unit_strings_and_aggregate_tables_discovery_exposed_not_fresh_confirmation=True,six_ink_folio_manifest_not_located_or_read=True,no_native_scan_or_protected_local_corpus_opened=True,no_blanket_folio_exclusion_from_metadata=True,future_native_features_require_resolving_relevant_unlocated_examples_and_full_existing_exposure_union=True,past_E330_E340_outcomes_and_eligibility_not_rewritten=True))
matrix=[dict(question='physical glyph identity',use='Require independently checked image correspondence before treating a learned sequence as one physical sign.'),dict(question='lexical segmentation',use='Keep transcription divisions and candidate linguistic boundaries as distinct variables.'),dict(question='language or cipher exclusion',use='Limit rejection to the tested law, source structures, search and calibration; untested families remain open.'),dict(question='discrimination',use='Prefer held-out joint predictions that distinguish plausible generators; shared regularities alone cannot choose a reading.'),dict(question='source/version reproducibility',use='Bind future review to an exact artifact and actual code version before treating a pipeline as replicated.'),dict(question='next estimator',use='A likelihood-based edit estimator can test fitting adequacy, but needs its own conditional-law qualification and fresh controls.')]
dump(R/'review.json',dict(status='bounded_methods_review_complete',title='A Glyph Is Not a Letter, a Token Is Not a Word, a Space Is Not a Space: What the Units of Voynichese Are Not',authors=['Liudmila Rozanova','Alexander Temerev'],version='arxiv2608.17096v1',submitted_UTC='2026-08-17 20:05:12',primary_URL='https://arxiv.org/abs/2608.17096',source_summary=summary,source_summary_words=len(summary.split()),source_summary_budget=180,PDF_sha256=a['sha256'],PDF_bytes=a['bytes'],extracted_pages=33,text_sections_consulted_pdf_pages=list(range(1,9))+list(range(15,32)),page31_scope='reproduction details; bibliography not systematically verified',unreviewed_result_pdf_pages=list(range(9,15)),all_figures_unrendered=True,no_native_pipeline_or_code_executed=True,repository_documentation_only=True,repository_main_not_bound_to_paper_snapshot=True,declared_snapshot='66f8adaadc120f93e8a4c906685ba66a9d3ab847',main_description_title_differs_from_PDF_and_README=True,ancillary_README_web_route_failed_unsupported_text_markdown=True,arxiv_nonexclusive_distribution_license_not_paper_MIT=True,repository_LICENSE_MIT_observed_third_party_data_own_terms=True,HTTP_etag_not_equal_to_acquired_sha256_retained_not_assumed_integrity_proof=True,inference_matrix=matrix,no_language_glyph_sound_taxon_or_semantic_anchor_adopted=True,no_new_native_features_or_protected_text=True,review_not_empirical_replication_or_refutation=True))
report=Path('reports/LR030_MULTI_SYMBOL_UNIT_PREPRINT_REVIEW.md');assert not report.exists()
report.write_text(f'''# LR030: what a learned text unit can establish

The bounded methods review is complete. It supplies no decipherment, verified physical unit or language choice. The results are the authors’ reported results, not a pipeline we have replicated. [Frozen scope](../literature/notes/LR030_multi_symbol_units_preprint_scope.md); [source/version and inference ledger](../results/LR030/review.json).

## Source-derived summary

{summary}

Primary sources: [preprint v1](https://arxiv.org/abs/2608.17096v1), [repository documentation](https://github.com/lrozanova/voynich-units) and [repository license](https://github.com/lrozanova/voynich-units/blob/main/LICENSE).

## Our interpretation and decisions

The appropriate objects remain separate: visible marks, transcription symbols, operational segments, linguistic units and meanings. An estimator can improve a structural score without establishing a sound or word. Convergence across related transcription and image-derived measurements is useful, but shared source or selection dependencies must survive in the evidence description.

| Research question | Constraint on our next work |
|---|---|
| Physical signs | Check image correspondence independently before identifying a statistical segment with a sign. |
| Word boundaries | Keep transcription divisions and candidate linguistic boundaries distinct. |
| Language or cipher exclusion | Name the tested law and calibration; preserve untested families. |
| Competing explanations | Demand predictions that separate plausible generators on previously reserved evidence. |
| Reproduction | Bind code and inputs to an exact source version before claiming replication. |
| Fitting adequacy | Qualify a different likelihood estimator on artificial references and controls before any native use. |

Our sealed component-grammar fit and source/key alias results already show why structural compatibility cannot choose a reading. E340’s fixed causal predictor remains a negative result; this paper does not rescue it. The next methods experiment can investigate whether heuristic fitting conceals a mechanism, but must be a new estimator with its own mathematical qualification, not a parameter sweep on E340.

A limited code-provenance review is also justified before any future empirical comparison. Repository documentation is insufficient to certify its snapshot, code behavior, external image availability or the completeness of the frozen measurement manifest. No published headline changes our physical-unit inventory, language prior or semantic anchors.

## Consultation depth, access and retention

One ordinary public PDF request acquired {a['bytes']:,} bytes, SHA256`{a['sha256']}`. [Preserved PDF](../literature/raw/LR030/Rozanova_Temerev_arxiv2608_17096v1.pdf). All33 pages were text-extracted. Method/context/limitation/appendix sections on PDF1–8 and15–31 were consulted; page31 was consulted for reproduction details. PDF9–14 results, the complete bibliography and all unrendered figures were not systematically reviewed. Extraction is not visual verification.

There were zero queries, five substantive web opens/clicks, zero finds and one download, within the frozen caps. The ancillary README route failed because the web tool could not consume its returned format; no replacement download was made. The repository main description and paper/README titles differ. Its relation to the declared paper snapshot remains unverified. The repository software license was read; it does not license the manuscript or every third-party source. The arXiv license grants nonexclusive distribution to arXiv. HTTP metadata, including an ETag unequal to the acquired file checksum, are retained rather than treated as proof of byte identity.

[Documentary exposure ledger](../results/LR030/documentary_exposure_review.json): ancillary folio filenames are metadata, not native features. Unlocated examples and pooled measurements are documentary discovery, not fresh confirmation. The ink-manifest folios were not located or opened; absence of folio strings in a text regex is not proof of absence of examples. Past eligibility and outcomes are preserved. Future native work must check relevant examples and the complete exposure union. No target images, protected text, installed/executed external code, GPU, Azure, publication or contact were used.

## Plain-language explanation

**Question.** Do recurring groups of signs tell us what the manuscript’s letters or words are?

**Approach.** Read a recent study’s methods and limits, and separate what its tests can establish from a proposed reading.

**Findings.** It does not supply a reading. It reinforces the need to test possible text units instead of assuming their meaning.

**Limitations.** We reviewed text rather than images or an executed analysis. Related measurements can share the same source of uncertainty.

**Next step.** Check source versions before comparison. Separately test a better-defined way of fitting a copying/editing model on controlled examples; successful fitting alone would still not prove the manuscript was copied or decoded.
''',encoding='utf-8')
dump(R/'review_draft_receipt.json',dict(report=report.as_posix(),report_sha256=sha(report),review_sha256=sha(R/'review.json'),source_summary_words=len(summary.split()),pending_independent_retention=True));print(dict(status='reviewed',summary_words=len(summary.split())))
