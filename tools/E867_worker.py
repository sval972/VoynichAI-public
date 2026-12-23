from pathlib import Path
import sys,json,zipfile,zlib,struct
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E867_io as io
mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if not io.synthetic(out):io.verify();io.assert_launch_permit();assert source==io.REG and out==io.BASE+'/run/'+mode+'.json'
else:assert io.synthetic(source)
if mode=='producer':
 assert sys.version_info[:2]==(3,13)
 from tools.E867_contract import inspect
else:
 assert sys.version_info[:2]==(3,12)
 from tools.E867_reference import inspect
profiles=io.read(source)['profiles'];assert len(profiles)==6 and [p['index'] for p in profiles]==list(range(6));records=[]
for p in profiles:
 if io.synthetic(out):assert io.synthetic(p['source_path'])
 raw=io.local(p['source_path']).read_bytes();assert len(raw)==p['expected_size'] and io.sha(p['source_path'])==p['expected_SHA256']
 try:value=inspect(raw,p);ready=True;diagnostic=None
 except (ValueError,UnicodeError,zipfile.BadZipFile,zlib.error,struct.error,NotImplementedError) as e:value=None;ready=False;diagnostic=dict(type=type(e).__name__,message=str(e))
 records.append(dict(index=p['index'],source_path=p['source_path'],source_SHA256=io.sha(p['source_path']),source_bytes=len(raw),ready=ready,value=value,diagnostic=diagnostic))
assert not any(n in sys.modules for n in ['timm','ftfy','huggingface_hub','sentencepiece','safetensors','wcwidth','torch','open_clip','packaging'])
io.write(out,dict(utc=io.now(),mode=mode,profiles_SHA256=io.sha(source),records=records,no_target_tooling_imports_code_review_extraction_install_model_native=True));print(json.dumps(dict(mode=mode,ready_count=sum(r['ready'] for r in records))))
