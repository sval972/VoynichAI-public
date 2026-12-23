"""Numeric receipts only. Does not import or open a reader, codebook, or source."""
assert __debug__
from pathlib import Path
import json,hashlib
root=Path('results/preparation/phase1/ordered_hull_latin')
data=(root/'summary.json').read_bytes()
assert hashlib.sha256(data).hexdigest()=='1794b4ff37139db5150349b678440cd8235d04f6f6f52c81746c86e73dd31d76'
rows=json.loads(data)
seal=json.loads((root/'calls.json').read_bytes())
assert rows['calls']==seal['calls'] and seal['count']==len(rows['rows'])==12
print(rows['calls'])
sizes={}
for i,r in enumerate(rows['rows']):
 assert r['n']==[12,48,149,315,502,1154][i//2] and r['negative']==bool(i%2)
 for label in ('EXO','LEV'):
  g=r[label]
  assert g['novel_types']==sum(g['hull'])==sum(g['whole'])
  assert sizes.setdefault(label,g['repeated_types']+g['novel_types'])==g['repeated_types']+g['novel_types']
  assert g['added']==g['hull'][0]-g['whole'][0]
  assert (r['accepted'] or g['hull'][:2]==[0,0]) and (i%2 or g['hull'][1]==0)
  print(r['n'],r['train_types'],i%2,int(r['accepted']),label,g['repeated_types'],g['repeated_positions'],g['novel_types'],g['hull'],g['whole'],g['added'])
print(sizes)
assert all(len([r for r in rows['rows'] if not r['negative'] and r['n']<=315 and r[k]['added']>=10])==1 for k in ('EXO','LEV'))
from pathlib import Path
import json,hashlib
root=Path('results/preparation/phase1/unordered_hull_latin')
data=(root/'summary.json').read_bytes()
assert hashlib.sha256(data).hexdigest()=='798561b5f51f265336aa5e2c6a18a249ba643d0fde92513a254697ef8319b7ee'
rows=json.loads(data)
seal=json.loads((root/'calls.json').read_bytes())
assert rows['calls']==seal['calls'] and seal['count']==len(rows['rows'])==8
print(rows['calls'])
paired=json.loads((root.parent/'ordered_hull_latin/summary.json').read_bytes())['rows']
for i,r in enumerate(rows['rows']):
 assert r['n']==[149,315,502,1154][i//2] and r['negative']==bool(i%2)
 prior=paired[i//2*2+4]
 assert prior['n']==r['n'] and prior['train_types']==r['train_types']
 m=r['meta']
 print(r['n'],r['train_types'],r['negative'],m)
 if m['state']=='verified':
  assert m['base_words']<=m['single_words']<=r['train_types']
  assert m['base_units']<=m['single_units']<=m['units']
 for label in ('EXO','LEV'):
  g=r[label]
  assert g['novel_types']==sum(g['refined'])==sum(g['shape'])==prior[label]['novel_types']
  assert g['paired_correct']==prior[label]['hull'][0]
  assert g['extra']==g['refined'][0]-g['shape'][0]>=0
  assert (m['state']=='verified' or g['refined'][:2]==[0,0]) and (i%2 or g['refined'][1]==0)
  print(label,g['repeated_types'],g['novel_types'],g['refined'],g['shape'],g['extra'],g['paired_correct'])

assert all(r['meta']['state']=='verified' for r in rows['rows'] if not r['negative'])
for n in [149,315]:
 r=next(r for r in rows['rows'] if r['n']==n and not r['negative'])
 assert all(r[k]['refined'][0]<10 for k in ('EXO','LEV'))
print('aggregate checks passed')
