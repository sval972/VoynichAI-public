from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E871_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if not io.synthetic(out):io.verify();io.assert_permit();assert source==io.REG and out==io.BASE+'/run/'+mode+'.json'
else:assert io.synthetic(source)
if mode=='producer':from tools.E871_producer import analyze
else:from tools.E871_reference import analyze
data=io.inputs(source)
if io.synthetic(out):assert all(io.synthetic(p['source']) for p in data['profiles'])
try:value=analyze(data);ready=True;reason=None
except (ValueError,OSError,UnicodeError,csv.Error) as e:value=None;ready=False;reason=dict(type=type(e).__name__,message=str(e))
assert not any(m in sys.modules for m in ['torch','torchvision','open_clip','timm','numpy','PIL'])
io.write(out,dict(utc=io.now(),mode=mode,source_SHA256=io.sha(source),ready=ready,value=value,reason=reason,no_target_payload_reads_imports_requests=True));print(json.dumps(dict(mode=mode,ready=ready)))
