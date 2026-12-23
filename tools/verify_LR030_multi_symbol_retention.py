from pathlib import Path
import sys,json,hashlib,re,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import prior_checks
T=time.perf_counter();root=Path.cwd();R=root/'results/LR030'
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def digest(p):
 with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/LR030_retention_registration.json')
for p,h in {**reg['code'],**reg['inputs']}.items():assert digest(p)==h,p
scope=read('data/metadata/LR030_scope_registration.json');assert digest(scope['scope'])==scope['scope_sha256']
calls=[read(f'literature/raw/LR030_web_call{i}.json') for i in range(1,5)]
q=sum(len(c['arguments'].get('search_query',[])) for c in calls);o=sum(len(c['arguments'].get('open',[]))+len(c['arguments'].get('click',[])) for c in calls);f=sum(len(c['arguments'].get('find',[])) for c in calls)
assert (q,o,f)==(0,5,0) and q<=scope['maximum_queries'] and o<=scope['maximum_opens'] and f<=scope['maximum_finds'];assert all(c['result'] for c in calls)
g=read('logs/storage_resume_2026_10_03/LR030_primary_preprint_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
a=read('results/LR030/acquisition_receipt.json');assert a['status']==200 and a['ordinary_public_TLS_verified'] and a['no_access_bypass'];assert a['bytes']==1411566 and (root/a['path']).stat().st_size==a['bytes'] and digest(a['path'])==a['sha256']=='8743a90036a624787117d3d97654c2d6730e273902bc5033a402127644378d4d';assert a['bytes']<=scope['maximum_document_bytes'] and a['seconds']<=scope['maximum_download_seconds'];assert a['sha256'] not in a['headers']['etag']
from pypdf import PdfReader
pdf=PdfReader(root/a['path']);pages=[dict(pdf_page=i+1,text=p.extract_text()) for i,p in enumerate(pdf.pages)];assert len(pages)==33 and pages==read('results/LR030/text_pages.json')
for page,marker in ((2,'Rejection as a default'),(16,'not a privileged universal'),(17,'Null insertion was not'),(21,'not a linguistic oracle'),(27,'eight restarts')):
 assert marker in pages[page-1]['text'],(page,marker)
v=read('results/LR030/review.json');assert len(v['source_summary'].split())==v['source_summary_words']<=scope['source_summary_word_budget'];assert v['all_figures_unrendered'] and v['no_native_pipeline_or_code_executed'] and v['repository_documentation_only'] and v['repository_main_not_bound_to_paper_snapshot'] and v['no_language_glyph_sound_taxon_or_semantic_anchor_adopted'] and v['no_new_native_features_or_protected_text'] and v['review_not_empirical_replication_or_refutation'];assert len(v['inference_matrix'])==6
e=read('results/LR030/documentary_exposure_review.json');matches=[dict(pdf_page=p['pdf_page'],mentions=sorted(set(re.findall(e['exact_folio_regex'],p['text'],re.I)))) for p in pages if re.search(e['exact_folio_regex'],p['text'],re.I)];assert matches==e['exact_folio_regex_matches'];assert e['six_ink_folio_manifest_not_located_or_read'] and e['no_blanket_folio_exclusion_from_metadata'] and e['past_E330_E340_outcomes_and_eligibility_not_rewritten']
report=root/'reports/LR030_MULTI_SYMBOL_UNIT_PREPRINT_REVIEW.md';txt=report.read_text(encoding='utf-8');assert v['source_summary'] in txt
for m in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','E340’s fixed causal predictor remains a negative result','all unrendered figures','not a pipeline we have replicated','ETag unequal','complete exposure union'):assert m in txt,m
links=0
for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',txt):
 if target.startswith(('https://','http://')):continue
 p=(report.parent/target).resolve();assert p.is_relative_to(root) and p.exists();links+=1
prior=prior_checks();out=dict(status='pass',queries=q,opens=o,finds=f,ordinary_downloads=1,PDF_bytes=a['bytes'],PDF_pages=33,source_summary_words=v['source_summary_words'],local_link_checks=links,shared_pypdf_roundtrip_not_independent_visual_or_empirical_check=True,exposure_not_native_feature_or_semantic_anchor_adoption=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-T);(R/'retention_validation.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(dict(status='pass',queries=q,opens=o,empirical_replication=False))
