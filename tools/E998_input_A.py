import gzip,hashlib
from tools.E896_common import local
from tools.E844_io import decode
from tools.E997_input_A import read_all as read_text
from tools.E998_input_contract import text_spec

def read_all(s):
 model,keys,frames=read_text(text_spec(s));d=s['inputs']['macro_A'];rows=[];decoded=0;digest=hashlib.sha256()
 with gzip.open(local(d['path']),'rb')as f:
  while True:
   line=f.readline(s['line_cap']+1)
   if not line:break
   if not line.endswith(b'\n')or len(line)>s['line_cap']or len(rows)>=s['record_cap']or decoded+len(line)>s['decoded_cap']:raise ValueError('macro full line/decoded/count frame')
   rows.append(decode(line));digest.update(line);decoded+=len(line)
 pending=sorted({''}|{r['v']for r in model['rules']});rules=[dict(id='ID',u='',v='',w='')]+model['rules'];inverse=[{model['plaintext_alphabet'][u]:c for c,u in enumerate(key)}for key in keys];out=[];counts=[0,0];previous=None
 if len(pending)!=s['expected']['pending_states']or len(rows)!=s['expected']['macro_rows']:raise ValueError('whole cached graph counts')
 for row in rows:
  if type(row)is not dict or set(row)!={'key','pending','word','rule','next_pending','emitted_labels'}or any(type(row[k])is not int for k in ['key','pending','word','rule','next_pending']):raise ValueError('macro integer frame')
  k,p,wi,ri,q=(row[n]for n in ['key','pending','word','rule','next_pending']);letters=row['emitted_labels']
  if not 0<=k<2 or not 0<=p<len(pending)or not 0<=q<len(pending)or not 0<=wi<len(model['words'])or not 0<=ri<len(rules)or type(letters)is not list or len(letters)>32768 or any(type(c)is not int or not 0<=c<len(keys[0])for c in letters):raise ValueError('macro indices')
  word=model['words'][wi];r=rules[ri];stop=len(word)-len(r['u']);prefix=pending[p]
  if stop<len(prefix)or word!=prefix+word[len(prefix):stop]+r['u']or pending[q]!=r['v']:raise ValueError('macro original input/pending equation')
  emitted=word[len(prefix):stop]+r['w']
  if not emitted and not(prefix and not r['v']):raise ValueError('macro zero rank')
  if any(c not in inverse[k]for c in emitted)or letters!=[inverse[k][c]for c in emitted]:raise ValueError('macro original emission/key equation')
  value=(k,p,wi,ri,q,tuple(letters))
  if previous is not None and value<=previous:raise ValueError('macro complete order/uniqueness')
  previous=value;counts[k]+=1;out.append(value)
 if counts!=s['expected']['macro_edges_by_key']:raise ValueError('macro key partition')
 frames['macro']=dict(raw_bytes=d['bytes'],raw_SHA256=d['sha256'],decoded_bytes=decoded,decoded_SHA256=digest.hexdigest(),records=len(rows));return model,keys,frames,pending,out
