from tools.E1049_model_B import project
def components(size,edges):
 assert type(size)==int and size>0;adj=[set()for _ in range(2*size)]
 for pair in edges:
  a,b=pair;assert type(a)==int and type(b)==int and a in range(size)and b in range(size);adj[a].add(size+b);adj[size+b].add(a)
 unseen=set(range(2*size));groups=[]
 while unseen:
  first=min(unseen);todo=[first];seen={first}
  while todo:
   v=todo.pop(0)
   for u in sorted(adj[v]):
    if u not in seen:seen.add(u);todo.append(u)
  groups.append(sorted(seen));unseen-=seen
 return groups
def compute(rows,p):
 ordered=sorted(rows,key=lambda r:(r['writer'],r['repetition'],r['ordinal']));session_rows=[];rank_rows=[];labels=None;writers=[];pos=0
 while pos<len(ordered):
  w=ordered[pos]['writer'];rep=ordered[pos]['repetition'];rs=[]
  while pos<len(ordered)and(ordered[pos]['writer'],ordered[pos]['repetition'])==(w,rep):rs.append(ordered[pos]);pos+=1
  current=sorted(r['codepoint']for r in rs);assert len(current)==p['expected_labels']and len(set(current))==len(current)
  if labels is None:labels=current
  else:assert current==labels
  writers.append((w,rep));session_rows.append(dict(kind='session',writer=w,repetition=rep,ordinals=[r['ordinal']for r in rs]));rank_rows.extend(dict(kind='rank',ordinal=r['ordinal'],writer=w,repetition=rep,codepoint=r['codepoint'],rank=rank)for rank,r in enumerate(rs))
 ws=sorted({w for w,t in writers});assert writers==[(w,t)for w in ws for t in [1,2]]and len(ws)==p['expected_writers']and len(rows)==p['expected_records']==len(ws)*len(labels)*2;rank_rows.sort(key=lambda r:r['ordinal']);assert[r['ordinal']for r in rank_rows]==list(range(len(rows)))
 edge_order=sorted(rank_rows,key=lambda r:(r['codepoint'],r['rank'],r['ordinal']));edges=[];i=0
 while i<len(edge_order):
  c=edge_order[i]['codepoint'];rank=edge_order[i]['rank'];ms=[]
  while i<len(edge_order)and(edge_order[i]['codepoint'],edge_order[i]['rank'])==(c,rank):ms.append(edge_order[i]['ordinal']);i+=1
  edges.append(dict(kind='edge',codepoint=c,rank=rank,ordinals=ms))
 links=[(labels.index(e['codepoint']),e['rank'])for e in edges];C=len(labels);comps=components(C,links);component_rows=[]
 for i,vertices in enumerate(comps):component_rows.append(dict(kind='component',ordinal=i,vertices=vertices,edge_indices=[j for j,(a,b)in enumerate(links)if C+b in vertices]))
 ledger=rank_rows+session_rows+edges+component_rows
 if len(ledger)>p['logical_term_cap']:return None
 degrees=[]
 for v in range(2*C):degrees.append(sum(a==v if v<C else C+b==v for a,b in links))
 return dict(records=len(rows),writers=len(ws),labels=C,sessions=len(session_rows),rank_assignments=len(rank_rows),incidence_edges=len(links),vertices=2*C,connected_components=len(comps),additive_design_nullity=len(comps),additional_unidentified_contrasts=len(comps)-1,logical_terms=len(ledger),primary=set(degrees)=={1},secondary=len(comps)>=2,serialization_not_acquisition_time=True,adaptive_design_algebra_not_causal=True,physical_or_native_reference_admission=False),ledger
