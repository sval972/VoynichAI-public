import copy
from tools import E1047_io as io
PROSE=b'OWNED UJI Pen Characters Version2.\r\nX and Y use positional units, with a top-left origin.\nNo pressure or timing is recorded.\n'
def bind(root,raw=PROSE,other=None):
 io.local(root).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SPEC));p['inputs']={}
 for role,body in [('A',raw),('B',raw if other is None else other)]:
  path=root+'/'+role+'_owned.bin';io.local(path).open('xb').write(body);p['inputs'][role]=dict(path=path,bytes=len(body),SHA256=io.sha(path),source_index=0)
 return p
