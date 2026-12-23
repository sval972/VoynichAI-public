"""Independent scalar/newline scan, no text-mode normalization or bytes.replace."""
import hashlib,math
from tools import E1093_io as io
def check(e,flow):
    assert type(flow) is str and flow in ['controller_TEXT','controller_BINARY','bundled_TEXT','bundled_BINARY']
    parts=flow.split('_');ctx=parts[0];mode=parts[1]
    assert type(e) is dict and len(e)==3 and sorted(e)==['args','result','tool'] and e['tool']=='exec_command'
    args=e['args'];assert type(args) is dict and sorted(args)==['cmd','max_output_tokens','yield_time_ms'] and type(args['cmd']) is str and args['cmd']==io.command(flow)
    assert type(args['max_output_tokens']) is int and args['max_output_tokens']==2000
    assert type(args['yield_time_ms']) is int and args['yield_time_ms']==30000
    r=e['result'];assert type(r) is dict
    for key in r:assert key in ('chunk_id','exit_code','original_token_count','output','session_id','wall_time_seconds')
    assert type(r['exit_code']) is int and not r['exit_code'] and ('session_id' not in r or r['session_id'] is None)
    assert type(r['output']) is str and type(r['wall_time_seconds']) in (float,int) and math.isfinite(r['wall_time_seconds']) and r['wall_time_seconds']>=0
    if 'chunk_id' in r:assert type(r['chunk_id']) is str
    if 'original_token_count' in r:assert type(r['original_token_count']) is int and r['original_token_count']>=0
    f=io.read('data/metadata/E1093_owned_fixture.json');oracle=f['hand_binary_scalar_oracle'];assert type(oracle) is list and all(type(n) is int and 0<=n<128 for n in oracle)
    assert len(oracle)==f['bytes'] and hashlib.sha256(bytes(oracle)).hexdigest()==f['SHA256']
    want=[]
    for n in oracle:
        if mode=='TEXT' and n==10:want.append(13)
        want.append(n)
    actual=[ord(c) for c in r['output']];assert all(n<128 for n in actual) and len(actual)==len(want)
    for i,n in enumerate(want):assert actual[i]==n
    out=bytes(actual)
    return dict(flow=flow,context=ctx,mode=mode,profile='BYTE_IDENTICAL_BINARY' if mode=='BINARY' else 'WINDOWS_TEXT_LF_EXPANSION',complete_return=True,output_bytes=len(actual),output_SHA256=hashlib.sha256(out).hexdigest(),fixture_SHA256=f['SHA256'],source_APIs=0)
