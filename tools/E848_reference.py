from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
from tools.LR156_reference import field
def inspect(raw):
 try:x=check_scalars(decode(raw))
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(strict_JSON=False,predicates={},failed=['STRICT_JSON'],original_bad_name_indices=[],projection=None)
 object_ok=isinstance(x,dict);y=x if object_ok else {};files=y.get('siblings');rows=files if isinstance(files,list) else [];names=[r.get('rfilename') if isinstance(r,dict) else None for r in rows];bounds=all(isinstance(n,str) and len(n)<=192 and all(ord(c)<128 for c in n) for n in names)
 alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';rest=alpha+'_.-'
 def valid(n,dot):
  if not isinstance(n,str):return False
  for part in n.split('/'):
   if dot and part.startswith('.'):part=part[1:]
   if not part or part[0] not in alpha or any(c not in rest for c in part):return False
  return True
 bad=[i for i,n in enumerate(names) if not valid(n,False)];oid=y.get('sha');gate=y.get('gated')
 pred=dict(OBJECT=object_ok,ID=y.get('id')=='imageomics/bioclip',MODELID='modelId' not in y or y['modelId']=='imageomics/bioclip',PUBLIC=y.get('private')is False,SHA=isinstance(oid,str) and len(oid)==40 and all(c in '0123456789abcdef' for c in oid),GATED=gate is False or type(gate)==str and gate in ('auto','manual'),SIBLINGS_COUNT=isinstance(files,list) and 1<=len(files)<=128,RECORD_TYPES=all(isinstance(r,dict) for r in rows),NAME_BOUNDS_ASCII=bounds,NO_DUPLICATES=bounds and len(set(names))==len(names),ORIGINAL_COMPONENT_RULE=not bad,REVISED_COMPONENT_RULE=bounds and all(valid(n,True) for n in names));projection=None
 if all(v for k,v in pred.items() if k!='ORIGINAL_COMPONENT_RULE'):
  card=y.get('cardData');selected={k:field(card[k]) for k in ['license','library_name','tags','datasets','language','pipeline_tag'] if k in card} if isinstance(card,dict) else 'UNKNOWN_CARD_NOT_OBJECT_OR_ABSENT'
  projection=dict(id=y['id'],foreign_model_revision=oid,gated=gate,listed_filenames=names,future_root_document_candidates=[n for n in ['README.md','open_clip_config.json','config.json','preprocessor_config.json','LICENSE','LICENSE.txt'] if n in names],selected_card_metadata=selected,root_library_name=field(y.get('library_name')),root_pipeline_tag=field(y.get('pipeline_tag')),exploratory_changed_filename_rule_not_original_LR156_admission=True)
 return dict(strict_JSON=True,predicates=pred,failed=[k for k,v in pred.items() if not v],original_bad_name_indices=bad,projection=projection)
