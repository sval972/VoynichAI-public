"""Replay already fitted boundary snapshots and select source groups before JSON decoding."""
from collections import Counter,defaultdict
import json,re
from src.statistics.matched_prediction import BoundaryPredictor

def selected_paragraphs(lines,book):
 needle=json.dumps(book).encode('utf-8');book_pattern=re.compile(br'"book_path"\s*:\s*'+re.escape(needle));tag_pattern=re.compile(br'"tag"\s*:\s*"p"')
 for line in lines:
  if not book_pattern.search(line) or not tag_pattern.search(line):continue
  r=json.loads(line)
  if r['book_path']!=book or r['tag']!='p':raise ValueError('Source group/tag mismatch after prefilter')
  yield r

def restore(snapshot):
 s=snapshot;v=s['vocabulary'];A=s['alphabet_with_unknown'];N=s['fitting_examples']
 if not v or v!=sorted(set(v)) or A!=len(v)+1 or not isinstance(N,int) or N<=0:raise ValueError('Invalid vocabulary/count header')
 yy=s['outcome_counts']
 if len(yy)!=A or any(type(x) is not int or x<0 for x in yy) or sum(yy)!=N or yy[0]!=0:raise ValueError('Invalid outcome counts')
 m=BoundaryPredictor.__new__(BoundaryPredictor);m.vocabulary=v.copy();m.ids={x:i+1 for i,x in enumerate(v)};m.A=A;m.n=N;m.y=Counter({i:n for i,n in enumerate(yy) if n});m.cy=defaultdict(Counter);m.xy=defaultdict(Counter);m.endings=set()
 totals={kind:Counter() for kind in ['controls','edges']}
 for kind in totals:
  dest=m.cy if kind=='controls' else m.xy
  for row in s[kind]:
   c=tuple(row['c'])
   if len(c)!=3 or c[0] not in [1,2,3] or c[1] not in [1,2,3] or c[2] not in [0,1,2]:raise ValueError('Invalid control')
   key=c if kind=='controls' else (row['x'],c)
   pairs=row['outcomes']
   if key in dest or len({p[0] for p in pairs})!=len(pairs) or any(type(i) is not int or not 1<=i<A or type(n) is not int or n<=0 for i,n in pairs):raise ValueError('Invalid sparse counts')
   counts=Counter(dict(pairs))
   if type(row['n']) is not int or row['n']<=0 or sum(counts.values())!=row['n']:raise ValueError('Invalid row count')
   dest[key]=counts;totals[kind].update(counts)
   if kind=='edges':m.endings.add(row['x'])
  if [totals[kind][i] for i in range(A)]!=yy:raise ValueError('Count margins do not conserve outcomes')
 m.cn={c:sum(v.values()) for c,v in m.cy.items()};m.xn={c:sum(v.values()) for c,v in m.xy.items()}
 for c,counts in m.cy.items():
  aggregate=Counter()
  for (x,cc),r in m.xy.items():
   if cc==c:aggregate.update(r)
  if aggregate!=counts:raise ValueError('Edge/control margins disagree')
 if any(c not in m.cy for x,c in m.xy):raise ValueError('Missing control margin')
 if m.snapshot()!=s:raise ValueError('Snapshot is not exact canonical replay')
 return m