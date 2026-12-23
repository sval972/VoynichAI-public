from pathlib import Path
import hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar,decode
BASE='results/E848/v1';SOURCE='data/raw/external_methods/LR156/00_entity.bin'
def verify():
 for n in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E848_'+n+'.json')['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E848_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
