from pathlib import Path
import sys,json,hashlib,re,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import prior_checks
T=time.perf_counter();root=Path.cwd();R=root/'results/LR029'
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def digest(p):
 with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/LR029_retention_registration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert digest(p)==h,p
scope=read('data/metadata/LR029_scope_registration.json');assert digest(scope['scope'])==scope['scope_sha256'];calls=[read(f'literature/raw/LR029_web_call{i}.json') for i in range(1,6)]
queries=sum(len(c['arguments'].get('search_query',[])) for c in calls);opens=sum(len(c['arguments'].get('open',[]))+len(c['arguments'].get('click',[])) for c in calls);finds=sum(len(c['arguments'].get('find',[])) for c in calls);assert (queries,opens,finds)==(4,9,2) and queries<=scope['maximum_queries'] and opens<=scope['maximum_opens'] and finds<=scope['maximum_finds'];assert all(c['result'] for c in calls)
for version,rc in ((1,1),(2,0)):
 g=read(f'logs/storage_resume_2026_10_03/LR029_correspondence_documents_v{version}_guard.json');assert g['worker_returncode']==rc and not g['storage_events'] and not g['stop_reason']
assert "ModuleNotFoundError: No module named 'requests'" in (root/'logs/storage_resume_2026_10_03/LR029_correspondence_documents_v1.log').read_text(encoding='utf-8')
a=read('results/LR029/source_acquisition_receipts.json');assert a['attempted_requests']==2 and a['earlier_v1_failed_before_HTTP_no_request_budget_spent'];good,bad=a['receipts'];assert good['status_code']==200 and good['public_document_acquired'] and good['bytes']==112578 and digest(good['path'])==good['sha256'] and good['sha256']=='0c8f7c333af1e88355b1ff73853f298b869be608f77e239cd8c02cf9975742ea';assert not bad['public_document_acquired'] and 'CERTIFICATE_VERIFY_FAILED' in bad['error'] and bad['TLS_verification'] and bad['no_auth_or_bypass']
from pypdf import PdfReader
pdf=PdfReader(root/good['path']);pages=[dict(page=i+1,text=p.extract_text()) for i,p in enumerate(pdf.pages)];assert len(pages)==6 and pages==read('results/LR029/Yale_finding_aid_text_pages.json');assert 'Compiled by Mary Caldera from catalog description by Barbara Shailor' in pages[0]['text'] and '2023 June' in pages[0]['text'] and 'December 6th, 2025' in pages[0]['text'];assert 'retulit mihi' in pages[4]['text'] and 'ego judicium meum hic suspendo' in pages[4]['text'] and '1666 [or 1665?]' in pages[4]['text']
review=read('results/LR029/review.json');assert len(review['source_summary'].split())==review['source_summary_words']<=180;assert review['original_handwriting_not_inspected'] and review['full_Baresch_letter_not_read'] and review['date_conflicts_preserved'] and review['no_language_author_taxon_or_semantic_anchor_adopted'] and review['no_new_native_features_or_protected_text'];assert len(review['attribution_matrix'])==5
report=root/'reports/LR029_PRIMARY_CORRESPONDENCE_CONSTRAINTS_REPORT.md';text=report.read_text(encoding='utf-8');assert review['source_summary'] in text
for marker in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','not an independent witness','Original handwriting','verification remained enabled','No access bypass','not certify historical judgments'):assert marker in text,marker
links=0
for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
 if target.startswith(('https://','http://')):continue
 p=(report.parent/target).resolve();assert p.is_relative_to(root) and p.exists();links+=1
prior=prior_checks();out=dict(status='pass',queries=queries,opens=opens,finds=finds,ordinary_download_attempts=2,documents_acquired=1,PDF_bytes=112578,PDF_pages=6,source_summary_words=review['source_summary_words'],source_summary_word_budget=180,local_link_checks=links,shared_pypdf_roundtrip_not_independent_original_reading=True,failed_import_before_HTTP_and_TLS_routes_preserved=True,no_original_handwriting_or_historical_replication=True,no_native_feature_or_semantic_anchor_adoption=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-T);(R/'retention_validation.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(dict(status='pass',queries=queries,opens=opens,originals_verified=False))
