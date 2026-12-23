"""Conserved descriptive contributions of saved per-boundary log-loss gains."""
from collections import defaultdict
import math,json

def keytext(key):return json.dumps(key,ensure_ascii=False,separators=(',',':'))
def stats(rows,denominator):
 gains=[r['gain'] for r in rows];total=math.fsum(gains);return dict(n=len(rows),gain_sum=total,positive_sum=math.fsum(g for g in gains if g>0),negative_sum=math.fsum(g for g in gains if g<0),mean=total/len(rows) if rows else None,contribution=total/denominator if denominator else None)
def dimensions(row,focus=False):
 x,y=row['x'],row['y'];d=dict(ending=x,beginning=y,pair=[x,y],context=row['c'],fold=row['fold'])
 if focus:d.update(q_target=y=='q',y_ending=x=='y',y_q_joint=[x=='y',y=='q'])
 return d
def aggregate(rows,focus=False):
 summaries={};cells=[];tops=[]
 for partition in ['ALL','KNOWN']:
  rr=rows if partition=='ALL' else [r for r in rows if r['known_target']];n=len(rr);summaries[partition]=stats(rr,n);buckets=defaultdict(list);keys={}
  for row in rr:
   for dimension,key in dimensions(row,focus).items():
    k=(dimension,keytext(key));keys[k]=key;buckets[k].append(row)
  bydim=defaultdict(list)
  for (dim,kt),values in sorted(buckets.items()):
   cell=dict(partition=partition,dimension=dim,key=keys[dim,kt],**stats(values,n));cells.append(cell);bydim[dim].append(cell)
  for dim,cc in sorted(bydim.items()):
   assert sum(c['n'] for c in cc)==n;assert math.isclose(math.fsum(c['gain_sum'] for c in cc),summaries[partition]['gain_sum'],abs_tol=1e-10)
   tops.append(dict(partition=partition,dimension=dim,cells=sorted(cc,key=lambda c:(-abs(c['gain_sum']),keytext(c['key'])))[:5]))
 return summaries,cells,tops

def unit_label(unit,mapping=None):return dict(unit=unit,spelling=unit if mapping is None else mapping[unit])
