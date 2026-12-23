import re
from tools.E781_reference import decode
EXPECTED=('https://api.github.com/repos/Imageomics/bioclip','https://api.github.com/repos/Imageomics/bioclip/commits?per_page=1')
def check_scalars(v):
 if isinstance(v,str):
  if any(0xd800<=ord(c)<=0xdfff for c in v):raise ValueError('surrogate')
 elif isinstance(v,list):
  for x in v:check_scalars(x)
 elif isinstance(v,dict):
  for k,x in v.items():check_scalars(k);check_scalars(x)
 return v
def entity_ready(r,b,index):
 if type(index)!=int or index<0 or index>1 or not isinstance(r,dict) or not isinstance(b,bytes) or len(b)>512*1024:return False
 if type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[index] or r.get('resolved_url')!=EXPECTED[index] or r.get('error') is not None or r.get('content_type') not in ('application/json','application/vnd.github+json'):return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 if not isinstance(e,str) or e.lower() not in ('','identity') or not isinstance(s,dict):return False
 return s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)
def inspect(x,i):
 if i==0:
  valid=isinstance(x,dict) and type(x.get('id'))==int and x['id']>0 and x.get('full_name')=='Imageomics/bioclip' and x.get('html_url')=='https://github.com/Imageomics/bioclip' and x.get('private') is False and isinstance(x.get('default_branch'),str) and 0<len(x['default_branch'])<=256
  if not valid:return {'ready':False,'reason':'REPOSITORY_IDENTITY_NOT_READY','projection':None}
  license=x.get('license');l=None
  if isinstance(license,dict):
   l={}
   for k in ('key','name','spdx_id','url'):
    v=license.get(k);l[k]=v if v is None or type(v)in (str,bool,int,float) else 'UNKNOWN_NONSCALAR_RAW_PRESERVED'
  desc=x.get('description')
  if desc is not None and (not isinstance(desc,str) or len(desc)>1024):desc='OMITTED_BY_FROZEN_PROJECTION_LIMIT_OR_TYPE_RAW_PRESERVED'
  return dict(ready=True,reason='REPOSITORY_IDENTITY_METADATA_ONLY',projection=dict(repository_id=x['id'],full_name=x['full_name'],html_url=x['html_url'],default_branch=x['default_branch'],description=desc,archived=x.get('archived'),disabled=x.get('disabled'),repository_implementation_language=x.get('language'),license_metadata_assertion=l,license_or_ability_verified=False))
 if i!=1:return dict(ready=False,reason='INDEX_NOT_READY',projection=None)
 if not isinstance(x,list) or len(x)!=1 or not isinstance(x[0],dict):return dict(ready=False,reason='COMMIT_LIST_NOT_READY',projection=None)
 r=x[0];s=r.get('sha');valid=isinstance(s,str) and len(s)==40 and all(c in '0123456789abcdef' for c in s) and r.get('url')==EXPECTED[0]+'/commits/'+s and r.get('html_url')=='https://github.com/Imageomics/bioclip/commit/'+s
 return dict(ready=valid,reason='DEFAULT_COMMIT_METADATA_ONLY' if valid else 'COMMIT_ID_OR_LINKS_NOT_READY',projection=dict(git_commit_OID=s,API_url=r['url'],html_url=r['html_url'],endpoint_default_selection_not_verified_branch_lineage=True,tree_README_weights_not_verified=True) if valid else None)
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:x=check_scalars(decode(b))
 except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
 return inspect(x,i)
