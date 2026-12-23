from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
B='results/E820/v1';a=read(B+'/independent_audit.json')
assert (a['P0'],a['P1'],a['P2'],a['checked_bindings'])==('PASS_SCOPED_PROVENANCE','FIVE_PLACE_RECORDS_LOCATED','PARTIAL',627)
for p,h in a['bindings'].items():assert sha(p)==h,p
s=read(B+'/final_supervisor.json');l=read(B+'/final_child_launch.json');g=read('logs/storage_resume_2026_10_03/OP_E820_final_v1_guard.json')
assert s['child_ended'] and not s['timeout'] and s['returncode']==0 and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==g['worker_pid']
assert l['utc']<=a['utc']<=s['utc']<=g['finished_utc'] and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for k in ['stdout','stderr']:assert sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
obs=[read(B+f'/observations/{i:02}_observation.json') for i in range(9,20)]
assert [o['view_status'] for o in obs]==['COMPLETE']*10+['TRUNCATED']
assert obs[-1]['visible_literals']==[] and not (R/B/'observations/20_view_intent.json').exists()
x=dict(source_path=a['source_path'],source_sha256=a['source_sha256'],DPI=216,fixed_PDF_pages=list(range(9,21)),complete_pages=list(range(9,19)),truncated_unread=[19],rendered_unviewed=[20],view_attempts=11,successful_views=10,retries=0,combined_file_ledger=dict(acquisitions=1,successful_distinct=34,attempted_distinct=36,visual_events=37,twice_viewed=[98],truncated_unread=[4,19],rendered_unviewed=[20],still_unrendered_unviewed=list(range(21,89))),physical_copy_collation='UNKNOWN',one_semantic_observer=True,external_review=False,no_native_or_protected_exposure=True,all_owned_children_ended=True,full_encoder='NOT_READY')
with (R/'data/metadata/E820_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
paths=['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['OP_E820_geometry_audit_v1','OP_E820_pre_view_v1','OP_E820_final_v1'] for suffix in ['.log','_guard.json']]
paths+=['logs/source_history_lookups/E820_places_v1.json','logs/source_history_lookups/E820_manual_history_v1.json','logs/resume_20261018_E820_active_checkpoint_v1.json','logs/project_state_archives/PROJECT_STATE_pre_E820_active_20261018.md']
note='E820 CLOSED: reg2a7ce614e/freeze0409fccb4; all five qualitative vowel places located on COMPLETE PDF14, conditional on contingent/transcendent versus flat sign. PDF9–18 complete; PDF19 tool-TRUNCATED/unread, no retry; PDF20 rendered/unviewed. P0 scoped PASS (627 bindings), P1 FIVE_PLACE_RECORDS_LOCATED, P2 PARTIAL, P3 full encoder NOT_READY. 45 controls/8 synthetic stages/4 real process cases/284 runtime bindings qualified v1; all actual children ended/guards clean. Combined1602 file:1 acquisition/34 successful distinct/36 attempted distinct/37 events; unread4and19/98twice/20rendered-unviewed/21–88unrendered. No native or protected bodies, borrowed coordinates, geometry fitting or E813/E758 rescue. Ten actual historical P0partials unchanged. Next separately registered conditional qualitative frame/inverse question; goal ACTIVE toward29%remaining/latest93%.'
print(seal('E820','reports/E820_WILLIS_VOWEL_PLACES_REPORT.md',note,paths,'Five qualitative vowel-place records, ten complete pages and one unread truncated attempt; no physical encoder or native reading',a['bindings']))
