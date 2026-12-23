import hashlib,urllib.request,urllib.error,urllib.parse,http.client,ssl,_ssl,email.message,email.generator,email.policy
from tools.E1013_lifecycle import runtime as base
def runtime():
 paths={r['path'] for r in base()}
 for module in [urllib.request,urllib.error,urllib.parse,http.client,ssl,_ssl,email.message,email.generator,email.policy]:paths.add(module.__file__.replace('\\','/'))
 return [dict(path=p,sha256=hashlib.sha256(open(p,'rb').read()).hexdigest()) for p in sorted(paths)]
