from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/LR036_scope_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
calls=[load(f'literature/raw/LR036_web_call{i}.json') for i in range(1,7)]
counts={k:sum(len(c['args'].get(k,[])) for c in calls) for k in ('search_query','open','click','find')}; assert counts==dict(search_query=2,open=4,click=2,find=0),counts
check_guard('LR036_neal_page_request_v1'); check_guard('LR036_bax_page_request_v1')
requests=[load(f'literature/raw/LR036/ordinary_request{i}.json') for i in (1,2)]
assert requests[0]['no_body_received'] and requests[0]['remote_failure_type']=='URLError' and 'CERTIFICATE_VERIFY_FAILED' in requests[0]['remote_failure']
assert requests[1]['status']==403 and not requests[1]['successful_HTML_candidate'] and requests[1]['TLS_verification_succeeded']
assert requests[1]['bytes']==1355 and sha(requests[1]['path'])==requests[1]['sha256']
assert all(r['no_retry'] and r['scope_sha256']==sha('data/metadata/LR036_scope_registration.json') for r in requests)
O=Path('results/LR036'); assert not O.exists(); O.mkdir()
dump(O/'readiness_predictions.json',dict(P1='NOT_READY',P2='NOT_READY',complete_alphabet_acquired=False,physical_unit_correspondence=False,not_refutation_of_historical_cipher=True))
dump(O/'documentary_exposure_review.json',dict(native_archive_read=False,new_native_pixels=False,incidental_indexed_native_snippets_not_used=True,no_new_feature_or_pristine_confirmation=True,not_zero_incidental_exposure_guarantee=True))
report='reports/LR036_HISTORICAL_CIPHER_ALPHABET_ACCESS_REPORT.md'; text=Path(report).read_text(encoding='utf-8'); summary=text.split('## New source findings (bounded)')[1].split('## Exact access record and limits')[0]
assert len(summary.split())<=reg['max_source_summary_words'] and all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks(); dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),counts=counts,ordinary_requests=2,error_body_bytes=1355,source_summary_words=len(summary.split()),direct_quotation_words=0,all_access_failures_preserved=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,certificate_failure_not_verified_success=True))
extras=['literature/notes/LR036_historical_cipher_alphabet_scope.md']+[f'literature/raw/LR036_web_call{i}.json' for i in range(1,7)]+[p.as_posix() for p in Path('literature/raw/LR036').rglob('*') if p.is_file()]
note='LR036 explicit historical alphabet access:P1NOT_READY/P2NOT_READY; references located but no complete checked key or glyph correspondence.2queries/6opensclicks/2ordinary requests:currentcertfailure(no body)/Bax403body1355bytes/legacy404s retained. No TLS bypass/new pixels/PDF/nativefeatures, guardsclean. Next distinct institutional identification of original Omont publication; E348/E353 unknowns unchanged.'
print(dict(status='sealed',paths=seal('LR036',report,note,extras,'Bounded explicit historical alphabet access; all broken/certificate/403 routes retained')))
