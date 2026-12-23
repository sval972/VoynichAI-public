import itertools,re
from tools import E1046_io_v2 as io
from tools.E1039_container import rows
def source_stream(p,role,name):
 d=p['inputs'][role][name];assert io.sha(d['path'])==d['path_SHA256']and io.sha(d['receipt'])==d['receipt_SHA256'];r=io.read(d['receipt']);assert r['status']=='COMPLETE'and r['rows']==p['expected_records']and r['decoded_SHA256']==d['decoded_SHA256'];return rows(d['path'],r,p['container_limits'])
def label(x):return type(x)is int and 0<=x<=1114111 and not 55296<=x<=57343
def load(p,role):
 result=[];sentinel=object();supported=correct=0;headers=set()
 for i,(f,r)in enumerate(itertools.zip_longest(source_stream(p,role,'features'),source_stream(p,role,'predictions'),fillvalue=sentinel)):
  assert f is not sentinel and r is not sentinel and type(f)is dict and set(f)=={'ordinal','source_record_SHA256','header','bits','domain'}and type(f['ordinal'])is int and f['ordinal']==i and type(f['source_record_SHA256'])is str and re.fullmatch('[0-9a-f]{64}',f['source_record_SHA256'])is not None
  h=f['header'];assert type(h)is list and len(h)==4 and label(h[0])and h[1]in ['UJI','UPV']and type(h[2])is int and 1<=h[2]<=60 and type(h[3])is int and h[3]in [1,2]and tuple(h)not in headers;headers.add(tuple(h))
  assert type(r)is dict and set(r)==set('ordinal minimum_distance minimum_mask_hex eligible_candidates recorded_prediction wrong_prediction recorded_correct wrong_correct abstention_reason'.split())and type(r['ordinal'])is int and r['ordinal']==i
  for name in ['recorded','wrong']:assert(r[name+'_prediction']is None or label(r[name+'_prediction']))and type(r[name+'_correct'])is bool and r[name+'_correct']is(r[name+'_prediction']==h[0])
  assert type(r['eligible_candidates'])is int and 0<=r['eligible_candidates']<=p['expected_records']and(r['minimum_distance']is None or type(r['minimum_distance'])is int and 0<=r['minimum_distance']<=256)and type(r['minimum_mask_hex'])is str and len(r['minimum_mask_hex'])==2*((p['expected_records']+7)//8)and re.fullmatch('[0-9a-f]*',r['minimum_mask_hex'])is not None
  if f['bits']is None:assert f['domain']=='UNSUPPORTED_ZERO_EXTENT'and r['recorded_prediction']is None and r['recorded_correct']is False and r['abstention_reason']=='UNSUPPORTED_ZERO_EXTENT'
  else:assert f['domain']=='SUPPORTED'and type(f['bits'])is str and re.fullmatch('[0-9a-f]{64}',f['bits'])is not None and int(f['bits'],16)>0;supported+=1
  result.append(dict(f,prediction=r['recorded_prediction'],prediction_correct=r['recorded_correct']));correct+=r['recorded_correct']
 summary=dict(records=len(result),supported=supported,unsupported=len(result)-supported,original_recorded_correct=correct,logical_memberships=2*len(result));assert summary['records']==p['expected_records']and supported==p['expected_supported']and summary['unsupported']==p['expected_unsupported']and correct==p['expected_source_correct'];return result,summary
def projection(summary,parts):
 return dict(source=summary,partitions=parts,primary=None if parts is None else parts['PLANE']['ambiguous_groups']>0,secondary=None if parts is None else parts['PLANE_WRITER']['ambiguous_groups']>0,oracle_fit_not_predictive_accuracy=True,physical_or_native_reference_admission=False)
