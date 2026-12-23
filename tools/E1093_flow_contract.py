"""Complete owned console flow and process metadata, without source content."""
from datetime import datetime,timezone,timedelta
import math,hashlib
from tools import E1093_io as io
from tools.E1093_validator_A import check as A
from tools.E1093_validator_B import check as B
def complete(e,flow):
    assert type(e) is dict and set(e)=={'tool','args','result'} and e['tool']=='exec_command'
    assert type(e['args']) is dict and e['args']==dict(cmd=io.command(flow),max_output_tokens=2000,yield_time_ms=30000)
    for key in ['max_output_tokens','yield_time_ms']:assert type(e['args'][key]) is int
    r=e['result'];assert type(r) is dict and {'output','exit_code','wall_time_seconds'}<=set(r)<={'chunk_id','exit_code','original_token_count','output','session_id','wall_time_seconds'}
    assert type(r['exit_code']) is int and r['exit_code']==0 and r.get('session_id') is None and type(r['output']) is str
    assert type(r['wall_time_seconds']) in [int,float] and math.isfinite(r['wall_time_seconds']) and r['wall_time_seconds']>=0
    if 'chunk_id' in r:assert type(r['chunk_id']) is str
    if 'original_token_count' in r:assert type(r['original_token_count']) is int and r['original_token_count']>=0
    raw=r['output'].encode('ascii');assert len(raw)<=65536
    return raw
def assess(e,flow):
    try:raw=complete(e,flow)
    except Exception:return dict(status='NOT_READY_COMPLETE_RETURN',profile_match=None,A=None,B=None)
    values=[]
    for check in [A,B]:
        try:value=check(e,flow)
        except Exception:value=None
        values.append(value)
    if values[0] is not None and values[1] is not None:
        assert values[0]==values[1]
        return dict(status='EXPECTED_COMPLETE_PROFILE',profile_match=True,A=values[0],B=values[1])
    if all(x is None for x in values):
        return dict(status='INCOMPATIBLE_COMPLETE_OUTPUT',profile_match=False,A=None,B=None,observed_bytes=len(raw),observed_SHA256=hashlib.sha256(raw).hexdigest())
    return dict(status='VALIDATOR_DISAGREEMENT',profile_match=None,A=values[0],B=values[1])
def process(intent,worker,terminal,clock,flow,fixture_sha,fixture_bytes,freeze_sha,interpreter):
    ctx,mode=io.flow_parts(flow)
    assert intent['flow']==flow and intent['command']==io.command(flow) and intent['freeze_SHA256']==freeze_sha
    assert worker['context']==terminal['context']==ctx and worker['mode']==terminal['mode']==mode
    assert worker['runtime_gate_pass'] is True and worker['one_write_about_to_follow'] is True and terminal['normal_worker_end'] is True
    assert type(worker['pid']) is type(terminal['pid']) is type(worker['parent_pid']) is int and worker['pid']==terminal['pid']>0 and worker['parent_pid']>0
    assert type(terminal['writer_callback_entries']) is int and terminal['writer_callback_entries']==1 and type(terminal['input_bytes_written']) is int and terminal['input_bytes_written']==fixture_bytes
    assert worker['fixture_SHA256']==fixture_sha and type(worker['fixture_bytes']) is int and worker['fixture_bytes']==fixture_bytes and worker['freeze_SHA256']==freeze_sha and worker['interpreter']==interpreter
    ts=[datetime.fromisoformat(x['utc']) for x in [intent,worker,terminal]];assert all(t.tzinfo is not None and t.utcoffset()==timedelta(0) for t in ts)
    finish=datetime.strptime(clock['current_time'],'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc)
    assert ts[0]<=ts[1]<=ts[2]<finish+timedelta(seconds=1)
    return True
