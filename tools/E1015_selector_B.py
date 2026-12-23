import hashlib,json
from tools.E1015_io import ROLE
def select(pairs,pilot,groups_required=26,group_size=20):
 runs=[];label=None
 for index,p in enumerate(pairs):
  if p['key'][0]!='Latin':continue
  if label!=p['key'][1]:runs.append([]);label=p['key'][1]
  runs[-1].append((index,p))
 ok=len(runs)==groups_required;chosen=[]
 if ok:
  for group,run in enumerate(runs):
   if len(run)!=group_size or len(run)<4:ok=False;break
   for sample in range(2,4):
    original,p=run[sample]
    if p['unique_pair'] is not True or len(p['image_indices'])!=1 or len(p['stroke_indices'])!=1:ok=False;break
    chosen.append(dict(ordinal=len(chosen),group_ordinal=group,sample_position=sample,key=p['key'],pair_record_index=original,image_index=p['image_indices'][0],stroke_index=p['stroke_indices'][0],role=ROLE,payload_read_permission='CLOSED',no_writer_identity_inferred=True))
   if not ok:break
 expected=groups_required*2
 if len(chosen)!=expected:ok=False
 for field in ['image_index','stroke_index']:
  values=[r[field] for r in chosen]
  if len(set(values))!=expected or any(v in [r[field] for r in pilot] for v in values):ok=False
 if not ok:chosen=[]
 digest=hashlib.sha256()
 for r in chosen:digest.update((json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii'))
 return dict(primary=bool(ok),available_Latin_directories=len(runs),required_directories=groups_required,required_group_size=group_size,selected_pairs=expected if ok else None,selected_directories=groups_required if ok else None,disjoint_from_old8=bool(ok),role=ROLE if ok else None,payload_read_permission='CLOSED',selected_logical_SHA256=digest.hexdigest(),later_model_predictions_not_executed=True),chosen
