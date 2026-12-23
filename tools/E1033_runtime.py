import hashlib,ipaddress,re,string,urllib.parse
from tools.E1026_runtime import runtime as base
def runtime():
 paths={v['path']for v in base()}
 for m in [ipaddress,re,string,urllib.parse]:
  p=getattr(m,'__file__',None)
  if p:paths.add(p.replace('\\','/'))
 return [dict(path=p,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest())for p in sorted(paths)]
