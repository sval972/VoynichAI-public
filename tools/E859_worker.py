from pathlib import Path
import sys,json,hashlib,zipfile,zlib,struct
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E859_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference']
if not io.synthetic(out):
 io.verify();assert source==io.read(io.REG)['source_path'] and out==io.BASE+'/run/'+mode+'.json';reg=io.read(io.REG);fixed=reg['fixed_modules'];rows=io.read('results/E858/v1/independent_audit.json')['projection']['members']
else:
 assert io.synthetic(source);spec=io.read(source+'.spec.json');fixed=spec['fixed'];rows=spec['rows']
if mode=='producer':from tools.E859_contract import inspect
else:from tools.E859_reference import inspect
raw=io.local(source).read_bytes()
try:value=inspect(raw,rows,fixed);ready=True;diagnostic=None
except (ValueError,UnicodeError,SyntaxError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
io.write(out,dict(utc=io.now(),mode=mode,source_sha256=hashlib.sha256(raw).hexdigest(),source_bytes=len(raw),ready=ready,value=value,diagnostic=diagnostic,no_package_execution_install_network_weights_model_native=True));print(json.dumps(dict(mode=mode,ready=ready)))
