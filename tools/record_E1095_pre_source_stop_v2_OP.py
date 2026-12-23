"""No import/call of E1095_io.verify/runtime or denied-runtime filesystem operation."""
from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1092_partial_preservation import check
from tools.E1095_technical_preservation import validate
assert check()
gp='logs/storage_resume_2026_10_03/OP_E1095_network_preflight_v2_guard.json';g=read(gp)
assert type(g['worker_returncode']) is int and g['worker_returncode']==1 and g['script']=='tools/owned_E1095_network_preflight_v2.py' and not g['stop_reason'] and not g['storage_events']
chain='results/E1095/v1/owned_context/network_original_tool_chain_v2.json';c=read(chain);assert set(c)=={'invocations'} and len(c['invocations'])==1
r=c['invocations'][0];assert r['tool']=='exec_command' and r['args']==read('data/metadata/E1095_network_preflight_tool_arguments_v2.json') and r['args']['sandbox_permissions']=='require_escalated' and type(r['result']['exit_code']) is int and r['result']['exit_code']==1 and r['result'].get('session_id') is None
log=R/gp.replace('_guard.json','.log');text=log.read_text();assert 'PermissionError: [Errno 13]' in text and 'E1087_runtime.py' in text
import ast as diagnostic_ast
line=next(v for v in text.splitlines() if v.startswith('PermissionError: [Errno 13]'))
reported=diagnostic_ast.literal_eval(line.split('Permission denied: ',1)[1]);assert type(reported) is str and reported.replace(chr(92),'/').endswith('/envs/E1056_pdf2/bin/pymupdf.exe')

# The failed owned preflight never imports the transport or executes an opener.
pre=(R/'tools/E1095_preflight_v2.py').read_text();assert 'acquire(' not in pre and 'opener.open' not in pre and 'assert io.verify(MANIFEST)' in pre
s=read('data/metadata/E1095_input_spec.json');base='results/E1095/v1'
missing=[s['raw_root'],s['raw_root']+'/retained_entity.bin','data/metadata/E1095_code_freeze.json',base+'/owned_context/network_result.json',base+'/owned_context/network_result_v2.json',base+'/request_intent.json',base+'/source_original_tool_chain.json',base+'/acquisition.json',base+'/acquisition_independent_check.json',base+'/analysis_config.json',base+'/run',base+'/independent_audit.json',base+'/reading','reports/E1095_CASIA_ONLINE_LINK_HREF_REPORT.md']
for tag in ['OP_E1095_freeze_v1','OP_E1095_launch_gate_v1','OP_E1095_source_v1','OP_E1095_final_v1','OP_E1095_reading_prepare_v1','OP_E1095_reading_return_v1']:
    missing+=['logs/storage_resume_2026_10_03/'+tag+suffix for suffix in ['.log','_guard.json']]
assert all(not (R/p).exists() for p in missing)
paths={'logs/storage_resume_2026_10_03/OP_E1095_stop_record_v1_guard.json','logs/storage_resume_2026_10_03/OP_E1095_stop_record_v1.log','tools/record_E1095_pre_source_stop_v2_OP.py','tools/E1095_technical_preservation.py','tools/record_E1095_pre_source_stop_OP.py',chain,gp,gp.replace('_guard.json','.log')}
for folder,pattern in [('tools','*E1095*'),('data/metadata','E1095*'),('experiments','E1095*'),('results/E1095','*')]:paths.update(p.relative_to(R).as_posix() for p in (R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
p=dict(utc=now(),P0='NOT_READY_TECHNICAL_GATE',P1='OWNED_REVIEWED_CONTEXT_PRE_SOURCE_PERMISSION_STOP',primary=None,is_original_P0_partial=False,owned_reviewed_preflight_invocations=1,source_GET_calls=0,source_request_intents=0,source_entity_bytes=0,source_HTML_collections=0,source_views=0,all_owned_children_ended=True,normal_stages_not_backfilled=True,no_denied_runtime_file_retry=True,no_permission_or_context_fallback=True,original_reviewed_tool_chain_retained=True,automatic_approval_rejection=False,underlying_OS_permission_cause='NOT_VERIFIED',traceback_reported_project_path='envs/E1056_pdf2/bin/pymupdf.exe',qualification_status='HTML_COLLECTORS_AST_ONLY_NO_OWNED_OR_SOURCE_RUNS',source_code_freeze_ABSENT=True,scientific_checkpoint_unchanged=308,scientific_closed_scopes_unchanged=392,original_P0_partials_unchanged=31,original_missing_paths=missing,runtime_metadata_preserved_without_fresh_runtime_file_recheck=True,bindings={x:sha(x) for x in sorted(paths)})
checks=1;assert validate(p,[False]*len(missing),True)
for key in ['P0','P1','primary','is_original_P0_partial','owned_reviewed_preflight_invocations','source_GET_calls','source_request_intents','source_entity_bytes','source_HTML_collections','source_views','all_owned_children_ended','normal_stages_not_backfilled','no_denied_runtime_file_retry','no_permission_or_context_fallback','original_reviewed_tool_chain_retained','automatic_approval_rejection','underlying_OS_permission_cause']:
    z=copy.deepcopy(p);z[key]='INVALID'
    try:validate(z,[False],True);accepted=True
    except Exception:accepted=False
    assert not accepted;checks+=1
for exists,hashes in [([],True),([True],True),([0],True),([False],False)]:
    try:validate(p,exists,hashes);accepted=True
    except Exception:accepted=False
    assert not accepted;checks+=1
p['owned_disposition_checks']=checks
write('data/metadata/E1095_pre_source_gate_stop.json',p)
write('data/metadata/E1095_process_outcome.json',{k:p[k] for k in ['utc','P0','P1','primary','is_original_P0_partial','all_owned_children_ended']})
write('data/metadata/E1095_exposure_log.json',dict(utc=now(),owned_context_trials=1,source_GET_calls=0,source_entity_bytes=0,source_HTML_collections=0,source_views=0,no_native_or_holdout_admission=True,normal_stages_not_backfilled=True,original_missing_paths=missing,all_owned_children_ended=True,no_pending_reading_intent=True))
print('E1095 separate complete pre-source technical nonpass/None preserved;0GET/0bytes/0HTML/0views. No denied-path or context retry.')
