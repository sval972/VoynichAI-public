import os
from tools import E1060_io as io
CODE='data/metadata/E1060_capture_code.js.txt'
def link(raw,original,p):
 from datetime import datetime,timedelta
 from tools.E1000_frame_A import parse
 from tools.E1000_frame_B import decode
 if len(raw)>p['raw_cap']or len(original)>p['raw_cap']:return None
 a=parse(raw);b=decode(raw);x=parse(original);y=decode(original);assert io.canonical(a)==io.canonical(b)and io.canonical(x)==io.canonical(y)and type(a)is dict and set(a)=={'index','call_args','started_utc','finished_utc','return_value','tool_raised'}and io.canonical(a['return_value'])==io.canonical(x)and io.canonical(a['call_args'])==io.canonical(p['call'])and type(a['index'])is int and a['index']==0 and type(a['tool_raised'])is bool
 times=[]
 for k in ['started_utc','finished_utc']:
  assert type(a[k])is str;t=datetime.fromisoformat(a[k].replace('Z','+00:00'));assert t.tzinfo is not None and t.utcoffset()==timedelta(0);times.append(t)
 assert times[0]<=times[1];return True
def authorize():
 io.permit();p=io.read(io.SPEC)
 for path in [p['raw'],p['original'],p['capture_receipt'],io.BASE+'/run',io.BASE+'/tool_intent.json']:assert not io.local(path).exists()
 io.local(io.BASE+'/raw').mkdir(exist_ok=False);io.write(io.BASE+'/tool_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),exact_args=p['call'],capture_code=CODE,capture_code_SHA256=io.sha(CODE),raw=p['raw'],original=p['original'],sole_call=True,no_source_or_link_followups=True));print('E1060 sole official-documentation invocation intent issued; no query yet.')
def ready():
 io.permit();g=io.guard('OP_E1060_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');p=io.read(io.SPEC);assert i['creator_pid']==g['worker_pid']and i['exact_args']==p['call']and i['capture_code_SHA256']==io.sha(CODE)==io.read(io.FREEZE)['bindings'][CODE]
 for path in [p['raw'],p['original'],p['capture_receipt'],io.BASE+'/run']:assert not io.local(path).exists()
 print('READY_FOR_SOLE_E1060_CALL; exact frozen orchestration and intent checked; no source files or actor run exists.')
def receipt():
 io.permit();g=io.guard('OP_E1060_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');p=io.read(io.SPEC);assert i['creator_pid']==g['worker_pid']and i['exact_args']==p['call']and i['capture_code_SHA256']==io.sha(CODE);within=all(io.local(p[k]).stat().st_size<=p['raw_cap']for k in ['raw','original']);linked=None
 if within:
  linked=link(io.local(p['raw']).read_bytes(),io.local(p['original']).read_bytes(),p);assert linked is True
 io.write(p['capture_receipt'],dict(utc=io.now(),creator_pid=os.getpid(),intent_SHA256=io.sha(io.BASE+'/tool_intent.json'),raw_path=p['raw'],original_path=p['original'],raw_SHA256=io.sha(p['raw']),original_SHA256=io.sha(p['original']),raw_bytes=io.local(p['raw']).stat().st_size,original_bytes=io.local(p['original']).stat().st_size,within_raw_byte_bounds=within,full_original_value_link_verified=linked,tool_clock_precision_seconds=1,wire_or_provider_bytes_not_attested=True));print('E1060 retained serializations bound; no source prose/private error displayed.')
