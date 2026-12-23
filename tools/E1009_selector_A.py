import hashlib
from tools.E991_ledger_io import canonical
def select(pairs):
 groups={}
 for position,p in enumerate(pairs):
  if p['key'][0]=='Latin':groups.setdefault(p['key'][1],[]).append((position,p))
 labels=sorted(groups,key=lambda s:s.encode('utf8'));selected=[];condition=len(labels)>=4
 if condition:
  for label in labels[:4]:
   entries=sorted(groups[label],key=lambda e:e[1]['key'][2].encode('utf8'))
   if len(entries)<2:condition=False;break
   for position,p in entries[:2]:
    if not p['unique_pair']:condition=False;break
    selected.append(dict(ordinal=len(selected),key=p['key'],pair_record_index=position,image_index=p['image_indices'][0],stroke_index=p['stroke_indices'][0],role='EXTERNAL_CONTROL_DEVELOPMENT_PILOT',payload_read_permission='CLOSED',no_writer_identity_inferred=True))
   if not condition:break
 condition=bool(condition and len(selected)==8 and len({r['image_index']for r in selected})==len({r['stroke_index']for r in selected})==8)
 if not condition:selected=[]
 return dict(prediction_pass=condition,available_Latin_character_directories=len(labels),required_character_directories=4,required_samples_per_directory=2,selected_pair_count=8 if condition else None,selected_character_directory_count=4 if condition else None,role='EXTERNAL_CONTROL_DEVELOPMENT_PILOT'if condition else None,payload_read_permission='CLOSED',unselected_role='UNASSIGNED_METADATA_EXPOSED',selected_logical_SHA256=hashlib.sha256(b''.join(canonical(r)for r in selected)).hexdigest()if condition else None,output_row_counts=dict(selection=len(selected)),metadata_selection_only_not_writer_or_payload_truth=True),selected
