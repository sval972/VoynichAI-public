import itertools,re
from collections import Counter
from tools import E1045_io as io,E1045_data as data,E1045_geometry_A as A,E1045_geometry_B as B
from tools.E1039_container import rows

def descriptor(d,p,out,partial=False):
 assert type(d)is dict and set(d)=={'path','receipt','path_SHA256','receipt_SHA256'}and all(io.local(d[k]).is_relative_to(io.local(out))for k in ['path','receipt'])and io.sha(d['path'])==d['path_SHA256']and io.sha(d['receipt'])==d['receipt_SHA256'];r=io.read(d['receipt'])
 assert set(r)==set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())and all(type(r[k])is int and r[k]>=0 for k in ['rows','decoded_bytes','compressed_bytes'])and r['compressed_bytes']<=p['ledger_compressed_cap']+1 and io.local(d['path']).stat().st_size==r['compressed_bytes']and io.sha(d['path'])==r['compressed_SHA256']
 if r['status']=='INCOMPLETE_CONTAINER':assert partial;return None
 return rows(d['path'],r,p,partial)

def check_prediction(r,q,features,cycle,support_counts):
 n=len(features);width=(n+7)//8;keys=set('ordinal minimum_distance minimum_mask_hex eligible_candidates recorded_prediction wrong_prediction recorded_correct wrong_correct abstention_reason'.split());assert type(r)is dict and set(r)==keys and type(r['ordinal'])is int and r['ordinal']==q['ordinal']and type(r['eligible_candidates'])is int and r['eligible_candidates']>=0
 for k in ['recorded_correct','wrong_correct']:assert type(r[k])is bool
 mask=r['minimum_mask_hex'];assert type(mask)is str and len(mask)==2*width and re.fullmatch('[0-9a-f]*',mask)is not None;bits=int.from_bytes(bytes.fromhex(mask),'little');assert bits>>n==0;winners=[i for i in range(n)if bits>>i&1];labels=set()
 if q['bits']is None:assert not winners and r['eligible_candidates']==0 and r['minimum_distance']is None;reason='UNSUPPORTED_ZERO_EXTENT'
 else:
  expected=support_counts['total']-support_counts[q['header'][2]];assert r['eligible_candidates']==expected
  if expected:
   assert winners and type(r['minimum_distance'])is int and 0<=r['minimum_distance']<=256
   for i in winners:
    f=features[i];assert f['bits']is not None and f['header'][2]!=q['header'][2]and A.distance(q['_integer'],f['_integer'])==B.distance(q['_integer'],f['_integer'])==r['minimum_distance'];labels.add(f['header'][0])
   reason='MIXED_MINIMUM_LABELS'if len(labels)!=1 else None
  else:assert not winners and r['minimum_distance']is None;reason='NO_ELIGIBLE_CANDIDATE'
 prediction=next(iter(labels))if len(labels)==1 else None;wrong=cycle[prediction]if prediction is not None else None;assert r['recorded_prediction']==prediction and(type(r['recorded_prediction'])is int or r['recorded_prediction']is None)and r['wrong_prediction']==wrong and(type(r['wrong_prediction'])is int or r['wrong_prediction']is None)and r['recorded_correct']is(prediction==q['header'][0])and r['wrong_correct']is(wrong==q['header'][0])and r['abstention_reason']==reason

def audit(values,p,out,owned):
 sentinel=object();pref=data.empty_preflight();headers=[];streams=[descriptor(v['ledgers']['preflight'],p,out)for v in values]
 for item,left,right in itertools.zip_longest(data.records(p,'A'),*streams,fillvalue=sentinel):
  assert all(v is not sentinel for v in [item,left,right]);row,groups=item;d=A.describe(groups);assert d==B.describe(groups)and left==right==data.preflight_row(row,d);headers.append(data.header(row));pref['records']+=1;pref['groups']+=d['group_count'];pref['model_segments']+=d['model_segments'];pref['logical_cells']+=d['logical_cells']
 data.finish_preflight(pref,headers,owned);assert pref['records']==p['expected_records'];domains=totals=second=None;feature_equal=prediction_equal=None
 if values[0]['status']=='CENSORED_LOGICAL_BUDGET':assert(pref['logical_cells']>p['logical_cell_cap']or pref['logical_distances']>p['logical_distance_cap'])and all(set(v['ledgers'])=={'preflight'}and v['feature_records_evaluated']==v['prediction_records_evaluated']==0 for v in values)
 else:
  assert all(v['status']=='COMPLETE'and set(v['ledgers'])=={'preflight','features','predictions'}and v['feature_records_evaluated']==v['prediction_records_evaluated']==p['expected_records']for v in values)and pref['logical_cells']<=p['logical_cell_cap']and pref['logical_distances']<=p['logical_distance_cap'];domains=dict(supported=0,unsupported=0);features=[];streams=[descriptor(v['ledgers']['features'],p,out)for v in values]
  for item,left,right in itertools.zip_longest(data.records(p,'A'),*streams,fillvalue=sentinel):
   assert all(v is not sentinel for v in [item,left,right]);row,groups=item;assert left==right and set(left)=={'ordinal','source_record_SHA256','header','bits','domain'}and left['ordinal']==row['ordinal']and left['source_record_SHA256']==data.row_hash(row)and left['header']==data.header(row)
   points=[point for g in groups for point in g];constant=all(q==points[0]for q in points)
   if constant:assert left['bits']is None and left['domain']=='UNSUPPORTED_ZERO_EXTENT';domains['unsupported']+=1
   else:assert left['domain']=='SUPPORTED'and type(left['bits'])is str and re.fullmatch('[0-9a-f]{64}',left['bits'])is not None and int(left['bits'],16)>0;domains['supported']+=1
   f=dict(left);f['_integer']=None if f['bits']is None else int.from_bytes(bytes.fromhex(f['bits']),'little');features.append(f)
  feature_equal=True;labels=sorted({f['header'][0]for f in features});cycle={label:labels[(i+1)%len(labels)]for i,label in enumerate(labels)};support=Counter(f['header'][2]for f in features if f['bits']is not None);support['total']=domains['supported'];totals=data.empty_predictions();streams=[descriptor(v['ledgers']['predictions'],p,out)for v in values]
  for q,left,right in itertools.zip_longest(features,*streams,fillvalue=sentinel):
   assert all(v is not sentinel for v in [q,left,right])and left==right;check_prediction(left,q,features,cycle,support);totals['queries']+=1
   if q['bits']is None:totals['unsupported_queries']+=1
   if left['eligible_candidates']>0:totals['eligible_queries']+=1
   for name in ['recorded','wrong']:
    if left[name+'_prediction']is None:totals[name+'_abstained']+=1
    elif left[name+'_correct']:totals[name+'_correct']+=1
    else:totals[name+'_wrong']+=1
   if left['minimum_distance']is not None:
    key=str(left['minimum_distance']);totals['minimum_distance_histogram'][key]=totals['minimum_distance_histogram'].get(key,0)+1
  assert totals['queries']==p['expected_records']and totals['recorded_abstained']==totals['wrong_abstained']and totals['unsupported_queries']==domains['unsupported'];prediction_equal=True;second=data.secondary(p,'A',features,A);assert second==data.secondary(p,'B',features,B)
 result=data.projection(pref,domains,totals,second);assert all(v['projection']==result for v in values);return result,feature_equal,prediction_equal
