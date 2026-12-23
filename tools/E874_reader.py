import json,collections
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree','inventory_ready','prediction_complete_overlay_and_known30','known_E861_tuple_status','declaration_hash_counts','declaration_size_counts']};p=a['projection'];v['profiles']=[]
 if p is not None:
  for key in ['unique_resolved_payload_paths','total_unique_payload_bytes','total_literal_RECORD_rows','fixed_overlay_match']:v[key]=p[key]
  v['fixed_overlay_issue_count']=len(p['fixed_overlay_issues'])
  for profile in p['profiles']:
   rows=profile['rows'];v['profiles'].append(dict(name=profile['name'],version=profile['version'],literal_rows=len(rows),excluded_cache_rows=sum(r['excluded_generated_bytecode'] for r in rows),excluded_outside_cache_rows=sum(r['excluded_generated_bytecode'] and r['lexical_path_classification']=='OUTSIDE_ROOT' for r in rows)))
 v['limits']='Current non-cache bytes only, not publisher/security/full DLL/runtime/model readiness. Generated cache strings retained/excluded before target filesystem access; exact non-cache roots unchanged. Seven E869archive filesets must match their fixed inventory. Declared differences preserved with UNKNOWN causes; unique paths not physical/hardlink uniqueness proof. Two fresh hash passes, no third global payload rehash. E870originalpartial/absences and all prior limits unchanged; no imports/weights/model/images/native/language/key/translation.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>12000:raise ValueError('current payload summary cap')
 return s
