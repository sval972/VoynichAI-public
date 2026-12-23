from pathlib import Path
import sys,re,ast,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
R=Path('results/LR031');assert not (R/'review.json').exists();scope=load('data/metadata/LR031_scope_registration.json');assert sha(scope['scope'])==scope['scope_sha256'];a=load(R/'code_acquisition_receipts.json');identity=load(R/'repository_identity_v2.json');tree=load('literature/raw/LR031/main_git_tree_v2.json');nodes={x['path']:x for x in tree['tree']}
summary='The quoted repository commit resolves, but nine selected modern analysis paths return404 there; its README describes an earlier layout and acknowledges reconstructed boundary code. Seven selected analysis files are available at a distinct immutable current commit. Static reading shows that finite shuffle means enter corrected point estimates, so the current README’s blanket quick-flag assurance is not general. The BPE driver learns rules outside an omitted quire before applying them there. Ink measurement uses locator geometry; its default blind manifest, key, QC and raw-measurement filenames are absent from the complete current tree. Archived measurement tables are listed separately. No pipeline, images, tables or calibration code was executed or empirically validated.'
assert len(summary.split())<=180
files=[];mentions=[];static=[]
for receipt in a['requests']:
 if not receipt['code_document_acquired']:continue
 p=Path(receipt['path']);body=p.read_bytes();text=body.decode('utf-8');f=dict(repository_path=receipt['repository_path'],commit=receipt['commit'],local_path=p.as_posix(),sha256=sha(p),bytes=len(body),consultation='selected methods/definitions only; not comprehensive line-by-line audit' if p.suffix=='.py' else 'license or README text reviewed',same_as_quoted_version=receipt['commit']==identity['quoted_snapshot_resolved'])
 if receipt['commit']==identity['main_commit']:
  blob=hashlib.sha1(f'blob {len(body)}\0'.encode()+body).hexdigest();assert blob==nodes[receipt['repository_path']]['sha'];f['Git_blob_SHA1_verified_against_bound_main_tree']=blob
 if p.suffix=='.py':ast.parse(text);static.append(p.as_posix())
 files.append(f);hits=sorted(set(re.findall(r'(?<![A-Za-z0-9])f[0-9]{1,3}[rv](?:[0-9])?',text,re.I)))
 if hits:mentions.append(dict(path=p.as_posix(),folio_strings=hits,classification='README image filename metadata, image not opened'))
missing=[name for name in ('sample_manifest_blind.csv','sample_key.csv','qc_decisions_blind.csv','measurements_blind.csv') if not any(Path(p).name==name for p in nodes)];assert len(missing)==4
evidence=[dict(claim='quick flags not generally point-estimate invariant',repository_path='analysis/reproduce_scale_transition.py',lines=[178,190,195,196,203],type='static algebra/dependency observation, no magnitude measured'),dict(claim='edge-order correction depends on finite shuffle mean',repository_path='analysis/reproduce_edge_order.py',lines=[398,413,414,428],type='static dependency observation'),dict(claim='crossfit segmentation learns only on other quires',repository_path='analysis/reproduce_unit_scale.py',lines=[163,169,172,175],type='static source reading, not executed split audit'),dict(claim='ink uses boxes to locate pixel search',repository_path='analysis/direct_pixel/measure_direct_pixels.py',lines=[34,44,46,59,86,98],type='static locator/input dependency'),dict(claim='label/QC merge required for ink statistics',repository_path='analysis/direct_pixel/analyze_direct_morphometry.py',lines=[39,40,41,44,45,46],type='static input dependency')]
dump(R/'documentary_exposure_review.json',dict(status='static_documentary_only',folio_regex_mentions=mentions,regex_absence_not_proof_of_no_examples=True,all_tree_filenames_metadata_only=True,unclassified_initial_cap_prefix_not_parsed_printed_or_retained=True,quoted_response_only_README_patch_metadata_classified_patch_body_not_consulted=True,no_native_dataset_table_image_or_protected_text_consulted=True,no_new_feature_key_or_anchor=True,unlocated_ink_folios_not_resolved=True,past_eligibility_and_outcomes_not_rewritten=True))
dump(R/'review.json',dict(status='bounded_code_review_with_documented_retention_failure',source_summary=summary,source_summary_words=len(summary.split()),source_summary_budget=180,identity=identity,files=files,static_AST_parse_count=len(static),source_evidence=evidence,ordinary_requests=24,code_documents_acquired=10,retained_body_bytes=a['retained_body_bytes_total'],web_queries_opens_finds=0,quoted_selected_code_paths_404=9,main_files_not_quoted_pipeline_replication=True,missing_default_manifest_basenames=missing,complete_main_tree_not_entire_arxiv_ancillary_inventory=True,calibration_source_not_acquired_due_closed_request_budget=True,no_external_code_or_native_pipeline_executed=True,no_native_language_unit_or_semantic_adoption=True,original_main_metadata_cap_failure_prefix_not_retained_no_checksum_invented=True,original_failure_and_amendments_preserved=True,no_empirical_refutation=True))
report=Path('reports/LR031_CODE_PROVENANCE_METHOD_REVIEW.md');assert not report.exists();report.write_text(f'''# LR031: code provenance and reproducibility limits

The bounded static review is complete, with a documented initial retention failure. It does not replicate or refute the preprint’s numerical results. [Original scope](../literature/notes/LR031_code_only_preprint_provenance_scope.md); [preserved route amendment](../literature/notes/LR031_metadata_route_amendment_v2.md); [version/source ledger](../results/LR031/review.json).

## Source-derived summary

{summary}

Sources: [quoted README](https://github.com/lrozanova/voynich-units/blob/66f8adaadc120f93e8a4c906685ba66a9d3ab847/README.md), [bound current README](https://github.com/lrozanova/voynich-units/blob/956a7c4fc39981f4d116fa3f4edfccce6d065571/README.md), [scale-transition driver](https://github.com/lrozanova/voynich-units/blob/956a7c4fc39981f4d116fa3f4edfccce6d065571/analysis/reproduce_scale_transition.py), [ink measurement source](https://github.com/lrozanova/voynich-units/blob/956a7c4fc39981f4d116fa3f4edfccce6d065571/analysis/direct_pixel/measure_direct_pixels.py). Exact local files, line locators and hashes are in the ledger.

## Our implications

Use a code version together with its actual inputs and settings, rather than a repository name as a reproduction certificate. A current script cannot automatically stand in for an earlier declared release. Missing selected paths are not proof that every equivalent algorithm was absent: older layouts and unavailable ancillary sources remain possible. The complete current tree is not an inventory of every arXiv ancillary file.

Finite simulation settings belong to the estimator definition when simulated averages enter the reported statistic. Faster settings may be useful for diagnostics, but a diagnostic should not be called an unchanged result without checking what changed. This source dependency supplies no measured error size, sign reversal or empirical contradiction.

Independent acquisition, independent interpretation and independent numerical processing are different kinds of evidence. Rebuilding a figure from supplied measurement tables can check presentation; it cannot reproduce target selection, blind QC or the original ink measurement. Physical-unit claims still require independently inspectable correspondence. Existing gap and paleography uncertainty remains unresolved.

No language, sign equivalence, sound or semantic anchor is adopted. E344 was frozen before this reading and is unchanged. E330/E340 and every previous negative result remain intact. Any future native trial must preserve the exposure union and explicitly classify reused discovery evidence.

## Access and retention

Twenty-four ordinary requests close this scope: five metadata attempts under the preserved amendment and nineteen code/documentation attempts. Ten complete documents are retained, including seven Python sources; eight current-commit documents match Git blob identifiers in the bound tree. AST parsing is static inspection, not execution. No new web queries, web opens or finds were made. The total retained response body is229,090bytes. Nine selected quoted-version code paths returned404; seven explicit current-version alternatives were acquired before the request cap. Calibration drivers were not acquired after that cap.

The first general commit response exceeded the512KiB read cap. The original worker failed that response before decoding and did not preserve its received prefix; no checksum, contents or identity is invented. This is a documented retention defect. That endpoint can contain file patches, so subsequent metadata requests used dedicated Git endpoints without diffs. The quoted response’s only listed patch is README; its patch body was not consulted. All retained responses, normal HTTP failures and amendments remain. No TLS/access bypass occurred. The defect is not a physical disk fault.

[Exposure ledger](../results/LR031/documentary_exposure_review.json): tree filenames and a README image filename are metadata. Images and measurement tables were not opened. The unknown initial prefix was neither parsed nor used for native features. Unlocated ink examples are not fresh anchors. Seven source files were checked for selected definitions and dependencies, not comprehensively audited. No external code execution, corpus installation, GPU, Azure, publication, researcher contact or reset.

## Plain-language explanation

**Question.** Can we trace the recent paper’s methods to a usable, clearly versioned code package?

**Approach.** Inspect a small frozen set of public documentation and code, while keeping old and current versions separate.

**Findings.** Some reproducibility links need clarification. A faster simulation setting can change a corrected estimate, and the raw ink rerun needs inputs not located in the current tree.

**Limitations.** We did not run the study, read its data tables or inspect the scans. These limits do not show that its scientific results are wrong. One initial response prefix was not retained.

**Next step.** Use explicit versions/settings in comparisons. Keep physical claims qualified; complete the separately registered fresh control experiment before choosing a new native estimator.
''',encoding='utf-8');dump(R/'review_draft_receipt.json',dict(report=report.as_posix(),report_sha256=sha(report),source_summary_words=len(summary.split()),pending_retention_audit=True,documented_initial_retention_defect=True));print(dict(status='reviewed',summary_words=len(summary.split()),documents=len(files)))
