import re,json
from tools.E781_contract import strict_json
from tools.E844_io import scalar
URLS=['https://huggingface.co/api/models/imageomics/bioclip'];CAP=524288
HEADERS={'User-Agent':'VoynichAI bounded botanical weight repository metadata research','Accept':'application/json','Accept-Encoding':'identity'}
FIELDS=['license','library_name','tags','datasets','language','pipeline_tag']
DOCS=['README.md','open_clip_config.json','config.json','preprocessor_config.json','LICENSE','LICENSE.txt']
def plan(v):
 expected=dict(URLs=URLS,max_GETs=1,per_entity_cap=CAP,total_entity_cap=CAP,no_redirect_retry_or_substitution=True,single_metadata_request_only=True)
 if v!=expected or any(type(v[k])is not int for k in ['max_GETs','per_entity_cap','total_entity_cap']) or v['no_redirect_retry_or_substitution']is not True or v['single_metadata_request_only']is not True:raise ValueError('exact one-request plan')
 return True
def entity_ready(r,b,index):
 if type(index)is not int or index!=0 or type(r)is not dict or type(b)is not bytes or len(b)>CAP:return False
 if type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[0] or r.get('resolved_url')!=URLS[0] or r.get('content_type') not in ['application/json','application/vnd.github+json'] or r.get('error')is not None:return False
 enc=r.get('content_encoding','identity');s=r.get('stream')
 return type(enc)is str and enc.casefold() in ['','identity'] and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def bounded(v):
 return v if len(json.dumps(v,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode('ascii'))<=4096 else 'UNKNOWN_RAW_PRESERVED_FIELD_LIMIT'
def inspect(v,index):
 bad=dict(ready=False,reason='MODEL_METADATA_NOT_READY',projection=None)
 if index!=0 or type(v)is not dict or v.get('id')!='imageomics/bioclip' or 'modelId'in v and v['modelId']!='imageomics/bioclip' or v.get('private')is not False:return bad
 s=v.get('sha');g=v.get('gated');files=v.get('siblings')
 if type(s)is not str or re.fullmatch('[0-9a-f]{40}',s)is None or not(g is False or type(g)is str and g in ['auto','manual']) or type(files)is not list or not 1<=len(files)<=128:return bad
 names=[]
 for item in files:
  n=item.get('rfilename') if type(item)is dict else None
  if type(n)is not str or len(n)>192 or n in names or any(re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',c)is None for c in n.split('/')):return bad
  names.append(n)
 card=v.get('cardData');selected={k:bounded(card[k]) for k in FIELDS if k in card} if type(card)is dict else 'UNKNOWN_CARD_NOT_OBJECT_OR_ABSENT'
 return dict(ready=True,reason='REPOSITORY_METADATA_ONLY',projection=dict(id=v['id'],foreign_model_revision=s,private=False,gated=g,listed_filenames=names,future_root_document_candidates=[n for n in DOCS if n in names],selected_card_metadata=selected,root_library_name=bounded(v.get('library_name')),root_pipeline_tag=bounded(v.get('pipeline_tag')),metadata_labels_not_file_content_terms_ability_or_overlap=True))
def analyze(r,b,index):
 if not entity_ready(r,b,index):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:v=scalar(strict_json(b));return inspect(v,index)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
