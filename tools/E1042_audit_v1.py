import itertools
from tools import E1042_io as io
from tools.E1039_container import rows
from tools.E1042_data import records,preflight_row,empty_preflight,empty_geometry,projection,add_geometry
from tools import E1042_geometry_A as A,E1042_geometry_B as B
from tools.E1042_construct import structural,serialize,grammar,verify_certificate
from tools.E1042_union_B import verify as verify_union

def descriptor(d,p,out,allow_partial=False):
 assert type(d)is dict and set(d)=={'path','receipt','path_SHA256','receipt_SHA256'}and all(io.local(d[k]).is_relative_to(io.local(out))for k in ['path','receipt'])and io.sha(d['path'])==d['path_SHA256']and io.sha(d['receipt'])==d['receipt_SHA256'];r=io.read(d['receipt'])
 assert set(r)==set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())and all(type(r[k])is int and r[k]>=0 for k in ['rows','decoded_bytes','compressed_bytes'])and r['compressed_bytes']<=p['ledger_compressed_cap']+1 and io.local(d['path']).stat().st_size==r['compressed_bytes']and io.sha(d['path'])==r['compressed_SHA256']
 if r['status']=='INCOMPLETE_CONTAINER':assert allow_partial;return None
 return rows(d['path'],r,p,allow_partial)

def graph_check(g,groups):
 n=len(groups);segments=A.segments(groups);assert segments==B.segments(groups)and set(g)==set('ordinal source_record_SHA256 group_count pairs first_witness'.split())and type(g['group_count'])is int and g['group_count']==n
 expected=[(i,j)for i in range(n)for j in range(n)if i!=j];assert type(g['pairs'])is list and len(g['pairs'])==len(expected);first=None
 for edge,(i,j)in zip(g['pairs'],expected):
  assert type(edge)is dict and set(edge)=={'owner_group','target_group','incident','witness_indices'}and type(edge['owner_group'])is int and type(edge['target_group'])is int and(edge['owner_group'],edge['target_group'])==(i,j)and type(edge['incident'])is bool;w=edge['witness_indices']
  if edge['incident']:
   assert type(w)is list and len(w)==2 and all(type(k)is int for k in w)and 0<=w[0]<len(groups[i])and 0<=w[1]<len(segments[j]);q=groups[i][w[0]];u,v=segments[j][w[1]];assert A.on(q,u,v)and B.on(q,u,v)
   if first is None:first=[i,j,*w]
  else:assert w is None
 assert g['first_witness']==first

def check_construction(values,selected,p,out):
 if selected is None:assert all(v['construction']is None for v in values);return None
 row,groups,witness=selected;constructions=[v['construction']for v in values];assert all(type(c)is dict and set(c)=={'secondary','public','files'}for c in constructions);left,right=constructions;assert left['secondary']is right['secondary']and left['public']==right['public'];c=left;public=c['public'];i,j,_,_=witness;count=sum(len(s)for s in A.segments([groups[i],groups[j]]));assert public['selected_segment_count']==count and public['generated_model_only']is True and public['not_observed_history']is True
 if c['files']is None:
  assert right['files']is None and c['secondary']is None
  if count>p['selected_segment_cap']:assert public['status']=='CENSORED_SELECTED_SEGMENT_CAP'
  else:
   from tools.E1042_construct import construct
   generated=construct(groups,witness);points=len(generated['merged_points']);budget=2*count*(points-1)
   if points>p['generated_point_cap']or budget>p['union_pair_cap']:assert public['status']=='CENSORED_GENERATED_BOUND'
   else:assert len(serialize(row['header'],generated['generated_groups']))>p['generated_record_cap']and public['status']=='CENSORED_GENERATED_RECORD_BYTES'
  return dict(c)
 assert count<=p['selected_segment_cap']and type(c['secondary'])is bool
 payloads=[]
 for v in constructions:
  d=v['files'];assert type(d)is dict and set(d)=={'certificate','certificate_SHA256','control','control_SHA256'}
  for key in ['certificate','control']:assert io.local(d[key]).is_relative_to(io.local(out))and io.sha(d[key])==d[key+'_SHA256']and io.local(d[key]).stat().st_size<=p['generated_record_cap']
  payloads.append((io.local(d['certificate']).read_bytes(),io.local(d['control']).read_bytes()))
 assert payloads[0]==payloads[1];generated=io.read(left['files']['certificate']);assert generated['witness']==witness;structural(groups,generated);walk=generated['merged_points'];budget=2*count*(len(walk)-1)
 assert len(walk)<=p['generated_point_cap']and budget<=p['union_pair_cap']and public['generated_point_count']==len(walk)and public['direct_union_pair_budget']==budget and public['original_group_count']==len(groups)and public['generated_group_count']==len(groups)-1
 raw=payloads[0][1];assert public['generated_record_bytes']==len(raw)and public['generated_record_SHA256']==io.sha(left['files']['control'])and raw==serialize(row['header'],generated['generated_groups'])
 results=[]
 for check in [lambda:verify_certificate(groups,generated),lambda:verify_union(groups,generated),lambda:grammar(raw,row['header'],generated['generated_groups'],io.read('data/metadata/E1039_input_spec.json'))]:
  try:results.append(check()is True)
  except (AssertionError,ValueError):results.append(False)
 assert c['secondary']is all(results)and public['status']==('VERIFIED_MODEL_GENERATED_ALTERNATIVE'if all(results)else'SUPPORTED_CONSTRUCTION_CHECK_FAILED')
 return dict(c)

def audit(values,p,out):
 sentinel=object();pref=empty_preflight();streams=[descriptor(v['preflight'],p,out)for v in values]
 for item,left,right in itertools.zip_longest(records(p,'A'),*streams,fillvalue=sentinel):
  assert item is not sentinel and left is not sentinel and right is not sentinel;row,groups=item;d=A.describe(groups);assert d==B.describe(groups)and left==right==preflight_row(row,d);pref['records']+=1;pref['groups']+=d['group_count']
  for key in ['model_segments','model_zero_length_segments','singleton_groups','logical_pairs']:pref[key]+=d[key]
 assert pref['records']==p['expected_records'];geometry=None;graph_equal=None;selected=None;construction=None
 if values[0]['status']=='CENSORED_LOGICAL_PAIR_BUDGET':assert pref['logical_pairs']>p['logical_pair_cap']and all(v['graphs']is None and v['geometry_records_evaluated']==0 and v['construction']is None for v in values)
 else:
  assert all(v['status']=='COMPLETE'and v['geometry_records_evaluated']==p['expected_records']for v in values)and pref['logical_pairs']<=p['logical_pair_cap'];geometry=empty_geometry();streams=[descriptor(v['graphs'],p,out)for v in values]
  for item,left,right in itertools.zip_longest(records(p,'A'),*streams,fillvalue=sentinel):
   assert item is not sentinel and left is not sentinel and right is not sentinel;row,groups=item;assert left==right and left['ordinal']==row['ordinal']and left['source_record_SHA256']==preflight_row(row,A.describe(groups))['source_record_SHA256'];graph_check(left,groups);add_geometry(geometry,left)
   if selected is None and left['first_witness']is not None:selected=(row,groups,left['first_witness'])
  graph_equal=True;construction=check_construction(values,selected,p,out)
 result=projection(pref,geometry,construction);assert all(v['projection']==result for v in values);return result,graph_equal
