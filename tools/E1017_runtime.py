import decimal,fractions,hashlib
import _decimal
from tools.E1012_runtime_v2 import runtime as image_runtime
def runtime():
 entries=image_runtime();paths={e['path'] for e in entries}
 for module in [decimal,fractions,_decimal]:
  path=getattr(module,'__file__',None)
  if path:paths.add(path.replace('\\','/'))
 return [dict(path=p,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest()) for p in sorted(paths)]
