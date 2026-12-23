from tools import E1050_io as io
from tools.E1039_container import rows
def load(d,p,out):
 assert type(d)is dict and set(d)=={'path','receipt','receipt_SHA256'}and all(io.local(d[k]).is_relative_to(io.local(out))for k in ['path','receipt'])and io.sha(d['receipt'])==d['receipt_SHA256'];return list(rows(d['path'],io.read(d['receipt']),p))
def audit(values,p,out):
 tables=[]
 for v in values:
  names={'source'}if v['status']=='CENSORED_LOGICAL_TERMS'else{'source','contributions'};assert set(v['ledgers'])==names;tables.append({n:load(v['ledgers'][n],p,out)for n in names})
 assert io.canonical(tables[0])==io.canonical(tables[1]);source=tables[0]['source'];N=len(source)
 for d in p['inputs'].values():
  receipt=io.read(d['receipt']);assert receipt['decoded_SHA256']==d['decoded_SHA256'];original=list(rows(d['path'],receipt,p['container_limits']));assert io.canonical(source)==io.canonical(original)
 ws=sorted({r['writer']for r in source});cs=sorted({r['codepoint']for r in source});C=len(cs);W=len(ws);keys=[(r['writer'],r['codepoint'],r['repetition'])for r in source];assert len(set(keys))==N==p['expected_records']==2*W*C and W==p['expected_writers']and C==p['expected_labels']and set(keys)=={(w,c,t)for w in ws for c in cs for t in [1,2]};ranked={};sessions=[]
 for w in ws:
  for rep in [1,2]:
   records=sorted((r for r in source if r['writer']==w and r['repetition']==rep),key=lambda r:r['ordinal']);assert len(records)==C;sessions.append(dict(kind='session',writer=w,repetition=rep,ordinals=[r['ordinal']for r in records]))
   for rank,r in enumerate(records):ranked[r['ordinal']]=dict(kind='rank',ordinal=r['ordinal'],writer=w,repetition=rep,codepoint=r['codepoint'],rank=rank)
 edge_keys=sorted({(r['codepoint'],r['rank'])for r in ranked.values()});edges=[dict(kind='edge',codepoint=c,rank=k,ordinals=[i for i in range(N)if(ranked[i]['codepoint'],ranked[i]['rank'])==(c,k)])for c,k in edge_keys];adj=[set()for _ in range(2*C)]
 for c,k in edge_keys:a=cs.index(c);b=C+k;adj[a].add(b);adj[b].add(a)
 components=[];visited=set()
 for first in range(2*C):
  if first in visited:continue
  stack=[first];vertices=set()
  while stack:
   v=stack.pop()
   if v in vertices:continue
   vertices.add(v);stack.extend(adj[v]-vertices)
  components.append(sorted(vertices));visited|=vertices
 component_rows=[dict(kind='component',ordinal=i,vertices=vs,edge_indices=[j for j,(c,k)in enumerate(edge_keys)if cs.index(c)in vs and C+k in vs])for i,vs in enumerate(components)];expected=[ranked[i]for i in range(N)]+sessions+edges+component_rows;terms=len(expected)
 if values[0]['status']=='CENSORED_LOGICAL_TERMS':assert terms>p['logical_term_cap']and all(v['projection']is None for v in values);return None,True
 assert terms<=p['logical_term_cap']and io.canonical(tables[0]['contributions'])==io.canonical(expected)
 result=dict(records=N,writers=W,labels=C,sessions=len(sessions),rank_assignments=N,incidence_edges=len(edges),vertices=2*C,connected_components=len(components),additive_design_nullity=len(components),additional_unidentified_contrasts=len(components)-1,logical_terms=terms,primary=all(len(ns)==1 for ns in adj),secondary=len(components)>1,serialization_not_acquisition_time=True,adaptive_design_algebra_not_causal=True,physical_or_native_reference_admission=False)
 assert all(io.canonical(v['projection'])==io.canonical(result)for v in values);return result,True
