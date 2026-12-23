from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write
def project(e,call,index):
 if type(e)!=dict or type(e.get('index'))!=int or e['index']!=index or e.get('call_args')!=call:raise ValueError('identity')
 a=e.get('started_utc');b=e.get('finished_utc')
 if type(a)!=str or type(b)!=str or b<a:raise ValueError('time')
 v=e['return_value'];n=len(json.dumps(v,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf-8'))
 if n>2**21:raise ValueError('size')
 if type(v)==str:mode='STRING';s=v
 elif type(v)==dict and type(v.get('content'))==list:
  texts=[]
  for c in v['content']:
   if type(c)==dict and c.get('type')=='text'and type(c.get('text'))==str:texts.append(c['text'])
  mode='ORDERED_TEXT_BLOCKS';s='\n'.join(texts)
 else:mode='CANONICAL_JSON';s=json.dumps(v,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))
 win=s[0:8000]
 return {'index':index,'URL':call['open'][0]['ref_id'],'representation':mode,'full_representation_scalars':len(s),'window_scalars':len(win),'unread_remainder_scalars':len(s)-len(win),'window':win,'serialized_return_bytes':n,'tool_exception_recorded':e.get('tool_raised')is True,'window_UTF8_SHA256':hashlib.sha256(win.encode('utf-8')).hexdigest()}
if __name__=='__main__':
 plan=json.loads(local(sys.argv[1]).read_bytes().decode('utf8'));rows=[];bindings={}
 for i,p in enumerate(sys.argv[3:]):
  h=hashlib.sha256();chunks=[]
  with local(p).open('rb')as f:
   while True:
    x=f.read(8191)
    if not x:break
    h.update(x);chunks.append(x)
  bindings[p]=h.hexdigest();rows.append(project(json.loads(b''.join(chunks).decode('utf8')),plan['calls'][i],i))
 write(sys.argv[2],dict(windows=rows,raw_bindings=bindings))
