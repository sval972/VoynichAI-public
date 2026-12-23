import copy
from tools import E1053_io as io
GOOD=b'<html><body><a href="/src/2609.20835v1/anc/Algorithm.py">OWNED</a></body></html>'
def bind(root,raw=GOOD,other=None):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));p['inputs']={}
 for role,body in [('A',raw),('B',raw if other is None else other)]:
  path=root+'/'+role+'_owned.bin';io.local(path).open('xb').write(body);p['inputs'][role]=dict(path=path,bytes=len(body),SHA256=io.sha(path))
 return p
