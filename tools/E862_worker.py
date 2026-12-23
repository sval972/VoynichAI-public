from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E862_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference']
if not io.synthetic(out):io.verify();assert source==io.read(io.REG)['source_path'] and out==io.BASE+'/run/'+mode+'.json';prior=io.read('results/LR162/v1/independent_audit.json')['analyses'][4]['projection']
else:assert io.synthetic(source);prior=io.read(source+'.prior.json')
if mode=='producer':from tools.E862_contract import inspect
else:from tools.E862_reference import inspect
try:value=inspect(io.local(source).read_bytes(),prior);ready=True;diagnostic=None
except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
io.write(out,dict(utc=io.now(),mode=mode,source_sha256=io.sha(source),source_bytes=io.local(source).stat().st_size,ready=ready,value=value,diagnostic=diagnostic,no_request_alternative_selection_package_runtime_model_or_native=True));print(json.dumps(dict(mode=mode,ready=ready)))
