"""Synthetic-only independent reference arithmetic and exact-definition extraction."""
import ast,math,itertools,random
from collections import Counter
import numpy as np
NAMES=('TrigramLM','class_arrays','attack','heldout_bits','scrambled','match_index')
STREAM='abacabadabacaba'.replace('d','c')*7
LINES=[[0,1,0,1,1,0,1],[1,0,1,0,0,1],[0,1,2,0,2,1,0],[2,1,0,2,1,2],[0,3,1,2,3,0,2,1],[3,2,0,1,3,1]]
def extract(source):
 tree=ast.parse(source);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in NAMES]
 assert tuple(n.name for n in nodes)==NAMES
 for n in nodes:
  assert not any(isinstance(v,(ast.Import,ast.ImportFrom)) for v in ast.walk(n))
  assert not any(isinstance(v,ast.Call) and isinstance(v.func,ast.Name) and v.func.id in ('open','eval','exec','compile','__import__') for v in ast.walk(n))
 ns=dict(np=np,math=math,random=random,Counter=Counter)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'<E070 selected exact definitions>','exec'),ns)
 return ns,nodes

def reference_lm(stream,max_alpha=28):
 counts=Counter(stream);alpha=sorted(sorted(counts,key=lambda c:-counts[c])[:max_alpha]);ids=[alpha.index(c) for c in stream if c in alpha];A=len(alpha)
 c1=Counter(ids);c2=Counter(zip(ids,ids[1:]));c3=Counter(zip(ids,ids[1:],ids[2:]));p={}
 for a,b,c in itertools.product(range(A),repeat=3):
  p1=(c1[c]+.5)/(len(ids)+.5*A)
  p2=(c2[b,c]+.5)/(sum(n for (x,y),n in c2.items() if x==b)+.5*A)
  p3=(c3[a,b,c]+.5)/(max(sum(n for (x,y,z),n in c3.items() if x==a and y==b),1e-9)+.5*A)
  p[a,b,c]=.1*p1+.3*p2+.6*p3
 return alpha,p

def triples(lines,mapping,parity,delete_unknown=True):
 out=[]
 for i,line in enumerate(lines):
  if i%2!=parity or len(line)<3:continue
  if delete_unknown:
   ids=[mapping[x] for x in line if x in mapping];out.extend(zip(ids,ids[1:],ids[2:]))
  else:
   out.extend(tuple(mapping[x] for x in row) for row in zip(line,line[1:],line[2:]) if all(x in mapping for x in row))
 return out

def score(rows,mapping,prob):return sum(math.log2(prob[tuple(mapping[x] for x in row)]) for row in rows)/len(rows)
def mappings(m,A):return [p for p in itertools.product(range(A),repeat=m) if max(Counter(p).values())<=math.ceil(m/A)]
def neighbors(mapping,A):
 out=set();m=len(mapping);cap=math.ceil(m/A)
 for i in range(m):
  for a in range(A):
   p=list(mapping);p[i]=a
   if max(Counter(p).values())<=cap:out.add(tuple(p))
  for j in range(i+1,m):p=list(mapping);p[i],p[j]=p[j],p[i];out.add(tuple(p))
 out.discard(tuple(mapping));return sorted(out)
def finite(value):return float(value) if math.isfinite(value) else None
