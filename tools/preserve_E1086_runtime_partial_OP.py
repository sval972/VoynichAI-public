from pathlib import Path
import sys,subprocess,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1086_io as io
from tools.E1086_partial_preservation import validate
io.verify();g=io.read('logs/storage_resume_2026_10_03/OP_E1086_final_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
stop=io.read('data/metadata/E1086_operational_stop_inspection.json');assert stop['P0']=='PARTIAL_REQUIRED_ACTOR'and stop['all_owned_children_ended']and stop['source_identity_after']and all(not a['success']and a['child_ended']and not a['timeout']and a['returncode']==1 for a in stop['actors'])
root=io.BASE+'/diagnosis';io.local(root).mkdir(exist_ok=False);cmd=[io.read(io.SPEC)['BUNDLED'],'-B','-X','utf8',str(R/'tools/E1086_owned_runtime_diagnostic.py')]
with io.local(root+'/stdout.bin').open('xb')as o,io.local(root+'/stderr.bin').open('xb')as e:
    child=subprocess.Popen(cmd,cwd=R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));code=child.wait(timeout=30)
io.write(root+'/terminal.json',dict(command=cmd,pid=child.pid,returncode=code,child_ended=child.poll()is not None));assert code==0
diag=io.read(root+'/bundled_runtime.json');frozen=io.read(io.FREEZE)['runtime_files'];actual=diag['selected_runtime'];assert diag['old_partials_preserved']and diag['other_partial_absences_preserved']and actual!=frozen
old={r['path']:r['sha256']for r in frozen};new={r['path']:r['sha256']for r in actual};delta=dict(controller_only={p:h for p,h in old.items()if p not in new},bundled_only={p:h for p,h in new.items()if p not in old},changed_common={p:[old[p],new[p]]for p in old.keys()&new.keys()if old[p]!=new[p]});assert delta['controller_only']or delta['bundled_only']or delta['changed_common']
io.write(root+'/runtime_difference.json',dict(utc=io.now(),selected_runtime_delta=delta,both_old_preservation_conjuncts_pass=True,comparison_mismatch_reproduced_without_document=True,no_original_worker_retry=True,no_source_API_calls=True))
missing=[]
for role in ['A','B']:missing += [io.BASE+'/run/'+role+'.json',io.BASE+'/run/'+role+'.json.ledger.json']
missing += [io.BASE+'/reading',io.BASE+'/semantic_assessment.json',io.BASE+'/semantic_mechanical_check.json','reports/E1086_FIXED_FIRST_PAGE_IDENTITY_REPORT.md']
for phase in ['reading_prepare','reading_return','closure']:missing += ['logs/storage_resume_2026_10_03/OP_E1086_'+phase+'_v1'+suffix for suffix in ['.log','_guard.json']]
assert all(not io.local(p).exists()for p in missing)
pins=set(io.read(io.FREEZE)['bindings'])|{io.FREEZE,'tools/E1086_partial_preservation.py','tools/preserve_E1086_runtime_partial_OP.py','tools/E1086_owned_runtime_diagnostic.py','data/metadata/E1086_operational_stop_inspection.json'}
pins.update(p.relative_to(R).as_posix()for p in io.local(io.BASE).rglob('*')if p.is_file());pins.add(io.read(io.SPEC)['source'])
p=dict(utc=io.now(),P0='PARTIAL_REQUIRED_WORKERS_PRE_EXTRACTION_RUNTIME_MISMATCH',primary=None,is_original_P0_partial=True,additional_original_P0_partial=True,actual_text_API_calls=0,actual_source_window_views=0,actual_new_GETs=0,workers_started=2,all_owned_children_ended=True,source_identity_preserved=True,no_original_rerun_or_backfill=True,no_source_text_or_pointer_mining=True,original_missing_paths=missing,bindings={x:io.sha(x)for x in sorted(pins)})
cases=1;assert validate(p,[False]*len(missing),True)
for key in ['P0','primary','is_original_P0_partial','additional_original_P0_partial','actual_text_API_calls','actual_source_window_views','actual_new_GETs','workers_started','all_owned_children_ended','source_identity_preserved','no_original_rerun_or_backfill','no_source_text_or_pointer_mining']:
    bad=copy.deepcopy(p);bad[key]='INVALID'
    try:validate(bad,[False],True);accepted=True
    except AssertionError:accepted=False
    assert not accepted;cases+=1
for e,h in [([],True),([True],True),([False],False)]:
    try:validate(p,e,h);accepted=True
    except AssertionError:accepted=False
    assert not accepted;cases+=1
p['owned_disposition_cases']=cases;io.write('data/metadata/E1086_process_partial.json',p);io.write('data/metadata/E1086_process_outcome.json',{k:p[k]for k in ['utc','P0','primary','is_original_P0_partial','all_owned_children_ended']})
io.write('data/metadata/E1086_exposure_log.json',dict(utc=io.now(),source_SHA256=io.read(io.SPEC)['source_SHA256'],proposed_page=1,actual_embedded_text_API_calls=0,actual_source_window_views=0,source_image_views=0,new_source_GETs=0,semantic_assessment_recorded=False,source_role='DEVELOPMENT_CANDIDATE_ONLY',original_missing_paths=missing,no_original_rerun_or_backfill=True,no_native_or_holdout_admission=True,all_owned_children_ended=True,no_pending_reading_intent=True))
print('E1086 original required-worker partial preserved; zero text APIs/views/new GETs; normal paths absent forever.')
