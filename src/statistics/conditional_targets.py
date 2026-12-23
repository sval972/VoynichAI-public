"""E104 conditional target references for fixed boundary predictors."""
from collections import Counter,defaultdict
from fractions import Fraction
import random,math,hashlib

def expand(snapshot):
 rows=[];v=snapshot['vocabulary']
 for edge in snapshot['edges']:
  for target,n in edge['outcomes']:
   if not 1<=target<=len(v):raise ValueError('Unexpected training unknown')
   rows.extend(dict(x=edge['x'],c=list(edge['c']),y=v[target-1]) for _ in range(n))
 return rows

def permutation(rows,seed):
 rng=random.Random(seed);bins=defaultdict(list)
 for i,r in enumerate(rows):bins[tuple(r['c'])].append(i)
 order=list(range(len(rows)))
 for c in sorted(bins):
  source=bins[c].copy();rng.shuffle(source)
  for a,b in zip(bins[c],source):order[a]=b
 return order

def assign(rows,order):
 if sorted(order)!=list(range(len(rows))):raise ValueError('Not a permutation')
 if any(tuple(rows[i]['c'])!=tuple(rows[j]['c']) for i,j in enumerate(order)):raise ValueError('Context changed')
 return [dict(r,y=rows[j]['y']) for r,j in zip(rows,order)]

def support(rows):
 cells=defaultdict(list)
 for r in rows:cells[tuple(r['c'])].append(r)
 return dict(rows=len(rows),cells=len(cells),multiple_y_cells=sum(len({r['y'] for r in rr})>1 for rr in cells.values()),multiple_y_rows=sum(len(rr) for rr in cells.values() if len({r['y'] for r in rr})>1),multiple_x_y_cells=sum(len({r['y'] for r in rr})>1 and len({r['x'] for r in rr})>1 for rr in cells.values()),multiple_x_y_rows=sum(len(rr) for rr in cells.values() if len({r['y'] for r in rr})>1 and len({r['x'] for r in rr})>1))

def exact_probabilities(model,y,c,x):
 t=model.ids.get(y,0);c=tuple(c);ud=2*model.n+model.A;un=2*model.y[t]+1;cn=model.cy.get(c,{}).get(t,0)*ud+20*un;cd=(model.cn.get(c,0)+20)*ud;en=model.xy.get((x,c),{}).get(t,0)*cd+20*cn;ed=(model.xn.get((x,c),0)+20)*cd
 return dict(U=Fraction(un,ud),CTX=Fraction(cn,cd),EDGE=Fraction(en,ed))

def products(model,rows):
 result={k:Fraction(1) for k in ['U','CTX','EDGE']};counts=Counter((r['x'],tuple(r['c']),r['y']) for r in rows)
 for (x,c,y),n in counts.items():
  for k,p in exact_probabilities(model,y,c,x).items():result[k]*=p**n
 return result

def fraction_hash(x):return hashlib.sha256(f'{x.numerator}/{x.denominator}'.encode()).hexdigest()
def gain(ratio,n):return (math.log2(ratio.numerator)-math.log2(ratio.denominator))/n
