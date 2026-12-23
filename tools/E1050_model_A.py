from tools.E1049_model_A import project
def components(size,edges):
 assert type(size)is int and size>0;parent=list(range(2*size))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b in edges:
  assert type(a)is int and type(b)is int and 0<=a<size and 0<=b<size;x,y=root(a),root(size+b)
  if x!=y:parent[y]=x
 groups={}
 for v in range(2*size):groups.setdefault(root(v),[]).append(v)
 return sorted(groups.values(),key=lambda vs:vs[0])
def compute(rows,p):
 sessions={};keys=set();labels=set();writers=set()
 for r in rows:
  k=(r['writer'],r['codepoint'],r['repetition']);assert k not in keys;keys.add(k);labels.add(r['codepoint']);writers.add(r['writer']);sessions.setdefault((r['writer'],r['repetition']),[]).append(r)
 C=len(labels);W=len(writers);N=len(rows);assert C==p['expected_labels']and W==p['expected_writers']and N==p['expected_records']==2*C*W and keys=={(w,c,t)for w in writers for c in labels for t in [1,2]};labels=sorted(labels);label_index={c:i for i,c in enumerate(labels)};ranked={};session_rows=[];members={}
 for(w,t),records in sorted(sessions.items()):
  records=sorted(records,key=lambda r:r['ordinal']);assert len(records)==C
  session_rows.append(dict(kind='session',writer=w,repetition=t,ordinals=[r['ordinal']for r in records]))
  for rank,r in enumerate(records):ranked[r['ordinal']]=dict(kind='rank',ordinal=r['ordinal'],writer=w,repetition=t,codepoint=r['codepoint'],rank=rank);members.setdefault((r['codepoint'],rank),[]).append(r['ordinal'])
 edges=[dict(kind='edge',codepoint=c,rank=rank,ordinals=sorted(ms))for(c,rank),ms in sorted(members.items())];links=[(label_index[e['codepoint']],e['rank'])for e in edges];comps=components(C,links);component_rows=[dict(kind='component',ordinal=i,vertices=vs,edge_indices=[j for j,(a,b)in enumerate(links)if a in vs])for i,vs in enumerate(comps)];ledger=[ranked[i]for i in range(N)]+session_rows+edges+component_rows
 if len(ledger)>p['logical_term_cap']:return None
 ld=[0]*C;rd=[0]*C
 for a,b in links:ld[a]+=1;rd[b]+=1
 value=dict(records=N,writers=W,labels=C,sessions=len(session_rows),rank_assignments=N,incidence_edges=len(edges),vertices=2*C,connected_components=len(comps),additive_design_nullity=len(comps),additional_unidentified_contrasts=len(comps)-1,logical_terms=len(ledger),primary=all(d==1 for d in ld+rd),secondary=len(comps)>1,serialization_not_acquisition_time=True,adaptive_design_algebra_not_causal=True,physical_or_native_reference_admission=False)
 return value,ledger
