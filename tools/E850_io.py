from pathlib import Path
import hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar,decode
BASE='results/E850/v1';RAW='data/raw/external_articles/E850'
def synthetic(out):return local(out).is_relative_to(local(BASE+'/qualification'))
def verify():
 for n in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E850_'+n+'.json')['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E850_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
