from pathlib import Path
import sys,json,hashlib
from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
BASE='results/E1054/v1';SPEC='data/metadata/E1054_input_spec.json';REG='data/metadata/E1054_preregistration.json';FREEZE='data/metadata/E1054_code_freeze.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def verify():
 for name in [REG,FREEZE]:
  for p,h in read(name)['bindings'].items():assert sha(p)==h,p
 from tools.E1053_partial_preservation import check
 assert check()
def encoded(row):return(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
def runtime():
 from tools.E1047_lifecycle import runtime as base
 import fractions,math,itertools
 paths={r['path']for r in base()}|{m.__file__.replace('\\','/')for m in [fractions,math,itertools]if getattr(m,'__file__',None)}
 return[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(paths)]
