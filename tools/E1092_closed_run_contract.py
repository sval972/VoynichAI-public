"""Recheck complete result/ledger/process linkage without source PDF APIs."""
import json
from tools import E1092_io as io
from tools.E1092_driver import validate
def check(a,g,count):
    assert type(count) is int and count>=3
    assert type(g['worker_returncode']) is int and g['worker_returncode']==0 and g['stop_reason'] is None and g['storage_events']==[]
    assert g['script']=='tools/run_E1092_final_OP.py' and type(g['worker_pid']) is int and g['worker_pid']>0
    assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['all_owned_children_ended'] is True and a['source_identity_after'] is True and type(a['usable']) is bool
    assert io.verify_map(a['bindings'])
    assert type(a['actors']) is list and [v['role'] for v in a['actors']]==['A','B']
    for actor in a['actors']:
        assert actor['success'] is True
        t=io.read(actor['terminal']);v=io.read(actor['result']);link=v['ledger'];ledger=io.read(link['path'])
        assert type(t['returncode']) is int and t['returncode']==0 and t['child_ended'] is True and t['timeout'] is False
        assert type(t['parent_pid']) is type(v['parent_pid']) is int and t['parent_pid']==v['parent_pid']==g['worker_pid']
        assert type(t['child_pid']) is type(v['pid']) is int and t['child_pid']==v['pid']>0 and v['role']==actor['role']
        assert t['command'][0]==io.read(io.SPEC)['BUNDLED'] and t['command'][4]==str(io.R/'tools/E1092_worker.py') and t['command'][5]==actor['role']
        assert link['path'] in a['bindings'] and io.sha(link['path'])==link['SHA256']==a['bindings'][link['path']]
        for key in ['status','runtime_gate_pass','reader_callback_entries']:assert type(v[key]) is type(ledger[key]) and v[key]==ledger[key]
        assert type(v['runtime_gate_pass']) is bool and type(v['reader_callback_entries']) is int and v['reader_callback_entries']==(1 if v['runtime_gate_pass'] else 0)
        assert v['status'] in ['COMPLETE','CONTRACT_REFUSAL','RUNTIME_GATE_REFUSAL'] and v['runtime_gate_pass'] is (v['status']!='RUNTIME_GATE_REFUSAL')
        assert json.dumps(v['projection'],sort_keys=True,allow_nan=False)==json.dumps(ledger['projection'],sort_keys=True,allow_nan=False)
        if a['usable']:
            assert v['status']=='COMPLETE';validate(v['projection'],actor['role'],count)
            w=next(x for x in a['witnesses'] if x['reader']==actor['role'])
            assert set(w)==set(v['projection'])|{'reader'} and all(w[k]==x and type(w[k]) is type(x) for k,x in v['projection'].items())
    if a['usable']:assert a['page_count']==count and len(a['witnesses'])==2
    else:assert a['witnesses'] is None and a['page_count'] is None
    return True
