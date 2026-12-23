import re
from tools.E781_contract import strict_json
from tools.E844_io import scalar
URLS=['https://api.github.com/repos/Imageomics/bioclip','https://api.github.com/repos/Imageomics/bioclip/commits?per_page=1'];CAP=524288
HEADERS={'User-Agent':'VoynichAI bounded botanical model metadata research','Accept':'application/json','Accept-Encoding':'identity'}
def plan(v):
 if type(v)is not dict or v!=dict(URLs=URLS,max_GETs=2,per_entity_cap=CAP,total_entity_cap=2*CAP,no_redirect_retry_or_substitution=True,second_request_requires_first_identity=True) or type(v['max_GETs'])is not int or type(v['per_entity_cap'])is not int or type(v['total_entity_cap'])is not int or v['no_redirect_retry_or_substitution'] is not True or v['second_request_requires_first_identity'] is not True:raise ValueError('exact two-request plan')
 return True
def entity_ready(r,b,index):
 if type(index)is not int or index not in [0,1] or type(r)is not dict or type(b)is not bytes or len(b)>CAP:return False
 if type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[index] or r.get('resolved_url')!=URLS[index] or r.get('content_type') not in ['application/json','application/vnd.github+json'] or r.get('error') is not None:return False
 enc=r.get('content_encoding','identity');s=r.get('stream')
 return type(enc)is str and enc.casefold() in ['','identity'] and type(s)is dict and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)
def inspect(v,index):
 if index==0:
  ready=type(v)is dict and type(v.get('id'))is int and v['id']>0 and v.get('full_name')=='Imageomics/bioclip' and v.get('html_url')=='https://github.com/Imageomics/bioclip' and v.get('private') is False and type(v.get('default_branch'))is str and 1<=len(v['default_branch'])<=256
  if not ready:return dict(ready=False,reason='REPOSITORY_IDENTITY_NOT_READY',projection=None)
  license=v.get('license');fields={k:license.get(k) for k in ['key','name','spdx_id','url']} if type(license)is dict else None
  if fields is not None:fields={k:x if x is None or type(x)in [str,bool,int,float] else 'UNKNOWN_NONSCALAR_RAW_PRESERVED' for k,x in fields.items()}
  description=v.get('description');description=description if description is None or type(description)is str and len(description)<=1024 else 'OMITTED_BY_FROZEN_PROJECTION_LIMIT_OR_TYPE_RAW_PRESERVED'
  return dict(ready=True,reason='REPOSITORY_IDENTITY_METADATA_ONLY',projection=dict(repository_id=v['id'],full_name=v['full_name'],html_url=v['html_url'],default_branch=v['default_branch'],description=description,archived=v.get('archived'),disabled=v.get('disabled'),repository_implementation_language=v.get('language'),license_metadata_assertion=fields,license_or_ability_verified=False))
 if index!=1:return dict(ready=False,reason='INDEX_NOT_READY',projection=None)
 if type(v)is not list or len(v)!=1 or type(v[0])is not dict:return dict(ready=False,reason='COMMIT_LIST_NOT_READY',projection=None)
 x=v[0];sha=x.get('sha');ready=type(sha)is str and re.fullmatch('[0-9a-f]{40}',sha) is not None and x.get('url')=='https://api.github.com/repos/Imageomics/bioclip/commits/'+sha and x.get('html_url')=='https://github.com/Imageomics/bioclip/commit/'+sha
 return dict(ready=ready,reason='DEFAULT_COMMIT_METADATA_ONLY' if ready else 'COMMIT_ID_OR_LINKS_NOT_READY',projection=dict(git_commit_OID=sha,API_url=x['url'],html_url=x['html_url'],endpoint_default_selection_not_verified_branch_lineage=True,tree_README_weights_not_verified=True) if ready else None)
def analyze(r,b,index):
 if not entity_ready(r,b,index):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:v=scalar(strict_json(b))
 except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
 return inspect(v,index)
