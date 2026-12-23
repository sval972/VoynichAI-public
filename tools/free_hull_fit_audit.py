"""Aggregate-only check, no access to inputs or parses. Run from project root with -I -B."""
assert __debug__
from pathlib import Path
import json,hashlib
p=Path('results/preparation/phase1/free_hull_fit/summary.json')
data=p.read_bytes()
assert hashlib.sha256(data).hexdigest()=='b9280d8899bf0f6895c31f92e6cea4d920a3c8abe13daa25085f66123b22d05d'
d=json.loads(data)
print(d.pop('resources'))
assert set(d)=={'Fontenay','BnF24432'}
for name,table in d.items():
 print(name)
 assert set(map(int,table))=={149,315,502,1154}
 prev=0
 for n in [149,315,502,1154]:
  a,b=table[str(n)]
  assert a['alphabet']==b['alphabet']>=prev and a['internal'][1]==b['internal'][1]
  prev=a['alphabet']
  assert a['units']==n and a['seams']==[0,0] and n-b['units']==b['seams'][1]
  for r in a,b:
   c=dict(r['basis_by_length'])
   assert r['recovered']==c.get(1,0)<=r['alphabet']
   assert r['all_types']==(r['recovered']==r['alphabet'])== (sum(c.values())==c.get(1,0))
   assert r['planted_verified'] and all(0<=r[k][0]<=r[k][1] for k in ['internal','seams'])
   assert r['compound_uses']>=sum(v for k,v in c.items() if k>1)
   lost=sum(r[k][1]-r[k][0] for k in ['internal','seams'])
   assert r['compound_uses']<=lost and lost>=sum((k-1)*v for k,v in c.items())
   assert (lost==0)==r['all_types']
   print(n,r['units'],r['recovered'],r['alphabet'],r['internal'],r['seams'],r['compound_uses'],len(c),sum(c.values()),max(c),round(100*r['internal'][0]/r['internal'][1],2))
  assert a['recovered']>=b['recovered'] and a['internal'][0]>=b['internal'][0]
