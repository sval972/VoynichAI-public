import itertools
from tools import E1042_io as io
from tools.E1039_container import rows
from tools.E1042_data import records,preflight_row,empty_preflight,add_preflight,empty_geometry,add_geometry,projection
from tools import E1042_geometry_A as A,E1042_geometry_B as B
def descriptor(d,p,out,allow_partial=False):
 assert type(d)is dict and set(d)=={'path','receipt','path_SHA256','receipt_SHA256'}and all(io.local(d[k]).is_relative_to(io.local(out))for k in ['path','receipt'])and io.sha(d['path'])==d['path_SHA256']and io.sha(d['receipt'])==d['receipt_SHA256'];r=io.read(d['receipt'])
 assert set(r)==set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())and all(type(r[k])is int and r[k]>=0 for k in ['rows','decoded_bytes','compressed_bytes'])and r['compressed_bytes']<=p['ledger_compressed_cap']+1 and io.local(d['path']).stat().st_size==r['compressed_bytes']and io.sha(d['path'])==r['compressed_SHA256']
 if r['status']=='INCOMPLETE_CONTAINER':assert allow_partial;return None
 return rows(d['path'],r,p,allow_partial)
def graph_check(g,groups):
 n=len(groups);segments=A.segments(groups);assert segments==B.segments(groups)and set(g)==set('ordinal source_record_SHA256 group_count segment_counts pairs components component_count'.split())and g['group_count']==n and g['segment_counts']==[len(s)for s in segments];expected=[(i,j)for i in range(n)for j in range(i+1,n)];assert len(g['pairs'])==len(expected);neighbors=[[]for _ in groups]
 for edge,(i,j)in zip(g['pairs'],expected):
  assert set(edge)=={'left_group','right_group','intersects','witness_segment_indices'}and type(edge['left_group'])is int and type(edge['right_group'])is int and(edge['left_group'],edge['right_group'])==(i,j)and type(edge['intersects'])is bool;w=edge['witness_segment_indices']
  if edge['intersects']:
   assert type(w)is list and len(w)==2 and all(type(k)is int for k in w)and 0<=w[0]<len(segments[i])and 0<=w[1]<len(segments[j]);p,q=segments[i][w[0]];r,s=segments[j][w[1]];assert A.intersects(p,q,r,s)and B.intersects(p,q,r,s);neighbors[i].append(j);neighbors[j].append(i)
  else:assert w is None
 todo=set(range(n));components=[]
 while todo:
  seed=min(todo);found={seed};front=[seed]
  while front:
   v=front.pop()
   for u in neighbors[v]:
    if u not in found:found.add(u);front.append(u)
  todo.difference_update(found);components.append(sorted(found))
 assert g['components']==components and type(g['component_count'])is int and g['component_count']==len(components)and 1<=len(components)<=n
def audit(values,p,out):
 sentinel=object();pref=empty_preflight();source=records(p,'A');streams=[descriptor(v['preflight'],p,out)for v in values]
 for item,left,right in itertools.zip_longest(source,*streams,fillvalue=sentinel):
  assert item is not sentinel and left is not sentinel and right is not sentinel;row,groups=item;d=A.describe(groups);assert d==B.describe(groups)and left==right==preflight_row(row,d);pref['records']+=1;pref['groups']+=d['group_count']
  for key in ['model_segments','model_zero_length_segments','singleton_groups','logical_pairs']:pref[key]+=d[key]
 assert pref['records']==p['expected_records'];geometry=None;graph_equal=None
 if values[0]['status']=='CENSORED_LOGICAL_PAIR_BUDGET':assert pref['logical_pairs']>p['logical_pair_cap']and all(v['graphs']is None and v['geometry_records_evaluated']==0 for v in values)
 else:
  assert all(v['status']=='COMPLETE'and v['geometry_records_evaluated']==p['expected_records']for v in values)and pref['logical_pairs']<=p['logical_pair_cap'];geometry=empty_geometry();streams=[descriptor(v['graphs'],p,out)for v in values]
  for item,left,right in itertools.zip_longest(records(p,'A'),*streams,fillvalue=sentinel):
   assert item is not sentinel and left is not sentinel and right is not sentinel;row,groups=item;assert left==right and left['ordinal']==row['ordinal']and left['source_record_SHA256']==preflight_row(row,A.describe(groups))['source_record_SHA256'];graph_check(left,groups);geometry['records']+=1;n=left['group_count'];components=left['component_count']
   if n>1:geometry['multi_group_records']+=1
   if components<n:geometry['reduced_component_records']+=1
   if n>1 and components==n:geometry['all_groups_disjoint_multi_records']+=1
   for edge in left['pairs']:
    if edge['intersects']:geometry['intersection_edges']+=1
  graph_equal=True
 result=projection(pref,geometry);assert all(v['projection']==result for v in values);return result,graph_equal
