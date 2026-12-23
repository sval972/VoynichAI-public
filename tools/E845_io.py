from pathlib import Path
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import decode,scalar,owned,WORKER,now
BASE='results/E845/v1'
def local(p):
 x=(R/p).resolve()
 if not x.is_relative_to(R):raise ValueError('outside project')
 return x
def read(p):return decode(local(p).read_bytes())
def parameters(p):
 value=read(p)
 if 'book_path' not in value:
  assert value['source_book_role']=='E115FITbook3';value={**value,'book_path':read('data/metadata/E844_preregistration.json')['book_path']}
 return value
def sha(p):return hashlib.sha256(local(p).read_bytes()).hexdigest()
def write(p,v):
 scalar(v)
 with local(p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2,ensure_ascii=True,allow_nan=False);f.write('\n')
def verify():
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E845_'+name+'.json')['bindings'].items():assert sha(p)==h,p
 for x in read('data/metadata/E845_code_freeze.json')['runtime_files']:
  assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
