import hashlib,math
from tools import E1093_io as io
def check(envelope,flow):
    ctx,mode=io.flow_parts(flow);s=io.read(io.SPEC);f=io.read('data/metadata/E1093_owned_fixture.json')
    assert type(envelope) is dict and set(envelope)=={'tool','args','result'} and envelope['tool']=='exec_command'
    assert envelope['args']=={'cmd':io.command(flow),'max_output_tokens':2000,'yield_time_ms':30000}
    ret=envelope['result'];assert type(ret) is dict and {'output','exit_code','wall_time_seconds'}<=set(ret)<={'chunk_id','exit_code','original_token_count','output','session_id','wall_time_seconds'}
    assert type(ret['exit_code']) is int and ret['exit_code']==0 and ret.get('session_id') is None and type(ret['output']) is str
    assert type(ret['wall_time_seconds']) in [int,float] and math.isfinite(ret['wall_time_seconds']) and ret['wall_time_seconds']>=0
    for key in ['chunk_id']:
        if key in ret:assert type(ret[key]) is str
    if 'original_token_count' in ret:assert type(ret['original_token_count']) is int and ret['original_token_count']>=0
    raw=io.local(s['fixture']).read_bytes();assert len(raw)==f['bytes'] and hashlib.sha256(raw).hexdigest()==f['SHA256']
    actual=ret['output'].encode('ascii');expected=raw if mode=='BINARY' else raw.replace(b'\n',b'\r\n')
    assert actual==expected
    return dict(flow=flow,context=ctx,mode=mode,profile='BYTE_IDENTICAL_BINARY' if mode=='BINARY' else 'WINDOWS_TEXT_LF_EXPANSION',complete_return=True,output_bytes=len(actual),output_SHA256=hashlib.sha256(actual).hexdigest(),fixture_SHA256=f['SHA256'],source_APIs=0)
