from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import decode,scalar,owned,WORKER,now
from tools.E841_io import BUNDLED,PDFINFO,RENDERER
BASE='results/E847/v1'
def local(p):
 x=(R/p).resolve()
 if not x.is_relative_to(R):raise ValueError('outside project')
 return x
def read(p):return decode(local(p).read_bytes())
def sha(p):return hashlib.sha256(local(p).read_bytes()).hexdigest()
def write(p,v):
 scalar(v)
 with local(p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2,ensure_ascii=True,allow_nan=False);f.write('\n')
def verify():
 reg=read('data/metadata/E847_preregistration.json');prior=read('results/LR027/validation.json');assert prior['status']=='pass' and prior['PDF_sha256']==reg['source_sha256']==sha(reg['source_path']) and prior['all_text_pages_read']
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E847_'+name+'.json')['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E847_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
