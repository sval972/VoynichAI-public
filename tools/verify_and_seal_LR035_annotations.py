from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import seal
reg=load('data/metadata/LR035_scope_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
calls=[load('literature/raw/LR035_web_call'+str(i)+'.json') for i in range(1,6)]
counts={k:sum(len(c['args'].get(k,[])) for c in calls) for k in ('search_query','open','click','find')}
assert counts==dict(search_query=2,open=4,click=1,find=4),counts
assert counts['search_query']<=reg['max_search_queries'] and counts['open']+counts['click']<=reg['max_opens'] and counts['find']<=reg['max_finds']
assert all(c['result'] for c in calls) and reg['max_downloads']==0
O=Path('results/LR035'); assert not O.exists(); O.mkdir()
ledger=[dict(url='https://voynich.nu/writing.html',role='researcher-maintained synthesis and proposed language interpretation',source_date='2025-06-13 stated update',dating_measurement=False,linked_to_Sauvaget=True),dict(url='https://stephenbax.net/?p=1226',role='Bax original comparative argument; cited book not independently inspected',source_date='2014-11-04',dating_measurement=False,linked_to_Sauvaget=True,unrelated_injected_links_not_followed=True),dict(url='https://voynichanalysis.wordpress.com/2012/03/25/about-month-names/',role='Sauvaget original spelling analysis; annotation interval explicitly uncertain',source_date='2012-03-25',dating_measurement=False),dict(url='https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.htm',role='legacy institutional cataloguing, not demonstrated month-hand chronology',source_date=None,dating_measurement=False)]
dump(O/'evidence_role_ledger.json',ledger)
dump(O/'readiness_predictions.json',dict(P1='PASS',P2='NOT_READY',not_proof_of_annotation_century=True,no_language_or_lexical_anchor=True,linked_sources_not_independent=True))
dump(O/'documentary_exposure_review.json',dict(native_archive_read=False,new_image_pixels=False,native_feature_design=False,incidental_search_and_page_examples_retained=True,not_used_as_fresh_anchors=True,unselected_image_links_not_rendered=True,E329_eligibility_unchanged=True,not_zero_incidental_content_guarantee=True))
report='reports/LR035_CALENDAR_ANNOTATION_ROLE_REPORT.md'; text=Path(report).read_text(encoding='utf-8')
summary=text.split('## New source findings (bounded)')[1].split('## Evidence roles and decision')[0]; assert len(summary.split())<=reg['max_source_summary_words'],len(summary.split())
assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks(); dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),call_counts=counts,source_summary_words=len(summary.split()),direct_quotation_words=0,not_independent_historical_verification=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True))
extras=['literature/notes/LR035_calendar_annotation_roles_scope.md']+[f'literature/raw/LR035_web_call{i}.json' for i in range(1,6)]
note='LR035 bounded annotation-role review:P1PASS/P2NOT_READY; researcher sources distinguish ordinary-script calendar additions but supply no checked same-stage native crib. Linked sources not independent dating; chronology/language unresolved.2queries/5opensclicks/4finds/0downloads/0pixels retained; incidental documentary examples not features, E350 failed prediction and E329eligibility unchanged.'
print(dict(status='sealed',paths=seal('LR035',report,note,extras,'Documentary annotation roles, no new pixels or native lexical anchor')))
