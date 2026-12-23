from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/LR037_scope_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
calls=[load(f'literature/raw/LR037_web_call{i}.json') for i in range(1,8)]
counts={k:sum(len(c['args'].get(k,[])) for c in calls) for k in ('search_query','open','click','find')}
assert counts==dict(search_query=3,open=7,click=1,find=0),counts
for tag in ('LR037_persee_article_html_v1','LR037_persee_page254_html_v1'):check_guard(tag)
requests=[load(f'literature/raw/LR037/ordinary_request{i}.json') for i in (1,2)]
for r in requests:
    assert r['status']==200 and r['TLS_verification_enabled'] and r['TLS_verification_succeeded'] and r['no_retry']
    assert r['scope_sha256']==sha('data/metadata/LR037_scope_registration.json') and sha(r['path'])==r['sha256'] and r['entire_returned_body_within_cap']
assert [r['bytes'] for r in requests]==[79593,82298]
for path in ('html_extraction_receipt.json','page254_html_extraction_receipt.json'):
    r=load('literature/raw/LR037/'+path)
    assert sha(r['source_path'])==r['source_sha256'] and sha(r['extracted_path'])==r['extracted_sha256']
meta=load('literature/raw/LR037/html_extraction_receipt.json')['metadata']
expected=dict(citation_author='Omont, Henri',citation_year='1897',citation_volume='58',citation_firstpage='253',citation_lastpage='258',citation_doi='10.3406/bec.1897.447898')
assert all(meta[k]==v for k,v in expected.items())
txt=Path('literature/raw/LR037/persee_page254_html_text.txt').read_text(encoding='utf-8')
assert '[Alphabet cryptographique.]' in txt and 'au-dessous des mots' in txt and 'masques' in txt
O=Path('results/LR037');assert not O.exists();O.mkdir()
dump(O/'readiness_predictions.json',dict(P1='PASS',P2='NOT_READY',P3='PASS',publication_identity=expected,complete_key_actually_inspected=False,partial_prose_constraint=True,Paris_not_Munich=True,no_Voynich_mapping=True))
dump(O/'documentary_exposure_review.json',dict(new_Voynich_pixels=0,original_manuscript_pixels=0,article_visual_pages=0,web_icon_not_article_figure=True,no_protected_corpus_parse=True,incidental_search_content_not_features=True,not_zero_incidental_exposure_guarantee=True))
report='reports/LR037_OMONT_ORIGINAL_PUBLICATION_ACCESS_REPORT.md';t=Path(report).read_text(encoding='utf-8');summary=t.split('## New source findings (bounded)')[1].split('## Exact access record and limits')[0]
assert len(summary.split())<=reg['max_source_summary_words'],len(summary.split())
assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),counts=counts,ordinary_requests=2,raw_bytes=sum(r['bytes'] for r in requests),source_summary_words=len(summary.split()),direct_quotation_words=0,all_access_limits_closed=True,masked_figure_not_bypassed=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,OCR_not_pixel_or_independent_decoding=True))
extras=['literature/notes/LR037_Omont_original_publication_scope.md']+[f'literature/raw/LR037_web_call{i}.json' for i in range(1,8)]+[p.as_posix() for p in Path('literature/raw/LR037').rglob('*') if p.is_file()]
note='LR037 institutional Omont identity verified:P1PASS/P2NOT_READY/P3PASS. Paris1897article text describes circle-line letters and below-word abbreviation bars; complete masked alphabet uninspected, no unverified Munich/native transfer.3queries/8opensclicks/2ordinary200HTML requests/161,891rawbytes/0articlepixels retained; extraction software failures documented, guards clean. Keep E348 physical-unit uncertainty; next bounded historical abbreviation/partition check.'
print(dict(status='sealed',paths=seal('LR037',report,note,extras,'Original institutional Omont identity and partial prose constraints, unavailable complete alphabet retained')))
