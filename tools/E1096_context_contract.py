"""Independent full-record/process/trace checks; one host, no forensic attestation."""
from datetime import datetime,timedelta
from tools.E1096_runtime import ROLES,forbidden
from tools.E1096_controls import NAMES,altered
from tools.E1084_context import validate_capture
def check(result,intent,terminal,guard,plan,chain,profile,fixture,callback_record,freeze_sha,profile_sha,entry_paths):
    role=result['role'];assert role in ROLES and plan['sandbox_permissions']==ROLES[role] and result['execution_context']==intent['execution_context']==ROLES[role]
    suffix='ordinary' if role=='ORDINARY_HTML' else 'reviewed'
    assert validate_capture(chain,plan) and guard['script']=='tools/owned_E1096_'+suffix+'_stage_OP.py' and type(guard['worker_returncode']) is int and guard['worker_returncode']==0 and guard['stop_reason'] is None and guard['storage_events']==[]
    ids=[result['pid'],intent['pid'],terminal['pid'],guard['worker_pid']];assert all(type(v) is int and v>0 for v in ids) and len(set(ids))==1
    assert type(result['parent_pid']) is int and result['parent_pid']==intent['parent_pid']>0 and terminal['normal_worker_end'] is True and result['complete'] is True
    assert result['interpreter']==profile['interpreter'] and result['freeze_SHA256']==intent['freeze_SHA256']==freeze_sha and result['stage_profile_SHA256']==intent['stage_profile_SHA256']==profile_sha
    ts=[datetime.fromisoformat(v.replace('Z','+00:00')) for v in [guard['started_utc'],intent['utc'],result['utc'],terminal['utc'],guard['finished_utc']]]
    assert all(t.tzinfo is not None and t.utcoffset()==timedelta(0) for t in ts) and all(a<=b for a,b in zip(ts,ts[1:]))
    assert result['PDF_modules_loaded']==[] and type(result['real_source_GETs']) is int and result['real_source_GETs']==0
    assert result['entry_binding_trace']==[dict(path=p,phase='ENTRY_BINDING',kind='FILE_OPEN') for p in entry_paths]
    assert all(not forbidden(p) for p in entry_paths)
    controls=result['controls'];assert type(controls) is list and [r['name'] for r in controls]==['positive']+NAMES
    positive=controls[0];negative=controls[1:]
    for row in negative:
        cap,stage,context=altered(profile,row['name'],role)
        assert row['input_capsule']==cap and row['requested_stage']==stage and row['requested_context']==context
    for row in controls:
        for key in ['gate_pass','input_capsule_accepted','runtime_check_complete']:assert type(row[key]) is bool
        for key in ['callback_entries','filesystem_open_entries','forbidden_preopen_refusals']:assert type(row[key]) is int and row[key]>=0
        trace=row['selected_file_trace'];assert type(trace) is list
        assert row['filesystem_open_entries']==sum(v['kind']=='FILE_OPEN' for v in trace) and row['forbidden_preopen_refusals']==sum(v['kind']=='FORBIDDEN_BEFORE_OPEN' for v in trace)
        for event in trace:
            assert type(event) is dict and set(event)=={'path','phase','kind'}
            if event['kind']=='FILE_OPEN':assert not forbidden(event['path'])
            else:assert event['kind']=='FORBIDDEN_BEFORE_OPEN' and forbidden(event['path'])
    negative_ok=all(r['gate_pass'] is False and r['callback_entries']==r['filesystem_open_entries']==0 and r['forbidden_preopen_refusals']==(1 if r['name']=='forbidden_path' else 0) for r in negative)
    if positive['gate_pass']:
        assert positive['input_capsule_accepted'] is True and positive['runtime_check_complete'] is True and positive['callback_entries']==1
        paths=sorted([r['path'] for r in profile['runtime_records']+profile['binding_records']]);expected=[]
        for phase in ['BEFORE','AFTER']:expected.extend(dict(path=p,phase=phase,kind='FILE_OPEN') for p in paths)
        assert positive['selected_file_trace']==expected
        value=positive['value'];assert value==callback_record and value['role']==role and value['full_hand_oracle_match'] is True and value['complete_ledgers_identical'] is True and value['projection']==fixture['oracle']
        assert type(value['real_network_attempts']) is int and value['real_network_attempts']==0 and value['PDF_modules_loaded']==[] and value['retained_fixture_SHA256']==fixture['SHA256'] and value['retained_fixture_bytes']==fixture['bytes'] and value['source_bytes']==0
        assert type(value['controlled_open_calls']) is int and value['controlled_open_calls']==(1 if role=='REVIEWED_NETWORK_HTML' else 0)
        if role=='ORDINARY_HTML':assert value['retention'] is None
        else:
            m=value['retention'];assert m['logical_open_calls']==1 and m['body_status']=='COMPLETE' and m['entity']['sha256']==fixture['SHA256'] and m['entity']['retained_bytes']==fixture['bytes'] and m['entity']['complete'] is True
    forecast=True if positive['gate_pass'] and negative_ok and result['controlled_callback_names']==['positive'] else False if positive['input_capsule_accepted'] and positive['runtime_check_complete'] else None
    assert result['forecast_pass'] is forecast
    return dict(role=role,forecast_pass=forecast,complete_context_contract=True,negative_controls=len(negative),positive_callback_entries=positive['callback_entries'],negative_callback_entries=sum(v['callback_entries'] for v in negative),forbidden_filesystem_accesses=0,real_source_GETs=0,PDF_modules_loaded=0)
