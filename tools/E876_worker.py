from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;destination=(R/out).resolve();synthetic=destination.is_relative_to(R/'results/E876/v1/qualification');prefix=destination.parent/(mode+'_source_cache') if synthetic else R/'cache/E876'/(mode+'_source_cache');assert prefix.is_relative_to(R) and not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
import json,hashlib,tokenize
from tools import E876_io as io
if synthetic:assert io.synthetic(source)
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit()
data=io.inputs(source)
if synthetic:assert io.synthetic(data['source'])
assert io.local(data['source']).stat().st_size==data['source_bytes']<=data['source_cap'];raw=io.local(data['source']).read_bytes();assert len(raw)==data['source_bytes'] and hashlib.sha256(raw).hexdigest()==data['source_SHA256']
if mode=='producer':from tools import E876_static_producer as static,E876_null_producer as null
else:from tools import E876_static_reference as static,E876_null_reference as null
value=dict(version=None,version_error=None,query=None,query_error=None,probe=None,probe_error=None)
try:value['version']=static.analyze(raw,data['source_cap'])
except (ValueError,UnicodeError,SyntaxError,tokenize.TokenError,IndentationError) as e:value['version_error']=dict(type=type(e).__name__,message=str(e))
try:
 if synthetic:r=data['fake_query'];buffer=bytes.fromhex(r['hex']);count=r['count'];error=r['error']
 else:buffer,count,error=null.query()
 qpath=str(destination.parent.relative_to(R)).replace('\\','/')+'/'+mode+'_query_utf16.bin';io.local(qpath).open('xb').write(buffer);query=null.classify(buffer,count,error,data['query_WCHAR_cap']);query['raw_path']=qpath;value['query']=query
except (ValueError,OSError,UnicodeError) as e:value['query_error']=dict(type=type(e).__name__,message=str(e))
if mode=='reference' and value['query']is not None:
 try:
  api=null.Fake(data.get('fake_API',{})) if synthetic else null.Native() if value['query']['mapping_exact'] else None;value['probe']=null.probe(value['query'],api,data['NUL_literal_path'],data['synthetic_null_write_ascii'].encode('ascii'))
  if synthetic:value['probe']['fake_calls']=api.calls
 except (ValueError,OSError,RuntimeError,TypeError) as e:value['probe_error']=dict(type=type(e).__name__,message=str(e))
assert not any(n in sys.modules for n in ['torch','torchvision','open_clip','timm','numpy','PIL','safetensors','sentencepiece','ftfy'])
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=io.sha(source),value=value,SYNTHETIC_SOURCE_FREE_STAGE=synthetic,no_target_imports=True,fresh_source_cache_prefix=str(prefix),source_cache_pyc_count=len(list(prefix.rglob('*.pyc')))));print(json.dumps(dict(mode=mode,complete=True)))
