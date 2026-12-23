import json
from tools import LR162_io as io

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','actual_request_starts','entity_bytes']};v['metadata']=[]
 for row in a['analyses']:
  p=row['projection'];v['metadata'].append(None if p is None else {k:p[k] for k in ['index','metadata','metadata_field_presence','returned_files','file_type_counts','selected_wheel','description_readme_not_reviewed','prospective_candidate_not_author_pin_latest_or_compatibility','dependency_markers_unresolved','package_bytes_runtime_terms_model_ability_unverified']})
 v['limits']='Six prospective dependency metadata records only. Exact registered wheel descriptors; file bodies/installation/import/compatibility/terms/model/native not admitted. Raw license values retained; long fields omitted by frozen rule, not shortened source retries. Description/readme unreviewed, URLs unfollowed. Dependency markers/extras/specifiers unresolved; provider hashes not independent authorship or safety oracle. E861 current-byte discrepancies/E855partial/E856design/E847flags preserved.'
 s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>24000:raise ValueError('six-release summary cap')
 return s

def receipt(v,intent):
 assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 1<=len(v['note'])<=3000
 return dict(utc=io.now(),intent_sha256=intent['intent_sha256'],status=v['status'],note=v['note'],one_bounded_projection_only=True)
