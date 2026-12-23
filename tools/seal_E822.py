from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v4 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
B='results/E822/v1';a=read(B+'/independent_audit.json')
assert (a['P0'],a['P1'],a['P2'])==('PASS_SCOPED_PROVENANCE','INSTRUCTIONS_PARTIAL_OR_UNKNOWN','FIXED_WINDOW_READING_ONLY') and a['pages_viewed']==list(range(21,29))
for p,h in a['bindings'].items():assert sha(p)==h,p
s=read(B+'/final_supervisor.json');l=read(B+'/final_child_launch.json');g=read('logs/storage_resume_2026_10_03/OP_E822_final_v1_guard.json')
assert s['child_ended'] and not s['timeout'] and s['returncode']==0 and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc'] and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for k in ['stdout','stderr']:assert sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
assert all(read(B+f'/observations/{i:02}_observation.json')['view_status']=='COMPLETE' for i in range(21,29)) and not (R/B/'observations/stop.json').exists()
x=dict(source_path=a['source_path'],source_sha256=a['source_sha256'],DPI=216,fixed_PDF_pages=list(range(21,29)),complete_pages=list(range(21,29)),view_attempts=8,successful_views=8,retries=0,combined_file_ledger=dict(acquisitions=1,successful_distinct=42,attempted_distinct=44,visual_events=45,twice_viewed=[98],truncated_unread=[4,19],rendered_unviewed=[20],still_unrendered_unviewed=list(range(29,89))),physical_copy_collation='UNKNOWN',one_semantic_observer=True,external_review=False,no_native_or_protected_exposure=True,all_owned_children_ended=True,full_encoder='NOT_READY')
with (R/'data/metadata/E822_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
paths=['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['OP_E822_geometry_audit_v1','OP_E822_pre_view_v1','OP_E822_final_v1'] for suffix in ['.log','_guard.json']]
paths+=['logs/source_history_lookups/E822_omission_v1.json','logs/source_history_lookups/E822_manual_history_v1.json','logs/resume_20261018_E822_source_checkpoint_v1.json','logs/project_state_archives/PROJECT_STATE_pre_E822_source_20261018.md']
note='E822 CLOSED: rega3a9cce60/freeze66e58d6f9; fixed21–28 once216dpi/all8 COMPLETE. Vowel/consonant omission and understood-vowel instructions located; changed-particle record missing here, P1 PARTIAL. Positional vowels are retained information, distinct from neglected sounds. Printed25-vowel-cluster inventory/default groups24 leaves oo unlocated; ui has u-dominant suite/fruite versus i-dominant Build/guile. Sound not spelling; cc/ct/ckes->X and C-or-Q alternatives recorded, no wholeword/glyph collision tested. P0 scoped PASS/P2 complete/P3 encoder NOT_READY;45 checks/8 synthetic stages/4 real process controls/284 runtime bindings/all children ended/guards clean. Combined file1acquisition/42 successful distinct/44 attempted distinct/45events;4and19unread/20unviewed/29–88unrendered. No protected/native body or closed-negative rescue. Next separately registered ui context-free incompatibility certificate; goal ACTIVE toward29%/latest93%.'
print(seal('E822','reports/E822_WILLIS_OMISSION_RULES_REPORT.md',note,paths,'Three omission/understood-vowel instruction records in eight complete pages; sound conditions and gaps preserved, no complete encoder',a['bindings']))
