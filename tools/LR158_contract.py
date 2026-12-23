import hashlib,re
from tools.E781_contract import strict_json
from tools.E844_io import scalar
from tools import LR158_io as io
PIN='ce901ab3c6a913f9e9ef94ce6d27761069f4f01c';URLS=['https://huggingface.co/api/models/imageomics/bioclip/revision/'+PIN+'?blobs=true'];CAP=524288
HEADERS={'User-Agent':'VoynichAI bounded pinned weight file metadata research','Accept':'application/json','Accept-Encoding':'identity'}
DOC_PATHS={'README.md':'results/LR157/v1/run/document_00.txt','open_clip_config.json':'results/LR157/v1/run/document_01.txt'}
def expected_docs(paths=DOC_PATHS):
 out={}
 for n,p in paths.items():
  b=io.local(p).read_bytes();out[n]=dict(size=len(b),blobId=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
 return out
def plan(v):
 expected=dict(URLs=URLS,max_GETs=1,per_entity_cap=CAP,total_entity_cap=CAP,no_redirect_retry_or_substitution=True,single_metadata_request_only=True)
 if v!=expected or any(type(v[k])is not int for k in ['max_GETs','per_entity_cap','total_entity_cap']) or v['no_redirect_retry_or_substitution']is not True or v['single_metadata_request_only']is not True:raise ValueError('exact one-request plan')
 return True
def entity_ready(r,b,index):
 if type(index)is not int or index!=0 or type(r)is not dict or type(b)is not bytes or len(b)>CAP:return False
 if type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[0] or r.get('resolved_url')!=URLS[0] or r.get('content_type') not in ['application/json','application/vnd.github+json'] or r.get('error')is not None:return False
 enc=r.get('content_encoding','identity');s=r.get('stream')
 return type(enc)is str and enc.casefold() in ['','identity'] and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def inspect(x,index,docs):
 bad=dict(ready=False,reason='PINNED_FILE_METADATA_NOT_READY',projection=None)
 if index!=0 or type(x)is not dict or x.get('id')!='imageomics/bioclip' or 'modelId'in x and x['modelId']!='imageomics/bioclip' or x.get('private')is not False or x.get('sha')!=PIN:return bad
 gate=x.get('gated');rows=x.get('siblings')
 if not(gate is False or type(gate)is str and gate in ['auto','manual']) or type(rows)is not list or not 1<=len(rows)<=128:return bad
 files={}
 for row in rows:
  n=row.get('rfilename') if type(row)is dict else None
  if type(n)is not str or len(n)>192 or n in files or any(re.fullmatch('[.]?[A-Za-z0-9][A-Za-z0-9_.-]*',c)is None for c in n.split('/')):return bad
  files[n]=row
 selected={}
 for n in ['README.md','open_clip_config.json','open_clip_pytorch_model.bin']:
  v=files.get(n)
  if type(v)is not dict or type(v.get('size'))is not int or v['size']<=0 or type(v.get('blobId'))is not str or re.fullmatch('[0-9a-f]{40}',v['blobId'])is None:return bad
  selected[n]=dict(size=v['size'],blobId=v['blobId'])
  if n in docs:
   if selected[n]!=docs[n]:return bad
  else:
   l=v.get('lfs')
   if type(l)is not dict or type(l.get('size'))is not int or not 1<=l['size']<=2147483648 or l['size']!=v['size'] or type(l.get('sha256'))is not str or re.fullmatch('[0-9a-f]{64}',l['sha256'])is None or type(l.get('pointerSize'))is not int or not 1<=l['pointerSize']<=1024:return bad
   selected[n]['lfs']={k:l[k] for k in ['size','sha256','pointerSize']}
 return dict(ready=True,reason='PINNED_FILE_METADATA_ONLY',projection=dict(id=x['id'],foreign_model_revision=PIN,gated=gate,selected_files=selected,documents_match_retained_LR157_Gitblob_bytes=True,weight_bytes_not_downloaded_or_verified=True,future_weight_locator='https://huggingface.co/imageomics/bioclip/resolve/'+PIN+'/open_clip_pytorch_model.bin',metadata_not_complete_terms_safety_compatibility_overlap_or_ability=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(scalar(strict_json(b)),i,expected_docs())
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_OR_DOCUMENT_CHECK_NOT_READY',projection=None)
