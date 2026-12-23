from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
D=Path('literature/raw/LR025');m=load('data/metadata/LR025_retention_manifest.json');reg=load('data/metadata/LR025_scope_registration.json');retry=load('data/metadata/LR025_retry_registration.json')
assert sha('data/metadata/LR025_scope_registration.json')==m['scope_registration_sha256'] and sha(reg['scope'])==reg['sha256']
assert sha('data/metadata/LR025_retry_registration.json')==m['retry_registration_sha256']
for p,h in {**m['hashes'],**retry['hashes']}.items():assert sha(p)==h
assert sum(r['queries'] for r in m['requests'])==m['search_queries']==reg['search_query_cap']==4
assert sum(r['retrievals'] for r in m['requests'])==m['retrieval_attempts']==retry['retrieval_attempt_cap']==7
for r in m['requests']:assert json.loads(Path(r['artifact']).read_text(encoding='utf-8'))
download=load(D/'09_pdf_download_request.json');pdf=D/'b31362679_1940_edition.pdf'
assert download['complete'] and download['status']==200 and download['download_number']==m['download_count']==reg['download_cap']==1
assert download['bytes']==pdf.stat().st_size==32373822<=reg['download_bytes_cap']
assert sha(pdf)==download['sha256']=='c5fa7265b01122a896aeb9dc1f1c6eca207781d35b52e4d716f73b8ae83c5c52'
consult=load(D/'consultation_map.json');assert consult['source_sha256']==sha(pdf)
rendered=[r for p in sorted(D.glob('render_manifest_*.json')) for r in load(p)['rendered']]
assert len(rendered)==len(consult['pages'])==m['visual_pages']==8<=reg['visual_page_cap']
assert set(r['pdf_page'] for r in rendered)==set(r['pdf_page'] for r in consult['pages'])=={5,100,306,408,409,410,411,412}
for r in rendered+consult['pages']:assert sha(r['path'])==r['sha256']
assert all(r['visually_consulted'] for r in consult['pages']) and m['original_manuscript_unread'] and m['budget_closed']
assert m['derived_prose_word_upper_bound']<=180 and m['quoted_words_upper_bound']<=25
report=Path('reports/LR025_HISTORICAL_JUNIPER_ENTRY_REPORT.md').read_text(encoding='utf-8')
for phrase in ['## Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','original-manuscript','socket10013','missing-pdftotext','No new model','https://archive.org/details/b31362679']:assert phrase in report,phrase
assert (D/'10_extraction_failure_v1.json').exists() and (D/'07_archive_metadata_request.json').exists()
prior=prior_checks();O=Path('results/LR025/v1');O.mkdir(parents=True,exist_ok=True);assert not (O/'validation.json').exists()
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),retention_hash_checks=len(m['hashes']),queries=4,retrieval_attempts=7,public_pdf_downloads=1,consulted_pages=8,prior_unique_hash_checks=len(prior),manual_prose_and_visual_claims_not_external_replication=True,no_native_model_or_sound_adoption=True))
print(dict(status='PASS',pages=8,retrieval_attempts=7))
