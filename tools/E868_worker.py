from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E868_io as io
from tools.E868_tooling import load
from tools.E868_inputs import load_actual,digest
mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if not io.synthetic(out):io.verify();io.assert_launch_permit();assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';data=load_actual(mode)
else:assert io.synthetic(source);data=io.read(source)['inputs']
assert sys.version_info[:2]==((3,12) if mode=='producer' else (3,13));tooling=load(mode)
if mode=='producer':from tools.E868_contract import inspect
else:from tools.E868_reference import inspect
try:value=inspect(data,tooling);ready=True;diagnostic=None
except (ValueError,UnicodeError,RecursionError,OverflowError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
assert not any(n in sys.modules for n in ['timm','ftfy','huggingface_hub','sentencepiece','safetensors','wcwidth','torch','open_clip','torchvision','numpy','PIL'])
io.write(out,dict(utc=io.now(),mode=mode,source_SHA256=io.sha(source),inputs_SHA256=digest(data),ready=ready,value=value,diagnostic=diagnostic,tooling_version='26.3' if mode=='producer' else '24.2',no_target_imports_install_request_model_native=True));print(json.dumps(dict(mode=mode,ready=ready)))
