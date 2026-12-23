import json,re,hashlib,itertools
from urllib.parse import urlparse
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars

def order():
 result=[('cp312','cp312','win_amd64')]
 for minor in reversed(range(2,13)):result.append(('cp3'+str(minor),'abi3','win_amd64'))
 result.append(('py3','none','any'));return result

def canonical_name(s):
 out=[];pending=False
 for c in s.lower():
  if c in '-_.':
   if not pending:out.append('-');pending=True
  else:out.append(c);pending=False
 return ''.join(out)

def descriptor(row):
 filename=row['filename'];h=row.get('digests',{}).get('sha256') if isinstance(row.get('digests'),dict) else None;u=row.get('url')
 if row.get('packagetype')!='bdist_wheel' or row.get('yanked')is not False or type(row.get('size'))!=int or not 0<row['size']<=2**26 or type(row.get('python_version'))!=str or len(row['python_version'])>64 or row.get('requires_python')is not None and type(row['requires_python'])!=str or type(h)!=str or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):return None
 if type(u)!=str or any(ord(c)<33 or ord(c)>126 for c in u) or any(c in u for c in '?%#\\'):return None
 try:
  p=urlparse(u)
  if not (p.scheme=='https' and p.netloc==p.hostname=='files.pythonhosted.org' and p.port is None and p.username is p.password is None and p.query==p.fragment==p.params=='' and p.path.startswith('/packages/') and p.path.split('/')[-1]==filename and all(c not in ('','.','..') for c in p.path.split('/')[1:])):return None
 except ValueError:return None
 return {**{k:row.get(k) for k in ('filename','packagetype','size','python_version','requires_python','yanked','url')},'SHA256':h}

def inspect(raw):
 if len(raw)>2**21:raise ValueError('source cap')
 value=check_scalars(decode(raw));info=value.get('info') if isinstance(value,dict) else None;rows=value.get('urls') if isinstance(value,dict) else None
 if not isinstance(info,dict) or type(info.get('name'))!=str or info['name'].lower()!='safetensors' or info.get('version')!='0.4.2' or not isinstance(rows,list) or not 0<len(rows)<=256:raise ValueError('release identity/schema')
 allowed=order();reasons={};eligible=[];seen=[];alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_'
 for index,row in enumerate(rows):
  filename=row.get('filename') if isinstance(row,dict) else None
  if type(filename)!=str or not 0<len(filename)<=256 or filename in seen:raise ValueError('literal filename list')
  seen.append(filename);why=None;expanded=None;matched=None
  if row.get('packagetype')!='bdist_wheel' or not filename.endswith('.whl'):why='NOT_BDIST_WHEEL'
  elif any(ord(c)<33 or ord(c)>126 for c in filename) or '/'in filename or '\\'in filename:why='FILENAME_CHARACTERS'
  else:
   tokens=filename[:-4].split('-')
   if len(tokens)!=5 or canonical_name(tokens[0])!='safetensors' or tokens[1]!='0.4.2':why='UNSUPPORTED_NAME_VERSION_BUILD_OR_COMPONENTS'
   else:
    groups=[part.split('.') for part in tokens[2:]]
    if any(not atom or any(c not in alphabet for c in atom) for group in groups for atom in group):why='TAG_COMPONENTS'
    else:
     expanded=sorted(set(itertools.product(*[[atom.lower() for atom in group] for group in groups])));matched=[list(t) for t in allowed if t in expanded]
     if not matched:why='OUTSIDE_CONSERVATIVE_TAG_SUBSET'
  if why is None:
   d=descriptor(row)
   if d is None:why='DESCRIPTOR_PREDICATE_REFUSAL'
   else:
    rank=min(i for i,t in enumerate(allowed) if list(t)in matched);encoded=json.dumps(expanded,separators=(',',':'),ensure_ascii=True).encode('ascii');eligible.append({'source_row_index':index,'rank':rank,'descriptor':d,'expanded_tags':[list(t) for t in expanded],'expanded_tag_count':len(expanded),'expanded_tag_SHA256':hashlib.sha256(encoded).hexdigest(),'matched_allowed_tags':matched})
  if why is not None:reasons[why]=reasons.get(why,0)+1
 if len(eligible)>16:raise ValueError('no candidate truncation')
 minimum=min((c['rank'] for c in eligible),default=None);best=[c for c in eligible if c['rank']==minimum];selected=best[0] if len(best)==1 else None
 return {'target':'CPython3.12_WIN_AMD64','ordered_tag_subset':[list(t) for t in allowed],'source_file_count':len(rows),'rejection_reason_counts':reasons,'qualified_candidates':eligible,'qualified_count':len(eligible),'best_rank':minimum,'best_rank_count':len(best),'selected_candidate':selected,'unique_best':selected is not None,'prediction_unique_rank0':selected is not None and selected['rank']==0,'parser':'packaging26.3_vs_independent_manual','original_LR162_negative_unchanged':True,'exploratory_after_negative':True,'no_package_bytes_or_runtime_compatibility_proof':True}
