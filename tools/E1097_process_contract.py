"""Independent complete persisted-record and externally captured process links."""
from datetime import datetime,timedelta
from tools import E1097_io as io
from tools.E1097_json_contract import decode
from tools.E1097_validator_A import check as A
from tools.E1097_validator_B import check as B
from tools.E1097_oracle import expected
from tools.E1084_context import validate_capture

def check(mode,overrides=None):
    assert mode in ['OWNED','MEASURED'];root=io.BASE+'/'+mode;manifest=io.OWNED if mode=='OWNED' else io.FREEZE
    overrides={} if overrides is None else overrides
    def get(path):return overrides[path] if path in overrides else io.read(path)
    gp='logs/storage_resume_2026_10_03/OP_E1097_'+mode.lower()+'_whole_worker_v1_guard.json';g=get(gp);assert type(g['worker_returncode']) is int and g['worker_returncode']==0 and g['stop_reason'] is None and g['storage_events']==[]
    plan=get('data/metadata/E1097_'+mode.lower()+'_tool_arguments.json');chain=get(root+'/original_tool_chain.json');assert validate_capture(chain,plan) and g['script']=='tools/run_E1097_'+mode.lower()+'_OP.py'
    intent=get(root+'_intent.json');r=get(root+'/result.json');t=get(root+'/worker_terminal.json');record=get(root+'/record.json');assert A(record,expected(mode)) and B(record,expected(mode))
    assert type(r['primary']) is bool and r['primary'] is True and r['complete'] is True and t['normal_worker_end'] is True and r['mode']==intent['mode']==mode
    ids=[intent['pid'],r['pid'],t['pid'],g['worker_pid']];assert all(type(v) is int and v>0 for v in ids) and len(set(ids))==1 and type(r['parent_pid']) is int and r['parent_pid']==intent['parent_pid']>0
    assert r['manifest_SHA256']==intent['manifest_SHA256']==io.sha(manifest) and r['profile_SHA256']==intent['profile_SHA256']==io.sha(io.PROFILE) and intent['manifest']==manifest
    ts=[datetime.fromisoformat(v.replace('Z','+00:00')) for v in [g['started_utc'],intent['utc'],r['utc'],t['utc'],g['finished_utc']]];assert all(v.tzinfo is not None and v.utcoffset()==timedelta(0) for v in ts) and all(a<=b for a,b in zip(ts,ts[1:]))
    assert t['result_SHA256']==io.sha(root+'/result.json') and t['record_SHA256']==io.sha(root+'/record.json') and io.sha(root+'/retained_entity.bin')==io.read('data/metadata/E1097_fixture.json')['SHA256']
    gate=r['gate'];assert gate['gate_pass'] is gate['input_capsule_accepted'] is gate['runtime_check_complete'] is True and type(gate['callback_entries']) is int and gate['callback_entries']==1 and gate['private_error_class'] is None and type(gate['forbidden_preopen_refusals']) is int and gate['forbidden_preopen_refusals']==0
    profile=io.read(io.PROFILE)['profile'];paths=sorted(x['path'] for x in profile['runtime_records']+profile['binding_records']);trace=[dict(path=p,phase=phase,kind='FILE_OPEN') for phase in ['BEFORE','AFTER'] for p in paths];assert gate['selected_file_trace']==trace and type(gate['filesystem_open_entries']) is int and gate['filesystem_open_entries']==len(trace)
    v=gate['value'];want=dict(tuple_array_inequality_reproduced_on_invented_response=True,complete_persistence_with_explicit_boundary=True,whole_hand_oracle_match=True,record=root+'/record.json',record_SHA256=io.sha(root+'/record.json'),record_bytes=io.local(root+'/record.json').stat().st_size,real_source_GETs=0,real_network_attempts=0,no_original_cause_or_regrade_claim=True)
    assert A(v,want) and B(v,want);return dict(mode=mode,primary=True,pid=r['pid'],complete_hand_oracle=True,full_persistence_and_terminal_links=True,source_GETs=0,selected_runtime_files=len(profile['runtime_records']),selected_project_files=len(profile['binding_records']))
