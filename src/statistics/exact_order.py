"""E049 exact order constraints; no fitted alphabet or language model."""
from collections import deque
import heapq

def inspect_word(units):
 if not units:raise ValueError('Nonempty word required')
 if any(not isinstance(u,str) or not u for u in units):raise ValueError('Nonempty unit labels required')
 runs=[]
 for u in units:
  if not runs or runs[-1]!=u:runs.append(u)
 edges=[dict(a=a,b=b,position=i) for i,(a,b) in enumerate(zip(units,units[1:])) if a!=b]
 certificate=None
 if len(runs)!=len(set(runs)):
  for i,u in enumerate(units):
   for j in range(i+1,len(units)):
    if units[j]==u:continue
    for k in range(j+1,len(units)):
     if units[k]==u:certificate=[i,j,k];break
    if certificate:break
   if certificate:break
 return dict(runs=runs,edges=edges,impossible=certificate is not None,aba=certificate)

def analyze_graph(vertices,edges):
 vertices=sorted(set(vertices))
 if not vertices:raise ValueError('Empty graph/corpus not an inference')
 adj={u:[] for u in vertices};rev={u:[] for u in vertices}
 for a,b in sorted(set(tuple(e) for e in edges)):
  if a==b or a not in adj or b not in adj:raise ValueError('Invalid strict edge')
  adj[a].append(b);rev[b].append(a)
 seen=set();finish=[]
 def visit(u):
  seen.add(u)
  for v in adj[u]:
   if v not in seen:visit(v)
  finish.append(u)
 for u in vertices:
  if u not in seen:visit(u)
 seen=set();components=[]
 def back(u,bag):
  seen.add(u);bag.append(u)
  for v in rev[u]:
   if v not in seen:back(v,bag)
 for u in reversed(finish):
  if u not in seen:
   bag=[];back(u,bag);components.append(sorted(bag))
 components.sort();cycles=[]
 for component in components:
  if len(component)<2:continue
  start=component[0];allowed=set(component);queue=deque([[start]]);found=None;visited={start}
  while queue and found is None:
   path=queue.popleft()
   for v in adj[path[-1]]:
    if v not in allowed:continue
    if v==start:found=path+[start];break
    if v not in visited:visited.add(v);queue.append(path+[v])
  assert found;cycles.append(found)
 order=None
 if not cycles:
  deg={u:len(rev[u]) for u in vertices};heap=[u for u in vertices if not deg[u]];heapq.heapify(heap);order=[]
  while heap:
   u=heapq.heappop(heap);order.append(u)
   for v in adj[u]:
    deg[v]-=1
    if not deg[v]:heapq.heappush(heap,v)
  assert len(order)==len(vertices)
 return dict(vertices=vertices,edge_count=sum(map(len,adj.values())),components=components,cycles=cycles,feasible=not cycles,topological_order=order)

def check_training_record(record,split):
 g=record['folio_group']
 if record['split']!='train' or split[g]['split']!='train' or record['page'] not in split[g]['pages']:raise ValueError('Training split violation')
