from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1095_technical_preservation import check
from tools.E1096_technical_preservation import validate
assert check();base='results/E1096/v1';rows=[]
for suffix,role,code in [('ordinary','ORDINARY_HTML',0),('reviewed','REVIEWED_NETWORK_HTML',1)]:
    g=read('logs/storage_resume_2026_10_03/OP_E1096_'+suffix+'_context_v1_guard.json');chain=read(base+'/contexts/'+role+'/original_tool_chain.json');plan=read('data/metadata/E1096_'+suffix+'_tool_arguments.json')
    assert type(g['worker_returncode']) is int and g['worker_returncode']==code and not g['stop_reason'] and not g['storage_events']
    assert len(chain['invocations'])==1;v=chain['invocations'][0];assert v['tool']=='exec_command' and v['args']==plan and type(v['result']['exit_code']) is int and v['result']['exit_code']==code and v['result'].get('session_id') is None
    r=read(base+'/contexts/'+role+'/result.json');intent=read(base+'/contexts/'+role+'/worker_intent.json');assert r['pid']==intent['pid']==g['worker_pid']
    for event in r['entry_binding_trace']+[e for row in r['controls'] for e in row['selected_file_trace']]:
        if event['kind']=='FILE_OPEN':assert '/envs/e1056_pdf2/' not in event['path'].lower() and not event['path'].lower().endswith('/pymupdf.exe')
    cb=read(base+'/contexts/'+role+'/positive_callback/callback_result.json');assert cb['real_network_attempts']==cb['source_bytes']==0 and cb['PDF_modules_loaded']==[]
    rows.append(dict(role=role,worker_returncode=code,pid=g['worker_pid'],persisted_positive_self_report=r['controls'][0]['gate_pass'],persisted_forecast_self_report=r['forecast_pass'],admitted_complete_context_result=code==0))
log=(R/'logs/storage_resume_2026_10_03/OP_E1096_reviewed_context_v1.log').read_text();assert 'AssertionError' in log and "io.read(folder+'/result.json')==result" in log
missing=[base+'/contexts/REVIEWED_NETWORK_HTML/worker_terminal.json',base+'/independent_audit.json',base+'/reading','reports/E1096_STAGE_SPECIFIC_RUNTIME_REGRESSION_REPORT.md']
for tag in ['OP_E1096_final_v1','OP_E1096_reading_prepare_v1','OP_E1096_reading_return_v1','OP_E1096_closure_v1','OP_E1096_checkpoint309_v1']:
    missing+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
assert all(not (R/p).exists() for p in missing)
paths=set()
for folder,pattern in [('tools','*E1096*.py'),('data/metadata','E1096*'),('experiments','E1096*'),('results/E1096','*'),('logs/storage_resume_2026_10_03','OP_E1096*')]:paths.update(p.relative_to(R).as_posix() for p in (R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'] and 'stop_record_v1' not in p.name)
p=dict(utc=now(),P0='NOT_READY_TECHNICAL_GATE',P1='OWNED_REVIEWED_CONTEXT_POST_PERSISTENCE_ASSERTION_STOP',primary=None,is_original_P0_partial=False,actual_context_invocations=2,source_GET_calls=0,source_entity_bytes=0,source_views=0,all_owned_children_ended=True,normal_stages_not_backfilled=True,no_actual_flow_repeat=True,original_tool_chains_retained=True,no_denied_runtime_file_access=True,automatic_approval_rejection=False,original_round_trip_cause='NOT_INDEPENDENTLY_DIAGNOSED',rows=rows,original_missing_paths=missing,scientific_checkpoint_unchanged=308,scientific_closed_scopes_unchanged=392,original_P0_partials_unchanged=31,bindings={x:sha(x) for x in sorted(paths)})
assert validate(p,[False]*len(missing),True);checks=1
for key,val in [('primary',True),('is_original_P0_partial',True),('source_GET_calls',True),('source_GET_calls',1),('actual_context_invocations',True),('all_owned_children_ended',1),('no_actual_flow_repeat',False),('no_denied_runtime_file_access',False),('original_round_trip_cause','PROVEN')]:
    z=copy.deepcopy(p);z[key]=val
    try:validate(z,[False],True);ok=True
    except Exception:ok=False
    assert not ok;checks+=1
for exists,hashes in [([],True),([True],True),([0],True),([False],False)]:
    try:validate(p,exists,hashes);ok=True
    except Exception:ok=False
    assert not ok;checks+=1
p['owned_disposition_checks']=checks;write('data/metadata/E1096_owned_context_stop.json',p)
write('data/metadata/E1096_process_outcome.json',{k:p[k] for k in ['utc','P0','P1','primary','is_original_P0_partial','all_owned_children_ended']})
write('data/metadata/E1096_exposure_log.json',dict(utc=now(),source_GETs=0,external_source_bytes=0,source_views=0,actual_owned_context_trials=2,native_or_holdout_admission=False,all_owned_children_ended=True,no_pending_reading_intents=True,normal_missing_paths=missing))
print('E1096 CLOSED separate owned technical nonpass/None; ordinary ended0/reviewed ended1 at post-persistence assertion. No trial repeat/source or denied-path access.')
