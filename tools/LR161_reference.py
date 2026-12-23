import json
from urllib.parse import urlparse
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
EXPECTED=('https://pypi.org/pypi/open_clip_torch/2.24.0/json',);WHEEL='open_clip_torch-2.24.0-py3-none-any.whl'
def entity_ready(r,b,i):
 if type(i)!=int or i!=0 or not isinstance(r,dict) or type(b)!=bytes or len(b)>2*1024**2 or type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[0] or r.get('resolved_url')!=EXPECTED[0] or r.get('content_type')!='application/json' or r.get('error')is not None:return False
 e=r.get('content_encoding','identity');s=r.get('stream');return isinstance(e,str) and e.lower()in ('','identity') and isinstance(s,dict) and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def field(v):return 'UNKNOWN_RAW_PRESERVED_FIELD_LIMIT' if len(json.dumps(v,ensure_ascii=True,separators=(',',':'),allow_nan=False))>4096 else v
def wheel(v):
 if v.get('filename')!=WHEEL or v.get('packagetype')!='bdist_wheel' or v.get('python_version')!='py3' or v.get('yanked')is not False or type(v.get('size'))!=int or v['size']<1 or v['size']>2**24:return False
 h=v.get('digests',{}).get('sha256') if isinstance(v.get('digests'),dict) else None;u=v.get('url')
 if not isinstance(h,str) or len(h)!=64 or any(c not in '0123456789abcdef' for c in h) or not isinstance(u,str) or '?'in u or '#'in u or any(ord(c)>127 or ord(c)<33 or ord(c)==127 for c in u):return False
 try:
  p=urlparse(u)
  return p.scheme=='https' and p.netloc in ('files.pythonhosted.org','files.pythonhosted.org:443') and p.hostname=='files.pythonhosted.org' and p.port in (None,443) and p.username is None and p.password is None and p.query==p.fragment==p.params=='' and p.path.startswith('/packages/') and p.path.split('/')[-1]==WHEEL
 except ValueError:return False
def inspect(x,i):
 bad=dict(ready=False,reason='PINNED_PACKAGE_SCHEMA_NOT_READY',projection=None)
 if i!=0 or not isinstance(x,dict) or not isinstance(x.get('info'),dict) or not isinstance(x.get('urls'),list):return bad
 m=x['info'];name=m.get('name');deps=m.get('requires_dist');files=x['urls'];alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
 if not isinstance(name,str) or not 1<=len(name)<=100 or name[0]not in alpha or name[-1]not in alpha or any(c not in alpha+'_.-' for c in name):return bad
 components=[];current=''
 for c in name.lower()+'-':
  if c in '-_.':
   if current:components.append(current);current=''
  else:current+=c
 if '-'.join(components)!='open-clip-torch' or m.get('version')!='2.24.0' or not isinstance(deps,list) or not 1<=len(deps)<=128 or any(type(s)!=str or not 1<=len(s)<=2048 for s in deps) or m.get('requires_python')is not None and type(m['requires_python'])!=str or not 0<len(files)<=32:return bad
 seen=[];rows=[];matches=[]
 for j,f in enumerate(files):
  n=f.get('filename') if isinstance(f,dict) else None
  if not isinstance(n,str) or not 1<=len(n)<=256 or n in seen:return bad
  seen.append(n);h=f.get('digests',{}).get('sha256') if isinstance(f.get('digests'),dict) else None;row={'file_index':j,**{k:field(f.get(k)) for k in ('filename','packagetype','python_version','size','requires_python','yanked','url')},'SHA256':field(h),'eligible_exact_wheel':wheel(f)};rows.append(row)
  if n==WHEEL:matches.append(row)
 selected=matches[0] if len(matches)==1 and matches[0]['eligible_exact_wheel'] else None;metadata={k:field(m.get(k)) for k in ('name','version','requires_python','license','license_expression','project_urls','summary')};metadata['requires_dist']=deps
 return dict(ready=True,reason='PINNED_CANDIDATE_PACKAGE_METADATA_ONLY',projection=dict(metadata=metadata,metadata_field_presence={k:k in m for k in metadata},returned_files=len(files),file_descriptors=rows,selected_wheel=selected,description_readme_not_reviewed=True,version_candidate_not_authors_pin_latest_or_compatibility_claim=True,dependency_markers_unresolved=True,wheel_bytes_tags_contents_runtime_terms_ability_unverified=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(check_scalars(decode(b)),i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
