import hashlib,json
def select(pairs):
 runs=[];current=None
 for position,p in enumerate(pairs):
  if p['key'][0]!='Latin':continue
  if current!=p['key'][1]:runs.append([]);current=p['key'][1]
  runs[-1].append((position,p))
 ok=len(runs)>=4;chosen=[]
 if ok:
  for run in runs[:4]:
   if len(run)<2:ok=False;break
   for pos,p in run[:2]:
    if len(p['image_indices'])!=1 or len(p['stroke_indices'])!=1:ok=False;break
    chosen.append(dict(ordinal=len(chosen),key=p['key'],pair_record_index=pos,image_index=p['image_indices'][0],stroke_index=p['stroke_indices'][0],role='EXTERNAL_CONTROL_DEVELOPMENT_PILOT',payload_read_permission='CLOSED',no_writer_identity_inferred=True))
   if not ok:break
 if len(chosen)!=8:ok=False
 for field in ['image_index','stroke_index']:
  values=[r[field]for r in chosen]
  if len(values)!=len(set(values)):ok=False
 if not ok:chosen=[]
 digest=hashlib.sha256()
 for r in chosen:digest.update((json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii'))
 return dict(prediction_pass=bool(ok),available_Latin_character_directories=len(runs),required_character_directories=4,required_samples_per_directory=2,selected_pair_count=8 if ok else None,selected_character_directory_count=4 if ok else None,role='EXTERNAL_CONTROL_DEVELOPMENT_PILOT'if ok else None,payload_read_permission='CLOSED',unselected_role='UNASSIGNED_METADATA_EXPOSED',selected_logical_SHA256=digest.hexdigest()if ok else None,output_row_counts=dict(selection=len(chosen)),metadata_selection_only_not_writer_or_payload_truth=True),chosen
