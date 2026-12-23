from pathlib import Path
import sys,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E985_io as io
def problem(folder,text='Owned Casebook source code.\n'):
 io.local(folder).mkdir(parents=True,exist_ok=False);p=copy.deepcopy(io.read(io.SOURCE));raw=text.encode()if type(text)is str else text;path=folder+'/owned_source.bin';io.local(path).open('xb').write(raw)
 p['source']=dict(repository_path='Owned/source.Rmd',local_path=path,url='https://owned.invalid/source',bytes=len(raw),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),sha256=hashlib.sha256(raw).hexdigest());return p
def inputs(stem,kind='positive'):
 text={'positive':'Owned Casebook source.\n','negative':'No locator in this owned document.','refusal':'Owned Casebook source.\n','nonpass':b'\xff'}[kind];p=problem(stem,text)
 if kind=='refusal':p['extra']=True
 source=stem+'/source.json';io.write(source,p);c=stem+'/config.json';out=stem+'/run';dest=stem+'/final.json';io.write(c,dict(version='E985_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return c,source,out,dest
def fresh(config,stem,expected=True,fault=''):
 cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E985.py','--owned',config]+([fault]if fault else[]);t=io.owned(cmd,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)is expected;return t
