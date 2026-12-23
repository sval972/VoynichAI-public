"""Complete pre-request technical stop, not a fabricated acquisition or scientific actor."""
from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1073_io as io
def classify(meta):
    assert set(meta)=={'exit_code','reviewed_context','exception','intent_present','raw_root_present','source_calls','original_return_retained'}
    assert type(meta['exit_code'])is int and meta['exit_code']==1 and meta['reviewed_context']is True and meta['exception']=='PermissionError'and meta['intent_present']is False and meta['raw_root_present']is False and type(meta['source_calls'])is int and meta['source_calls']==0 and meta['original_return_retained']is True
    return dict(P0='NOT_READY_TECHNICAL_GATE',P1='PRE_REQUEST_RUNTIME_FINGERPRINT_PERMISSION_STOP',primary=None,is_original_P0_partial=False)
owned=dict(exit_code=1,reviewed_context=True,exception='PermissionError',intent_present=False,raw_root_present=False,source_calls=0,original_return_retained=True);assert classify(owned)['primary']is None;checks=1
for key,value in [('exit_code',True),('exit_code',0),('reviewed_context',False),('exception','OTHER'),('intent_present',True),('raw_root_present',True),('source_calls',1),('original_return_retained',False)]:
    x=copy.deepcopy(owned);x[key]=value
    try:classify(x);bad=False
    except AssertionError:bad=True
    assert bad;checks+=1
io.verify()
for tag in ['OP_E1073_registration_v1','OP_E1073_qualification_v1','OP_E1073_context_qualification_v1','OP_E1073_freeze_v1','OP_E1073_launch_gate_v1']:io.guard(tag)
gp='logs/storage_resume_2026_10_03/OP_E1073_source_v1_guard.json';g=io.read(gp);assert g['worker_returncode']==1 and not g['storage_events']and not g['stop_reason']
chainpath=io.BASE+'/source_original_tool_chain.json';chain=io.read(chainpath);assert set(chain)=={'invocations'}and len(chain['invocations'])==1;row=chain['invocations'][0];assert row['tool']=='exec_command'and row['args']==io.read('data/metadata/E1073_source_tool_arguments.json')and row['args']['sandbox_permissions']=='require_escalated'and row['result']['exit_code']==1 and row['result'].get('session_id')is None
d=io.read('data/metadata/E1073_source_failure_diagnostic.json');p=io.read('data/metadata/E1073_runtime_path_observation.json');assert d['exception_classes']==['PermissionError']and p['project_relative_path']=='envs/E1056_pdf2/bin/pymupdf.exe'
assert any(f==dict(path='tools/E1073_lifecycle.py',line=19)for f in d['owned_code_frames'])
# Frozen source ordering is explicit: runtime check precedes raw-root creation,
# request_intent creation and acquire(). No caller GET can have been reached.
code=io.local('tools/E1073_lifecycle.py').read_text();source=code[code.index('def source():'):code.index('def actual():')];assert source.index("io.runtime()")<source.index('mkdir(')<source.index("'/request_intent.json'")<source.index('meta=acquire(')
s=io.read(io.SPEC);missing=[s['raw_root'],s['raw_root']+'/retained_entity.bin']+[io.BASE+'/'+x for x in ['request_intent.json','acquisition.json','acquisition_independent_check.json','analysis_config.json','run','independent_audit.json','reading','semantic_assessment.json']]+['logs/storage_resume_2026_10_03/'+tag+'_guard.json'for tag in ['OP_E1073_final_v1','OP_E1073_reading_prepare_v1','OP_E1073_reading_return_v1']];assert all(not io.local(x).exists()for x in missing)
result=classify(owned);pins=set(io.read(io.FREEZE)['bindings'])|{io.FREEZE,chainpath,gp,gp.replace('_guard.json','.log'),'data/metadata/E1073_source_failure_diagnostic.json','data/metadata/E1073_runtime_path_observation.json','tools/record_E1073_pre_request_stop_OP.py'}
io.write('data/metadata/E1073_pre_request_runtime_stop.json',dict(utc=io.now(),**result,stage='REVIEWED_CONTEXT_RUNTIME_CHECK_BEFORE_REQUEST_INTENT',traceback_reported_project_path=p['project_relative_path'],underlying_OS_permission_cause='NOT_VERIFIED',automatic_approval_rejection=False,exact_reviewed_invocation_and_tool_return_retained=True,source_worker_guard_returncode=1,explicit_registered_opener_calls=0,source_request_intents=0,HTTP_headers_or_entity_observed=False,source_PDF_parses=0,source_prose_or_image_views=0,scientific_definition_question_assessed=False,original_missing_paths=missing,normal_acquisition_analysis_final_not_backfilled=True,qualified_default_context_not_actual_reviewed_file_visibility=True,no_runtime_file_retry_or_OS_ACL_permission_repair=True,no_source_or_client_host_context_fallback=True,all_owned_children_ended=True,no_pending_reading_intents=True,owned_disposition_checks=checks,runtime_files_under_earlier_default_context=io.read(io.FREEZE)['runtime_files'],bindings={x:io.sha(x)for x in sorted(pins)}));print('E1073 complete PRE-REQUEST runtime technical nonpass/None preserved;0GET/0PDFbytes/0parses/0views; normal stages remain absent.')
