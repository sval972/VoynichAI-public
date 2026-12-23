from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E856_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference']
if not io.synthetic(out):assert source=='ACTUAL_REGISTERED_INPUTS' and out==io.BASE+'/run/'+mode+'.json';io.verify()
bundle=io.read(source) if source!='ACTUAL_REGISTERED_INPUTS' else io.bundle()
if mode=='producer':from tools.E856_contract import compile,canonical_hash
else:from tools.E856_reference import compile,canonical_hash
try:value=compile(bundle);ready=True;diagnostic=None
except (ValueError,KeyError,TypeError,IndexError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
io.write(out,dict(utc=io.now(),mode=mode,source=source,source_sha256=io.sha(source) if source!='ACTUAL_REGISTERED_INPUTS' else io.sha(io.REG),ready=ready,value=value,canonical_design_sha256=canonical_hash(value) if ready else None,diagnostic=diagnostic,no_pixel_decode_or_model_execution=True));print(json.dumps(dict(mode=mode,ready=ready)))
