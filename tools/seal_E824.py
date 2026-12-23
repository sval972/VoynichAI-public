from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v4 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
B='results/E824/v1';a=read(B+'/independent_audit.json')
assert (a['P0'],a['P1'],a['P2'])==('PASS_SCOPED_PROVENANCE','INSTRUCTIONS_PARTIAL_OR_UNKNOWN','FIXED_WINDOW_READING_ONLY') and a['pages_viewed']==list(range(29,37))
assert read(B+'/observations/instruction_decision.json')['instruction_fields']['WORKED_EXAMPLES'] is None
for p,h in a['bindings'].items():assert sha(p)==h,p
s=read(B+'/final_supervisor.json');l=read(B+'/final_child_launch.json');g=read('logs/storage_resume_2026_10_03/OP_E824_final_v1_guard.json')
assert s['child_ended'] and not s['timeout'] and s['returncode']==0 and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc'] and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for k in ['stdout','stderr']:assert sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
assert all(read(B+f'/observations/{i:02}_observation.json')['view_status']=='COMPLETE' for i in range(29,37)) and not (R/B/'observations/stop.json').exists()
x=dict(source_path=a['source_path'],source_sha256=a['source_sha256'],DPI=216,fixed_PDF_pages=list(range(29,37)),complete_pages=list(range(29,37)),view_attempts=8,successful_views=8,retries=0,combined_file_ledger=dict(acquisitions=1,successful_distinct=50,attempted_distinct=52,visual_events=53,twice_viewed=[98],truncated_unread=[4,19],rendered_unviewed=[20],still_unrendered_unviewed=list(range(37,89))),physical_copy_collation='UNKNOWN',one_semantic_observer=True,external_review=False,no_native_or_protected_exposure=True,all_owned_children_ended=True,full_encoder='NOT_READY')
with (R/'data/metadata/E824_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
paths=['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['OP_E824_geometry_audit_v1','OP_E824_pre_view_v1','OP_E824_final_v1'] for suffix in ['.log','_guard.json']]
paths+=['logs/source_history_lookups/E824_composition_v1.json','logs/source_history_lookups/E824_manual_history_v1.json','logs/resume_20261018_E824_source_checkpoint_v1.json','logs/project_state_archives/PROJECT_STATE_pre_E824_source_20261018.md']
note='E824 CLOSED: reg958890af5/qualifiedfreezedb5b3c12c; fixed29–36 once216dpi/all8 COMPLETE. One-syllable/multisyllable instructions and explicit Armes local-carrier a->r->m->s Aphthonge chain located; two full HIGH worked examples not admitted, P1 PARTIAL/P2complete/P3encoder NOT_READY. Small carrier is locally great; four multisyllable method families include legal root-relative choices, Lionesse twelve-ways is author claim not independently inventoried, preferred form left to practice. Defective notes omit needful letters; uniqueness claim untested.45 checks/8 synthetic stages/4 real controls/284 runtime bindings/all children ended/guards clean. Combined1acquisition/50successful distinct/52attempted distinct/53events;4and19unread/20unviewed/37–88unrendered. No native/protected body, closed-negative rescue or language/key claim. Next separately registered Armes local-chain graph control, not full encoder or universal rejection of root layouts. Goal ACTIVE toward29%,latest92%.'
print(seal('E824','reports/E824_WILLIS_WORD_COMPOSITION_REPORT.md',note,paths,'Three word-composition records and one explicit local-carrier chain; two-example and full-encoder readiness not established',a['bindings']))
