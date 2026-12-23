import hashlib,html,html.parser,html.entities
from tools.E1026_runtime import runtime as base
def runtime():
 paths={r['path']for r in base()}
 for m in [html,html.parser,html.entities]:paths.add(m.__file__.replace('\\','/'))
 return [dict(path=p,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest())for p in sorted(paths)]
