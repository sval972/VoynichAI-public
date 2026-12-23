from pathlib import Path
import hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar,decode
from tools.E841_io import BUNDLED,PDFINFO
BASE='results/E851/v1';PDF='data/raw/external_articles/E850/book.pdf';XML='data/raw/external_articles/E850/scandata.xml'
FIXTURES=[f'results/E847/v1/qualification/v2/count_{n}.pdf' for n in [20,21,22]]
def synthetic(out):return local(out).is_relative_to(local(BASE+'/qualification'))
def sources(out,pdf,xml):
 if synthetic(out):assert pdf in FIXTURES or local(pdf).is_relative_to(local(BASE+'/qualification'));assert local(xml).is_relative_to(local(BASE+'/qualification'))
 else:assert out==BASE+'/run' and pdf==PDF and xml==XML;verify()
def verify():
 for n in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E851_'+n+'.json')['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E851_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
