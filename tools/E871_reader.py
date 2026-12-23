import json,hashlib,collections
from tools.E865_reader import record
def display(s,cap):return s if len(s)<=cap else dict(length=len(s),SHA256_UTF8=hashlib.sha256(s.encode('utf8')).hexdigest(),not_displayed=True)
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree','prediction_at_least_one_outside']};p=a['projection'];v['profiles']=[];outside=[]
 if p is not None:
  v['total_literal_rows']=p['total_literal_rows'];v['total_raw_bytes']=p['total_raw_bytes']
  for profile in p['profiles']:
   counts=dict(collections.Counter(r['classification'] for r in profile['rows']));v['profiles'].append(dict(index=profile['index'],name=profile['name'],counts=counts,outside_generated_bytecode=sum(r['classification']=='OUTSIDE_ROOT' and r['generated_bytecode'] for r in profile['rows'])))
   for r in profile['rows']:
    if r['classification']=='OUTSIDE_ROOT':outside.append(dict(profile=profile['name'],row_index=r['row_index'],name=display(r['RECORD_name'],256),normalized_path=display(r['normalized_path'],500),generated_bytecode=r['generated_bytecode']))
 v['first10_outside_in_source_order']=outside[:10];v['outside_total']=len(outside);v['limits']='Lexical retained-record diagnosis only: no referenced payload stat/resolve/readlink/read, junction/existence/legitimacy/integrity claim or changed inventory permit. E870originalpartial/absent runtimeartifacts and 13originalP0partials stay. Original E870first offendingrow/readextent UNKNOWN; no language/key/translation.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>14000:raise ValueError('path diagnostic summary cap')
 return s
