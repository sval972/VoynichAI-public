import re
from tools.E781_contract import strict_json
from tools.E844_io import scalar
from tools.LR156_contract import bounded,FIELDS,DOCS
def inspect(b):
 try:x=scalar(strict_json(b))
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(strict_JSON=False,predicates={},failed=['STRICT_JSON'],original_bad_name_indices=[],projection=None)
 obj=type(x)is dict;y=x if obj else {};files=y.get('siblings');rows=files if type(files)is list else [];names=[v.get('rfilename') if type(v)is dict else None for v in rows];validnames=all(type(n)is str and len(n)<=192 and n.isascii() for n in names)
 original=[i for i,n in enumerate(names) if type(n)is not str or any(re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',c)is None for c in n.split('/'))]
 revised=validnames and all(all(re.fullmatch('[.]?[A-Za-z0-9][A-Za-z0-9_.-]*',c)is not None for c in n.split('/')) for n in names)
 s=y.get('sha');g=y.get('gated');pred=dict(OBJECT=obj,ID=y.get('id')=='imageomics/bioclip',MODELID='modelId' not in y or y['modelId']=='imageomics/bioclip',PUBLIC=y.get('private')is False,SHA=type(s)is str and re.fullmatch('[0-9a-f]{40}',s)is not None,GATED=g is False or type(g)is str and g in ['auto','manual'],SIBLINGS_COUNT=type(files)is list and 1<=len(files)<=128,RECORD_TYPES=all(type(v)is dict for v in rows),NAME_BOUNDS_ASCII=validnames,NO_DUPLICATES=validnames and len(names)==len(set(names)),ORIGINAL_COMPONENT_RULE=not original,REVISED_COMPONENT_RULE=revised)
 ready=all(v for k,v in pred.items() if k!='ORIGINAL_COMPONENT_RULE');projection=None
 if ready:
  card=y.get('cardData');selected={k:bounded(card[k]) for k in FIELDS if k in card} if type(card)is dict else 'UNKNOWN_CARD_NOT_OBJECT_OR_ABSENT'
  projection=dict(id=y['id'],foreign_model_revision=s,gated=g,listed_filenames=names,future_root_document_candidates=[n for n in DOCS if n in names],selected_card_metadata=selected,root_library_name=bounded(y.get('library_name')),root_pipeline_tag=bounded(y.get('pipeline_tag')),exploratory_changed_filename_rule_not_original_LR156_admission=True)
 return dict(strict_JSON=True,predicates=pred,failed=[k for k,v in pred.items() if not v],original_bad_name_indices=original,projection=projection)
