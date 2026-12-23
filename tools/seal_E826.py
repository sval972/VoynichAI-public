from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v4 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
B='results/E826/v1';a=read(B+'/independent_audit.json')
assert (a['P0'],a['P1'],a['P2'],a['repeat_events'])==('PASS_SCOPED_PROVENANCE','FOUR_PRINTED_FORMS_RECORDED','TRANSCRIPTION_PREPARATION_ONLY',2)
for p,h in a['bindings'].items():assert sha(p)==h,p
s=read(B+'/final_supervisor.json');l=read(B+'/final_launch.json');g=read('logs/storage_resume_2026_10_03/OP_E826_final_v1_guard.json')
assert s['child_ended'] and not s['timeout'] and s['returncode']==0 and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc'] and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for label in ['stdout','stderr']:assert sha(s[label+'_raw']['path'])==s[label+'_raw']['sha256']
assert all(read(B+f'/observations/{i:02}_observation.json')['view_status']=='COMPLETE' for i in [16,31])
x=dict(source_path='data/raw/external_methods/E814/01_entity.bin',source_sha256='650f47ec6d81942beb35be55ea5a534ff7872601453a11d2d58843b450f4aced',PDF_pages=[16,31],DPI=216,deliberate_known_development_repeats=True,new_distinct_pages=0,new_acquisitions_or_rendering=0,successful_view_events=2,combined_file_ledger=dict(acquisitions=1,successful_distinct=50,attempted_distinct=52,visual_events=55,twice_viewed=[16,31,98],truncated_unread=[4,19],rendered_unviewed=[20],still_unrendered_unviewed=list(range(37,89))),physical_copy_collation='UNKNOWN',one_semantic_observer=True,external_review=False,word_component_linkage='MEDIUM',E824_two_example_gate_still_partial=True,no_native_or_protected_exposure=True,all_owned_children_ended=True,full_encoder='NOT_READY')
with (R/'data/metadata/E826_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
paths=['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['OP_E826_pre_view_v1','OP_E826_final_v1'] for suffix in ['.log','_guard.json']]
paths+=['logs/source_history_lookups/E826_forms_v1.json','logs/source_history_lookups/E826_manual_history_v1.json']
note='E826 CLOSED: reg7f644ff8e/qualifiedfreeze56e721ad0; two deliberate known-development original216dpi repeats16/31 bothCOMPLETE. Four printed forms HIGH: A upwardangle,r horizontalbar,m upward-open cup,s verticalbar in shareds,c,t row; source literals/case/punctuation preserved. Word joins/ownership remainMEDIUM/no two-word gate upgrade.50 sourcefree checks/4 checker-function stages+corruptPNG pre-view refusal/3 real process controls/107 runtime fingerprints; all actual children ended/guards clean. No render/crop/OCR/newnative/protected/network; combined1acquisition/50successful distinct/52attempted distinct/55events,16/31/98twice. Full physical encoder NOT_READY/E824partial/E813-E758negatives unchanged. Next separately registered source-sampling metadata audit before any further presentation change. Goal ACTIVE toward29%,latest91%.'
print(seal('E826','reports/E826_WILLIS_PRINTED_FORM_IDENTIFICATION_REPORT.md',note,paths,'Two disclosed repeated source pages and four printed prototype records; physical word joins remain uncertain, no native reading',a['bindings']))
