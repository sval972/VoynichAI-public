"""Seal the correctly stopped E815 subset without reopening source contents."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
B='results/E815/v1'
a=read(B+'/independent_audit.json')
assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['P1']=='PARTIAL_OR_UNKNOWN' and a['P2']=='PARTIAL' and a['P3']=='FULL_ENCODER_NOT_READY_FOR_IMPLEMENTATION' and a['checked_bindings']==732
assert a['pages_viewed']==[1,2,3,4] and a['unviewed_pages']==[5,6,7,8]+list(range(98,106))
for p,h in a['bindings'].items():assert sha(p)==h,p
stop=read(B+'/observations/stop.json');assert stop['reason']=='INCOMPLETE_VIEW_NO_RETRY' and stop['last_PDF_page']==4
obs=[read(B+f'/observations/{i:02}_observation.json') for i in a['pages_viewed']]
assert [o['view_status'] for o in obs]==['COMPLETE']*3+['TRUNCATED']
assert not obs[-1]['visible_literals'] and not obs[-1]['inferences']
assert len(list((R/B/'observations').glob('*_view_intent.json')))==4
s=read(B+'/final_supervisor.json');l=read(B+'/final_child_launch.json');g=read('logs/storage_resume_2026_10_03/OP_E815_final_v1_guard.json')
assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and s['child_ended'] and s['returncode']==0 and not s['timeout'] and s['child_pid']==l['child_pid'] and s['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc']
for k in ['stdout','stderr']:assert sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
x=dict(source_path=a['source_path'],source_sha256=a['source_sha256'],PDF_container_pages=105,DPI=216,rendered_PDF_pages=list(range(1,9))+list(range(98,106)),view_attempts=[1,2,3,4],complete_readings=[1,2,3],technical_truncated_unread=[4],rendered_unviewed=a['unviewed_pages'],other_pages_not_rendered_or_viewed=89,new_acquisitions=0,reviews=0,crops_or_OCR_or_text_extraction=0,copy_metadata_value='2',physical_copy_or_section_collation='UNKNOWN',printed_author=None,P0=a['P0'],P1=a['P1'],P2=a['P2'],P3=a['P3'],source_scope_closed=True,no_retry_or_pending_view=True,all_owned_children_ended=True,new_native_or_holdout_exposure=False,external_review=False,old_1638_file_visual_ledger_unchanged=dict(acquisitions=1,distinct_pages=49,view_events=55),no_new_actual_historical_P0_partial=True)
with (R/'data/metadata/E815_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
paths=['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['OP_E815_geometry_audit_v1','OP_E815_pre_view_v1','OP_E815_final_v1'] for suffix in ['.log','_guard.json']]
note='E815 CLOSED at technical subset stop: registered118b92147/frozen d224ec6ac before source; catalogue1602 file105pages, fixed16renders216dpi/183737850RGB/41730116PNGbytes/143.2694139sec. Three complete readings1–3; PDF4tool output TRUNCATED/unread, no retry/laterintents,5–8and98–105renderedunviewed/other89notrendered. PDF1title/date1602HIGH/no byline; announced secret-writing annex only a lead, contents uninspected/copies2/collationUNKNOWN. P0scopedPASS732bindings/P1PARTIAL_OR_UNKNOWN/P2PARTIAL/P3encoderNOT_READY.41controls/8syntheticstagedfunctiondrivers/4realprocesscases/284runtimes. Failedsourcefreev1missinghelper preserved/correctedqualifiedv2before source. Allownedchildrenended/guardsclean; zero native/holdout/OCR/crop/rerender/re-view/network. Stop at20%remaining, nextprospectiveunviewedrule/copy scope requires newhistoryreview/registration; noE813rescue.'
print(seal('E815','reports/E815_WILLIS_1602_FIXED_READINESS_REPORT.md',note,paths,'Three complete source-page readings plus one truncated unread attempt, correctly stopped subset; no full identity or encoder',a['bindings']))
