from pathlib import Path
import sys,json,hashlib,ast,re,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import prior_checks
T=time.perf_counter();root=Path.cwd();R=root/'results/LR031'
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def digest(p):
 with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/LR031_retention_registration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert digest(p)==h,p
scope=read('data/metadata/LR031_scope_registration.json');amend=read('data/metadata/LR031_metadata_amendment_v2.json');assert digest(scope['scope'])==scope['scope_sha256'] and digest(amend['scope'])==amend['scope_sha256']
one=read('results/LR031/metadata_request_receipts.json');two=read('results/LR031/metadata_request_receipts_v2.json');code=read('results/LR031/code_acquisition_receipts.json');assert one['ordinary_requests']==2 and two['ordinary_requests_total']==5 and len(code['requests'])==19 and code['ordinary_requests_total']==24<=scope['maximum_ordinary_requests'];assert 5<=amend['maximum_metadata_attempts_total']
first=one['requests'][0];assert first['error_type']=='AssertionError' and 'path' not in first and 'sha256' not in first;assert 'commits/main' in first['requested_url'];assert all(r['metadata_endpoint_without_patches'] for r in two['requests'])
all_requests=one['requests']+two['requests']+code['requests'];retained=0
for r in all_requests:
 if 'path' not in r:continue
 p=root/r['path'];assert p.stat().st_size==r['bytes']<=scope['maximum_file_bytes']+1 and digest(r['path'])==r['sha256'];retained+=r['bytes']
assert retained==code['retained_body_bytes_total']==229090<=scope['maximum_total_body_bytes'];success=[r for r in code['requests'] if r['code_document_acquired']];assert len(success)==code['code_documents_acquired']==10<=scope['maximum_raw_code_documents'];assert sum(r.get('status')==404 for r in code['requests'])==9
identity=read('results/LR031/repository_identity_v2.json');tree=read('literature/raw/LR031/main_git_tree_v2.json');assert not tree['truncated'];nodes={r['path']:r for r in tree['tree']};assert read('literature/raw/LR031/main_git_ref_v2.json')['object']['sha']==identity['main_commit']==read('literature/raw/LR031/main_git_commit_v2.json')['sha'];assert tree['sha']==identity['main_tree']==read('literature/raw/LR031/main_git_commit_v2.json')['tree']['sha'];assert read('literature/raw/LR031/quoted_snapshot_metadata.json')['sha']==identity['quoted_snapshot_resolved']=='66f8adaadc120f93e8a4c906685ba66a9d3ab847'
blob_checks=AST_checks=0;contents={}
for r in success:
 body=(root/r['path']).read_bytes();contents[r['repository_path']]=body.decode('utf-8')
 if r['commit']==identity['main_commit']:assert hashlib.sha1(f'blob {len(body)}\0'.encode()+body).hexdigest()==nodes[r['repository_path']]['sha'];blob_checks+=1
 if r['repository_path'].endswith('.py'):ast.parse(body.decode('utf-8'));AST_checks+=1
assert (blob_checks,AST_checks)==(8,7)
classification=read('results/LR031/quoted_response_classification.json');assert classification['file_paths_only']==['README.md'] and classification['patch_bodies_not_consulted_or_printed'];assert 'MIT License' in contents['LICENSE']
review=read('results/LR031/review.json');assert len(review['source_summary'].split())==review['source_summary_words']==109<=scope['source_summary_word_budget'];assert review['original_main_metadata_cap_failure_prefix_not_retained_no_checksum_invented'] and review['main_files_not_quoted_pipeline_replication'] and review['calibration_source_not_acquired_due_closed_request_budget'] and review['no_external_code_or_native_pipeline_executed'] and review['no_empirical_refutation']
for name in review['missing_default_manifest_basenames']:assert not any(Path(p).name==name for p in nodes)
for path,marker in (('analysis/reproduce_scale_transition.py','excess = observed - null_mean'),('analysis/reproduce_edge_order.py','excess = obs - mean_null'),('analysis/reproduce_unit_scale.py','rules = learn_bpe_rules(training'),('analysis/direct_pixel/measure_direct_pixels.py',"default='sample_manifest_blind.csv'"),('analysis/direct_pixel/analyze_direct_morphometry.py',"default='qc_decisions_blind.csv'")):assert marker in contents[path]
for evidence in review['source_evidence']:
 lines=contents[evidence['repository_path']].splitlines();assert all(1<=i<=len(lines) for i in evidence['lines'])
report=root/'reports/LR031_CODE_PROVENANCE_METHOD_REVIEW.md';text=report.read_text(encoding='utf-8');assert review['source_summary'] in text
for marker in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','documented retention defect','not an inventory of every arXiv ancillary file','no checksum, contents or identity is invented','E344 was frozen before this reading','No external code execution'):assert marker in text,marker
links=0
for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
 if target.startswith(('http://','https://')):continue
 p=(report.parent/target).resolve();assert p.is_relative_to(root) and p.exists();links+=1
for tag in ('LR031_repository_metadata_v1','LR031_safe_git_metadata_v2','LR031_selected_code_v1'):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
prior=prior_checks();LR_bindings=0
for manifest in sorted((root/'results').glob('LR*/report_artifact_manifest.json')):
 for p,h in read(manifest.relative_to(root).as_posix())['hashes'].items():assert digest(p)==h,p;LR_bindings+=1
out=dict(status='retained_artifacts_audit_pass_with_documented_initial_retention_failure',ordinary_requests=24,code_documents=10,retained_body_bytes=retained,main_Git_blob_checks=blob_checks,static_AST_parses=AST_checks,source_summary_words=109,local_link_checks=links,original_prefix_loss_not_repaired_or_certified=True,no_empirical_source_result_or_native_replication=True,prior_unique_E_hash_checks=len(prior),prior_LR_manifest_bindings_checked=LR_bindings,seconds=time.perf_counter()-T);(R/'retention_validation.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(dict(status=out['status'],requests=24,documents=10))
