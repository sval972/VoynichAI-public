import json,re,hashlib
from urllib.parse import urlsplit
from tools.E781_contract import strict_json
from tools.E844_io import scalar
PACKAGES=[('timm','0.9.16','timm-0.9.16-py3-none-any.whl'),('ftfy','6.1.3','ftfy-6.1.3-py3-none-any.whl'),('huggingface_hub','0.20.3','huggingface_hub-0.20.3-py3-none-any.whl'),('sentencepiece','0.2.0','sentencepiece-0.2.0-cp312-cp312-win_amd64.whl'),('safetensors','0.4.2','safetensors-0.4.2-cp38-abi3-win_amd64.whl'),('wcwidth','0.2.13','wcwidth-0.2.13-py2.py3-none-any.whl')]
URLS=['https://pypi.org/pypi/'+n+'/'+v+'/json' for n,v,f in PACKAGES];CAP=2097152;TOTAL=6*CAP
HEADERS={'User-Agent':'VoynichAI bounded pinned dependency metadata research','Accept':'application/json','Accept-Encoding':'identity'}

def expected_plan():return dict(URLs=URLS,max_GETs=6,per_entity_cap=CAP,total_entity_cap=TOTAL,no_redirect_retry_or_substitution=True,fixed_six_independent_metadata_requests=True)
def plan(v):
 if v!=expected_plan() or any(type(v[k])is not int for k in ['max_GETs','per_entity_cap','total_entity_cap']) or v['no_redirect_retry_or_substitution']is not True or v['fixed_six_independent_metadata_requests']is not True:raise ValueError('exact six-request plan')
 return True

def entity_ready(r,b,i):
 if type(i)is not int or not 0<=i<6 or type(r)is not dict or type(b)is not bytes or len(b)>CAP or type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[i] or r.get('resolved_url')!=URLS[i] or r.get('content_type')!='application/json' or r.get('error')is not None:return False
 e=r.get('content_encoding','identity');s=r.get('stream');return type(e)is str and e.casefold()in ['','identity'] and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)

def transfer_complete(r):
 s=r.get('stream');return r.get('error')is None and type(r.get('status'))is int and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)

def license_field(info,key):
 value=info.get(key);encoded=value.encode('utf8') if isinstance(value,str) else json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf8');length=len(value) if isinstance(value,str) else len(encoded.decode('utf8'))
 return dict(present=key in info,type=type(value).__name__,scalars=length,value_SHA256=hashlib.sha256(encoded).hexdigest(),hash_encoding='UTF8_STRING' if isinstance(value,str) else 'CANONICAL_JSON',display=value if length<=256 else 'FROZEN_LONG_FIELD_OMISSION',raw_value_retained_in_analysis=True)

def wheel(v,index):
 name=PACKAGES[index][2]
 if v.get('filename')!=name or v.get('packagetype')!='bdist_wheel' or v.get('yanked')is not False or type(v.get('size'))is not int or not 1<=v['size']<=67108864 or type(v.get('python_version'))is not str or len(v['python_version'])>64 or v.get('requires_python')is not None and type(v['requires_python'])is not str:return False
 h=v.get('digests',{}).get('sha256') if type(v.get('digests'))is dict else None;u=v.get('url')
 if type(h)is not str or re.fullmatch('[0-9a-f]{64}',h)is None or type(u)is not str or not u.isascii() or any(ord(c)<=32 or ord(c)==127 for c in u) or any(c in u for c in ['?','#','\\','%']):return False
 try:
  p=urlsplit(u);return p.scheme=='https' and p.netloc=='files.pythonhosted.org' and p.hostname=='files.pythonhosted.org' and p.port is None and p.username is None and p.password is None and not p.query and not p.fragment and p.path.startswith('/packages/') and p.path.rsplit('/',1)[-1]==name and all(s not in ['', '.', '..'] for s in p.path.split('/')[1:])
 except ValueError:return False

def inspect(x,i):
 bad=dict(ready=False,reason='PINNED_DEPENDENCY_SCHEMA_NOT_READY',projection=None)
 if type(i)is not int or not 0<=i<6 or type(x)is not dict or type(x.get('info'))is not dict or type(x.get('urls'))is not list:return bad
 info=x['info'];name=info.get('name');deps=info.get('requires_dist');files=x['urls'];expected_name,version,filename=PACKAGES[i]
 if type(name)is not str or re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9_.-]{0,98}[A-Za-z0-9])?',name)is None or re.sub('[-_.]+','-',name).lower()!=re.sub('[-_.]+','-',expected_name).lower() or info.get('version')!=version or deps is not None and (type(deps)is not list or len(deps)>128 or any(type(d)is not str or not 1<=len(d)<=2048 for d in deps)) or info.get('requires_python')is not None and type(info['requires_python'])is not str or not 1<=len(files)<=256:return bad
 classifiers=info.get('classifiers')
 if classifiers is not None and (type(classifiers)is not list or len(classifiers)>128 or any(type(c)is not str or len(c)>2048 for c in classifiers)):return bad
 rows=[];seen=set();matching=[];counts={}
 for j,f in enumerate(files):
  if type(f)is not dict or type(f.get('filename'))is not str or not 1<=len(f['filename'])<=256 or f['filename']in seen:return bad
  seen.add(f['filename']);h=f.get('digests',{}).get('sha256') if type(f.get('digests'))is dict else None;row=dict(file_index=j,**{k:f.get(k) for k in ['filename','packagetype','python_version','size','requires_python','yanked','url']},SHA256=h,eligible_exact_wheel=wheel(f,i));rows.append(row);kind=f.get('packagetype');kind=kind if type(kind)is str else 'UNKNOWN_NONSTRING_PACKAGETYPE';counts[kind]=counts.get(kind,0)+1
  if f['filename']==filename:matching.append(row)
 selected=matching[0] if len(matching)==1 and matching[0]['eligible_exact_wheel'] else None
 metadata={k:info.get(k) for k in ['name','version','requires_python','requires_dist','project_urls']};metadata['license_fields']={k:license_field(info,k) for k in ['license','license_expression']};metadata['license_classifiers']=None if classifiers is None else [c for c in classifiers if c.startswith('License ::')]
 return dict(ready=True,reason='PINNED_DEPENDENCY_RELEASE_METADATA_ONLY',projection=dict(index=i,metadata=metadata,metadata_field_presence={k:k in info for k in ['name','version','requires_python','requires_dist','project_urls','license','license_expression','classifiers']},raw_license_fields={k:info.get(k) for k in ['license','license_expression']},returned_files=len(files),file_type_counts=counts,file_descriptors=rows,selected_wheel=selected,description_readme_not_reviewed=True,prospective_candidate_not_author_pin_latest_or_compatibility=True,dependency_markers_unresolved=True,package_bytes_runtime_terms_model_ability_unverified=True))

def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(scalar(strict_json(b)),i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
