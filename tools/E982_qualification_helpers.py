from pathlib import Path
import sys,zipfile,io as memory,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E982_io as io

def archive(entries=None,method=8):
 if entries is None:entries=[('Owned A.txt',b'owned bytes one\n'),('Owned B.txt',b'123456789')]
 b=memory.BytesIO()
 with zipfile.ZipFile(b,'w',compression=method)as z:
  for name,raw in entries:z.writestr(name,raw)
 return b.getvalue()

def problem(path,count=2,**edits):
 v=copy.deepcopy(io.read(io.SOURCE));v.update(archive_path=path,archive_SHA256=io.sha(path),expected_members=count);v.update(edits);return v

def inputs(stem,kind='positive'):
 io.local(stem).mkdir(parents=True,exist_ok=False);raw=archive();source=stem+'/source.json';ap=stem+'/owned.zip';io.local(ap).open('xb').write(raw);v=problem(ap)
 if kind=='negative':
  # Well-formed provided-member-count failure, distinct from contract refusal.
  v['expected_members']=3
 if kind=='refusal':v['extra']=True
 if kind=='count':v['expected_members']=1
 io.write(source,v);c=stem+'/config.json';out=stem+'/run';dest=stem+'/final.json';io.write(c,dict(version='E982_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return c,source,out,dest

def fresh(config,stem,expected=True,fault=''):
 cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E982.py','--owned',config]+([fault]if fault else[])
 t=io.owned(cmd,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)is expected;return t
