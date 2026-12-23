import hashlib,zipfile,struct,binascii,encodings.cp437,encodings.utf_8
from tools.E1026_runtime import runtime as base
def runtime():
 paths={r['path']for r in base()}
 for m in [zipfile,struct,binascii,encodings.cp437,encodings.utf_8]:
  p=getattr(m,'__file__',None)
  if p:paths.add(p.replace('\\','/'))
 return [dict(path=p,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest())for p in sorted(paths)]
