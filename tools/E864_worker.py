from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E864_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if not io.synthetic(out):io.verify();assert source==io.read(io.REG)['source_path'] and out==io.BASE+'/run/'+mode+'.json'
else:assert io.synthetic(source)
if mode=='producer':
 assert sys.version_info[:2]==(3,12)
 from tools.E864_contract import inspect,ORDER
 if not io.synthetic(out):assert [list(t) for t in ORDER]==io.read(io.BASE+'/target_tags.json')['tags']
else:
 assert 'packaging'not in sys.modules
 from tools.E864_reference import inspect
try:value=inspect(io.local(source).read_bytes());ready=True;diagnostic=None
except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
if mode=='reference':assert 'packaging'not in sys.modules
assert not any(n in sys.modules for n in ['safetensors','open_clip','torch','torchvision'])
io.write(out,dict(utc=io.now(),mode=mode,source_sha256=io.sha(source),source_bytes=io.local(source).stat().st_size,ready=ready,value=value,diagnostic=diagnostic,tooling_packaging_import_allowed_producer_only=mode=='producer',no_request_package_bytes_install_model_or_native=True));print(json.dumps(dict(mode=mode,ready=ready)))
