import re,json,hashlib
from urllib.parse import urlsplit
from tools.E781_contract import strict_json
from tools.E844_io import scalar
from tools.E863_tooling import parser
ORDER=[('cp312','cp312','win_amd64')]+[('cp3'+str(m),'abi3','win_amd64') for m in range(12,1,-1)]+[('py3','none','any')]

def descriptor(row):
 n=row['filename'];h=row.get('digests',{}).get('sha256') if type(row.get('digests'))is dict else None;url=row.get('url')
 if row.get('packagetype')!='bdist_wheel' or row.get('yanked')is not False or type(row.get('size'))is not int or not 1<=row['size']<=67108864 or type(row.get('python_version'))is not str or len(row['python_version'])>64 or row.get('requires_python')is not None and type(row['requires_python'])is not str or type(h)is not str or re.fullmatch('[0-9a-f]{64}',h)is None:return None
 if type(url)is not str or not url.isascii() or any(ord(c)<=32 or ord(c)==127 for c in url) or any(c in url for c in ['?','#','\\','%']):return None
 try:
  p=urlsplit(url)
  if not (p.scheme=='https' and p.netloc==p.hostname=='files.pythonhosted.org' and p.port is None and p.username is p.password is None and not p.query and not p.fragment and p.path.startswith('/packages/') and p.path.rsplit('/',1)[-1]==n and all(v not in ['', '.', '..'] for v in p.path.split('/')[1:])):return None
 except ValueError:return None
 return {**{k:row.get(k) for k in ['filename','packagetype','size','python_version','requires_python','yanked','url']},'SHA256':h}

def inspect(raw):
 parse=parser()
 if len(raw)>2097152:raise ValueError('metadata bound')
 data=scalar(strict_json(raw));info=data.get('info') if type(data)is dict else None;rows=data.get('urls') if type(data)is dict else None
 if type(info)is not dict or type(info.get('name'))is not str or info['name'].lower()!='safetensors' or info.get('version')!='0.4.2' or type(rows)is not list or not 1<=len(rows)<=256:raise ValueError('fixed release metadata')
 candidates=[];reasons={};seen=set()
 for index,row in enumerate(rows):
  name=row.get('filename') if type(row)is dict else None
  if type(name)is not str or not 1<=len(name)<=256 or name in seen:raise ValueError('unique literal source filenames')
  seen.add(name);reason=None;expanded=None;matched=None
  if row.get('packagetype')!='bdist_wheel' or not name.endswith('.whl'):reason='NOT_BDIST_WHEEL'
  elif not name.isascii() or any(ord(c)<=32 or ord(c)==127 for c in name) or '/'in name or '\\'in name:reason='FILENAME_CHARACTERS'
  else:
   parts=name[:-4].split('-')
   if len(parts)!=5 or re.sub('[-_.]+','-',parts[0]).lower()!='safetensors' or parts[1]!='0.4.2':reason='UNSUPPORTED_NAME_VERSION_BUILD_OR_COMPONENTS'
   elif any(not component or any(re.fullmatch('[A-Za-z0-9_]+',atom)is None for atom in component.split('.')) for component in parts[2:]):reason='TAG_COMPONENTS'
   else:
    try:
     distribution,version,build,tags=parse(name)
     if str(distribution)!='safetensors' or str(version)!='0.4.2' or build:raise ValueError('parser identity')
     expanded=sorted({(t.interpreter,t.abi,t.platform) for t in tags});matched=[list(t) for t in ORDER if t in expanded]
     if not matched:reason='OUTSIDE_CONSERVATIVE_TAG_SUBSET'
    except ValueError:reason='PARSER_REFUSAL'
  if reason is None:
   d=descriptor(row)
   if d is None:reason='DESCRIPTOR_PREDICATE_REFUSAL'
   else:
    rank=min(ORDER.index(tuple(t)) for t in matched);encoded=json.dumps(expanded,ensure_ascii=True,separators=(',',':')).encode('ascii');candidates.append(dict(source_row_index=index,rank=rank,descriptor=d,expanded_tags=[list(t) for t in expanded],expanded_tag_count=len(expanded),expanded_tag_SHA256=hashlib.sha256(encoded).hexdigest(),matched_allowed_tags=matched))
  if reason is not None:reasons[reason]=reasons.get(reason,0)+1
 if len(candidates)>16:raise ValueError('candidate display bound, no truncation')
 best=[] if not candidates else [c for c in candidates if c['rank']==min(v['rank'] for v in candidates)];selected=best[0] if len(best)==1 else None
 return dict(target='CPython3.12_WIN_AMD64',ordered_tag_subset=[list(t) for t in ORDER],source_file_count=len(rows),rejection_reason_counts=reasons,qualified_candidates=candidates,qualified_count=len(candidates),best_rank=None if not best else best[0]['rank'],best_rank_count=len(best),selected_candidate=selected,unique_best=selected is not None,prediction_unique_rank0=selected is not None and selected['rank']==0,parser='packaging26.3_vs_independent_manual',original_LR162_negative_unchanged=True,exploratory_after_negative=True,no_package_bytes_or_runtime_compatibility_proof=True)
