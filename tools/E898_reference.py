from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write
from tools.E897_reference import project as old_project
def project(e,call,index=0):
 out=old_project(e,call,index);v=e['return_value']
 if type(v)==str:s=v
 elif type(v)==dict and type(v.get('content'))==list:
  ss=[]
  for c in v['content']:
   if type(c)==dict and c.get('type')=='text'and type(c.get('text'))==str:ss.append(c['text'])
  s='\n'.join(ss)
 else:s=json.dumps(v,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':'))
 cut=s[0:16000];out['window']=cut;out['window_scalars']=len(cut);out['unread_remainder_scalars']=len(s)-len(cut);out['window_UTF8_SHA256']=hashlib.sha256(cut.encode('utf8')).hexdigest();return out
if __name__=='__main__':
 h=hashlib.sha256();parts=[]
 with local(sys.argv[2]).open('rb')as f:
  while True:
   b=f.read(8191)
   if not b:break
   h.update(b);parts.append(b)
 plan=json.loads(local(sys.argv[1]).read_bytes().decode('utf8'));e=json.loads(b''.join(parts).decode('utf8'));write(sys.argv[3],dict(window=project(e,plan['calls'][0]),raw_SHA256=h.hexdigest()))
