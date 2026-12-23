import json,hashlib
from urllib.parse import urlparse
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
PACKAGES=(('timm','0.9.16','timm-0.9.16-py3-none-any.whl'),('ftfy','6.1.3','ftfy-6.1.3-py3-none-any.whl'),('huggingface_hub','0.20.3','huggingface_hub-0.20.3-py3-none-any.whl'),('sentencepiece','0.2.0','sentencepiece-0.2.0-cp312-cp312-win_amd64.whl'),('safetensors','0.4.2','safetensors-0.4.2-cp38-abi3-win_amd64.whl'),('wcwidth','0.2.13','wcwidth-0.2.13-py2.py3-none-any.whl'))
EXPECTED=tuple('https://pypi.org/pypi/'+n+'/'+v+'/json' for n,v,f in PACKAGES)

def entity_ready(r,b,i):
 if type(i)!=int or not 0<=i<6 or not isinstance(r,dict) or type(b)!=bytes or len(b)>2**21 or type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[i] or r.get('resolved_url')!=EXPECTED[i] or r.get('content_type')!='application/json' or r.get('error')is not None:return False
 encoding=r.get('content_encoding','identity');stream=r.get('stream');return isinstance(encoding,str) and encoding.lower()in ('','identity') and isinstance(stream,dict) and stream.get('complete')is True and stream.get('eof_seen')is True and stream.get('termination')=='eof' and stream.get('exception')is None and (stream.get('declared_length_matches')is True or stream.get('declared_length_matches')is None)

def transfer_complete(r):
 stream=r.get('stream');return r.get('error')is None and type(r.get('status'))is int and isinstance(stream,dict) and stream.get('complete')is True and stream.get('eof_seen')is True and stream.get('termination')=='eof' and stream.get('exception')is None and (stream.get('declared_length_matches')is True or stream.get('declared_length_matches')is None)

def normalized(name):
 parts=[];part=''
 for c in name.lower()+'-':
  if c in '-_.':
   if part:parts.append(part);part=''
  else:part+=c
 return '-'.join(parts)

def license_field(info,key):
 v=info.get(key)
 if type(v)is str:payload=v.encode('utf-8');length=len(v);encoding='UTF8_STRING'
 else:serialized=json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False);payload=serialized.encode('utf-8');length=len(serialized);encoding='CANONICAL_JSON'
 return {'present':key in info,'type':type(v).__name__,'scalars':length,'value_SHA256':hashlib.sha256(payload).hexdigest(),'hash_encoding':encoding,'display':v if length<=256 else 'FROZEN_LONG_FIELD_OMISSION','raw_value_retained_in_analysis':True}

def wheel(f,index):
 filename=PACKAGES[index][2]
 if f.get('filename')!=filename or f.get('packagetype')!='bdist_wheel' or f.get('yanked')is not False or type(f.get('size'))!=int or not 0<f['size']<=2**26 or type(f.get('python_version'))!=str or len(f['python_version'])>64 or f.get('requires_python')is not None and type(f['requires_python'])!=str:return False
 digest=f.get('digests',{}).get('sha256') if isinstance(f.get('digests'),dict) else None;url=f.get('url')
 if type(digest)!=str or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest) or type(url)!=str or any(ord(c)<33 or ord(c)>126 for c in url) or any(c in url for c in '?%#\\'):return False
 try:
  p=urlparse(url)
  return p.scheme=='https' and p.netloc==p.hostname=='files.pythonhosted.org' and p.port is None and p.username is p.password is None and p.query==p.fragment==p.params=='' and p.path.startswith('/packages/') and p.path.split('/')[-1]==filename and all(v not in ('','.','..') for v in p.path.split('/')[1:])
 except ValueError:return False

def inspect(x,i):
 bad=dict(ready=False,reason='PINNED_DEPENDENCY_SCHEMA_NOT_READY',projection=None)
 if type(i)!=int or i not in range(6) or not isinstance(x,dict) or not isinstance(x.get('info'),dict) or not isinstance(x.get('urls'),list):return bad
 info=x['info'];name=info.get('name');deps=info.get('requires_dist');files=x['urls'];alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
 if type(name)!=str or not 0<len(name)<=100 or name[0]not in alpha or name[-1]not in alpha or any(c not in alpha+'-._' for c in name) or normalized(name)!=normalized(PACKAGES[i][0]) or info.get('version')!=PACKAGES[i][1]:return bad
 if deps is not None and (not isinstance(deps,list) or len(deps)>128 or any(type(s)!=str or len(s)<1 or len(s)>2048 for s in deps)):return bad
 if info.get('requires_python')is not None and type(info['requires_python'])!=str or not 0<len(files)<=256:return bad
 classifiers=info.get('classifiers')
 if classifiers is not None and (not isinstance(classifiers,list) or len(classifiers)>128 or any(type(s)!=str or len(s)>2048 for s in classifiers)):return bad
 seen=[];rows=[];matches=[];counts={}
 for index,f in enumerate(files):
  filename=f.get('filename') if isinstance(f,dict) else None
  if type(filename)!=str or len(filename)<1 or len(filename)>256 or filename in seen:return bad
  seen.append(filename);digest=f.get('digests',{}).get('sha256') if isinstance(f.get('digests'),dict) else None;row={'file_index':index,**{k:f.get(k) for k in ('filename','packagetype','python_version','size','requires_python','yanked','url')},'SHA256':digest,'eligible_exact_wheel':wheel(f,i)};rows.append(row);kind=f.get('packagetype');kind=kind if type(kind)==str else 'UNKNOWN_NONSTRING_PACKAGETYPE';counts[kind]=counts.get(kind,0)+1
  if filename==PACKAGES[i][2]:matches.append(row)
 selected=matches[0] if len(matches)==1 and matches[0]['eligible_exact_wheel'] else None;metadata={k:info.get(k) for k in ('name','version','requires_python','requires_dist','project_urls')};metadata['license_fields']={k:license_field(info,k) for k in ('license','license_expression')};metadata['license_classifiers']=None if classifiers is None else [s for s in classifiers if s.startswith('License ::')]
 return dict(ready=True,reason='PINNED_DEPENDENCY_RELEASE_METADATA_ONLY',projection=dict(index=i,metadata=metadata,metadata_field_presence={k:k in info for k in ('name','version','requires_python','requires_dist','project_urls','license','license_expression','classifiers')},raw_license_fields={k:info.get(k) for k in ('license','license_expression')},returned_files=len(files),file_type_counts=counts,file_descriptors=rows,selected_wheel=selected,description_readme_not_reviewed=True,prospective_candidate_not_author_pin_latest_or_compatibility=True,dependency_markers_unresolved=True,package_bytes_runtime_terms_model_ability_unverified=True))

def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(check_scalars(decode(b)),i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
