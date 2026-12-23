import json
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
EXPECTED=('https://huggingface.co/api/models/imageomics/bioclip',)
def entity_ready(r,b,i):
 if type(i)!=int or i!=0 or not isinstance(r,dict) or not isinstance(b,bytes) or len(b)>512*1024:return False
 if type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[0] or r.get('resolved_url')!=EXPECTED[0] or r.get('error')is not None or r.get('content_type') not in ('application/json','application/vnd.github+json'):return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 return isinstance(e,str) and e.lower() in ('','identity') and isinstance(s,dict) and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def field(v):
 if len(json.dumps(v,separators=(',',':'),ensure_ascii=True,allow_nan=False))>4096:return 'UNKNOWN_RAW_PRESERVED_FIELD_LIMIT'
 return v
def inspect(x,i):
 bad={'ready':False,'reason':'MODEL_METADATA_NOT_READY','projection':None}
 if i!=0 or not isinstance(x,dict) or x.get('id')!='imageomics/bioclip' or ('modelId'in x and x['modelId']!='imageomics/bioclip') or x.get('private')is not False:return bad
 oid=x.get('sha');gate=x.get('gated');rows=x.get('siblings')
 if not isinstance(oid,str) or len(oid)!=40 or any(c not in '0123456789abcdef' for c in oid) or not(gate is False or type(gate)==str and gate in ('auto','manual')) or not isinstance(rows,list) or not 1<=len(rows)<=128:return bad
 names=[];allowed='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-';first=allowed[:-3]
 for row in rows:
  name=row.get('rfilename') if isinstance(row,dict) else None
  if not isinstance(name,str) or len(name)>192 or name in names:return bad
  for part in name.split('/'):
   if not part or part[0] not in first or any(c not in allowed for c in part):return bad
  names.append(name)
 raw=x.get('cardData')
 if isinstance(raw,dict):card={k:field(raw[k]) for k in ('license','library_name','tags','datasets','language','pipeline_tag') if k in raw}
 else:card='UNKNOWN_CARD_NOT_OBJECT_OR_ABSENT'
 candidates=[n for n in ('README.md','open_clip_config.json','config.json','preprocessor_config.json','LICENSE','LICENSE.txt') if n in names]
 return dict(ready=True,reason='REPOSITORY_METADATA_ONLY',projection=dict(id=x['id'],foreign_model_revision=oid,private=False,gated=gate,listed_filenames=names,future_root_document_candidates=candidates,selected_card_metadata=card,root_library_name=field(x.get('library_name')),root_pipeline_tag=field(x.get('pipeline_tag')),metadata_labels_not_file_content_terms_ability_or_overlap=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:x=check_scalars(decode(b));return inspect(x,i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
