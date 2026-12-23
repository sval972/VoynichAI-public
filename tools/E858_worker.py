from pathlib import Path
import sys,hashlib,json,zipfile,zlib,struct
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E858_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference']
if not io.synthetic(out):io.verify();assert source==io.read(io.REG)['source_path'] and out==io.BASE+'/run/'+mode+'.json'
else:assert io.synthetic(source)
if mode=='producer':from tools.E858_contract import inspect
else:from tools.E858_reference import inspect
raw=io.local(source).read_bytes()
try:value=inspect(raw);ready=True;diagnostic=None
except (ValueError,UnicodeError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
io.write(out,dict(utc=io.now(),mode=mode,source_sha256=hashlib.sha256(raw).hexdigest(),source_bytes=len(raw),ready=ready,value=value,diagnostic=diagnostic,no_code_AST_review_execution_extraction_install_model_or_native=True));print(json.dumps(dict(mode=mode,ready=ready)))
