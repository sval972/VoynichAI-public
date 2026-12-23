import hashlib
from tools.E1015_io import ROLE,canonical
def select(pairs,pilot,groups_required=26,group_size=20):
 groups={}
 for pos,pair in enumerate(pairs):
  if pair['key'][0]=='Latin':groups.setdefault(pair['key'][1],[]).append((pos,pair))
 labels=sorted(groups,key=lambda x:x.encode('utf8'));condition=len(labels)==groups_required;selected=[]
 if condition:
  for group,label in enumerate(labels):
   entries=sorted(groups[label],key=lambda x:x[1]['key'][2].encode('utf8'))
   if len(entries)!=group_size or group_size<4:condition=False;break
   for position in [2,3]:
    original,p=entries[position]
    if not p['unique_pair'] or len(p['image_indices'])!=1 or len(p['stroke_indices'])!=1:condition=False;break
    selected.append(dict(ordinal=len(selected),group_ordinal=group,sample_position=position,key=p['key'],pair_record_index=original,image_index=p['image_indices'][0],stroke_index=p['stroke_indices'][0],role=ROLE,payload_read_permission='CLOSED',no_writer_identity_inferred=True))
   if not condition:break
 count=groups_required*2
 condition=bool(condition and len(selected)==count and len({r['image_index'] for r in selected})==len({r['stroke_index'] for r in selected})==count and not ({r['image_index'] for r in selected}&{r['image_index'] for r in pilot}) and not ({r['stroke_index'] for r in selected}&{r['stroke_index'] for r in pilot}))
 if not condition:selected=[]
 return dict(primary=condition,available_Latin_directories=len(labels),required_directories=groups_required,required_group_size=group_size,selected_pairs=count if condition else None,selected_directories=groups_required if condition else None,disjoint_from_old8=condition,role=ROLE if condition else None,payload_read_permission='CLOSED',selected_logical_SHA256=hashlib.sha256(b''.join(canonical(r) for r in selected)).hexdigest(),later_model_predictions_not_executed=True),selected
