import re,json
from urllib.parse import urlsplit
from tools.E781_contract import strict_json
from tools.E844_io import scalar
VERSION='2.24.0';URLS=['https://pypi.org/pypi/open_clip_torch/2.24.0/json'];CAP=2097152;WHEEL='open_clip_torch-2.24.0-py3-none-any.whl'
HEADERS={'User-Agent':'VoynichAI bounded pinned OpenCLIP package metadata research','Accept':'application/json','Accept-Encoding':'identity'}
def plan(v):
 if v!=dict(URLs=URLS,max_GETs=1,per_entity_cap=CAP,total_entity_cap=CAP,no_redirect_retry_or_substitution=True,single_metadata_request_only=True) or any(type(v[k])is not int for k in ['max_GETs','per_entity_cap','total_entity_cap']) or v['no_redirect_retry_or_substitution']is not True or v['single_metadata_request_only']is not True:raise ValueError('exact one-request plan')
 return True
def entity_ready(r,b,i):
 if type(i)is not int or i!=0 or type(r)is not dict or type(b)is not bytes or len(b)>CAP or type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[0] or r.get('resolved_url')!=URLS[0] or r.get('content_type')!='application/json' or r.get('error')is not None:return False
 e=r.get('content_encoding','identity');s=r.get('stream');return type(e)is str and e.casefold()in ['','identity'] and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def bounded(v):return v if len(json.dumps(v,ensure_ascii=True,allow_nan=False,separators=(',',':')))<=4096 else 'UNKNOWN_RAW_PRESERVED_FIELD_LIMIT'
def wheel(v):
 if v.get('filename')!=WHEEL or v.get('packagetype')!='bdist_wheel' or v.get('python_version')!='py3' or v.get('yanked')is not False or type(v.get('size'))is not int or not 1<=v['size']<=16777216:return False
 digest=v.get('digests',{}).get('sha256') if type(v.get('digests'))is dict else None;u=v.get('url')
 if type(digest)is not str or re.fullmatch('[0-9a-f]{64}',digest)is None or type(u)is not str or not u.isascii() or '?'in u or '#'in u or any(ord(c)<=32 or ord(c)==127 for c in u):return False
 try:p=urlsplit(u);return p.scheme=='https' and p.hostname=='files.pythonhosted.org' and p.netloc in ['files.pythonhosted.org','files.pythonhosted.org:443'] and p.port in [None,443] and p.username is None and p.password is None and not p.query and not p.fragment and p.path.startswith('/packages/') and p.path.rsplit('/',1)[-1]==WHEEL
 except ValueError:return False
def inspect(x,i):
 bad=dict(ready=False,reason='PINNED_PACKAGE_SCHEMA_NOT_READY',projection=None)
 if i!=0 or type(x)is not dict or type(x.get('info'))is not dict or type(x.get('urls'))is not list:return bad
 info=x['info'];name=info.get('name');deps=info.get('requires_dist');files=x['urls']
 if type(name)is not str or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,99}',name)is None or re.sub('[-_.]+','-',name).lower()!='open-clip-torch' or info.get('version')!=VERSION or type(deps)is not list or not 1<=len(deps)<=128 or any(type(d)is not str or not 1<=len(d)<=2048 for d in deps) or info.get('requires_python')is not None and type(info['requires_python'])is not str or not 1<=len(files)<=32:return bad
 seen=set();rows=[];matching=[]
 for index,v in enumerate(files):
  if type(v)is not dict or type(v.get('filename'))is not str or not 1<=len(v['filename'])<=256 or v['filename']in seen:return bad
  seen.add(v['filename']);digest=v.get('digests',{}).get('sha256') if type(v.get('digests'))is dict else None
  row=dict(file_index=index,**{k:bounded(v.get(k)) for k in ['filename','packagetype','python_version','size','requires_python','yanked','url']},SHA256=bounded(digest),eligible_exact_wheel=wheel(v));rows.append(row)
  if v['filename']==WHEEL:matching.append(row)
 selected=matching[0] if len(matching)==1 and matching[0]['eligible_exact_wheel'] else None
 metadata={k:bounded(info.get(k)) for k in ['name','version','requires_python','license','license_expression','project_urls','summary']};metadata['requires_dist']=deps
 return dict(ready=True,reason='PINNED_CANDIDATE_PACKAGE_METADATA_ONLY',projection=dict(metadata=metadata,metadata_field_presence={k:k in info for k in metadata},returned_files=len(files),file_descriptors=rows,selected_wheel=selected,description_readme_not_reviewed=True,version_candidate_not_authors_pin_latest_or_compatibility_claim=True,dependency_markers_unresolved=True,wheel_bytes_tags_contents_runtime_terms_ability_unverified=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(scalar(strict_json(b)),i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
