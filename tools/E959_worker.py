from pathlib import Path
import sys,os,gzip,json,hashlib,itertools
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
role,source,dest,mode=sys.argv[1:];assert role in ['A','B']and mode in ['actual','qualification']
if mode=='actual':io.permit();assert source=='data/metadata/E959_main_spec.json'and dest==io.BASE+'/run/'+role+'.json'
else:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,dest])
before=io.sha(source);spec=io.read(source);result=None
try:
 if type(spec)is not dict:raise ValueError('spec dictionary')
 if mode=='qualification'and spec.get('version')=='E959_GRID_V1'and type(spec.get('max_n'))is int and spec['max_n']>3:raise ValueError('qualification grid cap')
 if role=='A':
  from tools.E959_bounds_A import cases,solve
 else:
  from tools.E959_bounds_B import cases,solve
 iterator=iter(cases(spec));first=next(iterator);rows=dest.removesuffix('.json')+'.rows.jsonl.gz';h=hashlib.sha256();count=visits=0;states={};signs={};rawbytes=0
 with io.local(rows).open('xb')as raw:
  with gzip.GzipFile(fileobj=raw,mode='wb',filename='',mtime=0,compresslevel=6)as stream:
   for c in itertools.chain([first],iterator):
    value=solve(c);line=json.dumps(dict(case_id=count,input=c,output=value),sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')+b'\n';stream.write(line);h.update(line);rawbytes+=len(line);count+=1;visits+=1<<(len(c['scores'])-1);states[value['status']]=states.get(value['status'],0)+1;key=str(value['robust_sign']);signs[key]=signs.get(key,0)+1
 result=dict(rows_path=rows,compressed_SHA256=io.sha(rows),logical_SHA256=h.hexdigest(),logical_bytes=rawbytes,questions=count,reference_mask_visits=visits if role=='B'else None,status_counts=states,robust_sign_counts=signs);status='COMPLETE'
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,StopIteration):status='REFUSED'
assert io.sha(source)==before;io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),source_SHA256=before,status=status,result=result));print('E959 source-free actor ended; bounded owned artifacts retained.')
