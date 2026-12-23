from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text())
a=read('results/LR143/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_BANDINI_HOLDING_RECORDS' and a['checked_bindings']==41 and a['managed_calls']==1 and a['queries']==3 and a['holding_opens']==a['candidate_headers']==a['anchors']==0
assert a['gates']['P1']==a['gates']['P2']=='NOT_READY'
sel=read('literature/notes/LR143/candidate_decisions.json');assert sel['status']=='KNOWN_COMBINED_NO_RESULTS' and sel['candidates']==sel['selected']==[] and not sel['per_query_zero_counts_inferred']
assert not list((R/'literature/notes/LR143').glob('*_holding_*'))
g=read('logs/storage_resume_2026_10_03/LR143_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
x=dict(managed_calls=1,search_queries=3,holding_opens=0,candidate_headers=0,source_role='Combined search notice DEVELOPMENT only',no_per_query_counts=True,catalogue_body_read=False,full_volume_read=False,original_manuscript_body_or_images=False,ordinary_GETs=0,API_queries=0,clicks=0,finds=0,scrolls=0,downloads=0,browser_or_scripts=0,protected_body_reads=0,new_native_images=0,source_absence_claim=False,marker55_role='UNVERIFIED',old_routes_closed=True,same_agent_not_external_human=True)
with (R/'data/metadata/LR143_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
b={}
for name in ['preregistration','code_freeze']:b.update(read(f'data/metadata/LR143_{name}.json')['bindings'])
b.update(read('results/LR143/v1/evidence_freeze.json')['bindings'])
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR143').rglob('*') if p.is_file()]
note='LR143 CLOSED:one managed search/3fixed queries yields recognized combined noresults notice67chars; zero complete headers/selections/holdingopens. P1/P2NOT_READY/no volume or folio admitted, not source absence/per-queryzero counts.41-binding independent recordaudit PASS/guards clean/0holdinganchors because noopens. Raw managed return not originwire preserved. Old routes closed/marker{{55}} UNVERIFIED/fullencoderNOT_READY. Next separately register bounded direct digitizer metadata channel, terms/gates fixed before request; no manuscript images/body.'
print(seal('LR143','reports/LR143_BANDINI_CATALOGUE_HOLDING_LOOKUP_REPORT.md',note,paths,'Combined managed search negative only, no primary holding or catalogue body read',b))
