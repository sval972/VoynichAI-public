"""Separate incremental decoder, character scan and exact window constructor."""
from pathlib import Path
import codecs,hashlib,json
R=Path(__file__).resolve().parents[1]
def window(text):
 variants=('Casebook','casebook','CASEBOOK');counts=[0,0,0];first=None
 for i in range(len(text)):
  for j,s in enumerate(variants):
   if i+len(s)<=len(text)and all(text[i+k]==c for k,c in enumerate(s)):
    counts[j]+=1
    if first is None:first=i
 if first is None:lo=hi=None;body=None
 else:
  lo=first-512 if first>512 else 0;hi=min(len(text),lo+4096);body=''.join(c for i,c in enumerate(text)if lo<=i<hi)
 return {'first_locator_scalar':first,'variant_counts':[{'literal':v,'count':counts[j]}for j,v in enumerate(variants)],'start_scalar':lo,'end_scalar':hi,'window_scalars':0 if body is None else len(body),'window_UTF8_SHA256':None if body is None else hashlib.sha256(body.encode()).hexdigest(),'omitted_prefix_scalars':len(text)if body is None else lo,'omitted_suffix_scalars':0 if body is None else len(text)-hi},body
def inspect_problem(p,diagnostic):
 fields=['version','source','locator_variants','before_locator_scalars','window_scalars','source_byte_cap','source_scalar_cap','projection_scalar_cap','actual_local_only_root','no_request_execution_or_link_follow']
 if type(p)!=dict or sorted(p)!=sorted(fields)or p['version']!='E985_LOCAL_FIXED_CODE_WINDOW_V1'or p['locator_variants']!=['Casebook','casebook','CASEBOOK']or p['no_request_execution_or_link_follow']is not True:raise ValueError('configuration')
 for k,v in {'before_locator_scalars':512,'window_scalars':4096,'source_byte_cap':65536,'source_scalar_cap':32768,'projection_scalar_cap':8192}.items():
  if type(p[k])!=int or p[k]!=v:raise ValueError('fixed limits')
 if p['actual_local_only_root']!='data/raw/comparisons/lindemann_bowern/E985':raise ValueError('raw root')
 row=p['source']
 if type(row)!=dict or sorted(row)!=['bytes','git_blob_sha1','local_path','repository_path','sha256','url']:raise ValueError('source')
 path=R.joinpath(row['local_path']).resolve();out=R.joinpath(diagnostic).resolve()
 if R not in path.parents or not out.is_relative_to(R/'results/E985/v1')or type(row['bytes'])!=int or not 0<=row['bytes']<=65536 or path.stat().st_size!=row['bytes']:raise ValueError('scope')
 raw=path.read_bytes();h=hashlib.sha256(raw).hexdigest();git=hashlib.sha1(('blob '+str(len(raw))).encode()+bytes([0])+raw).hexdigest()
 if h!=row['sha256']or git!=row['git_blob_sha1']:raise ValueError('source pin')
 decoder=codecs.getincrementaldecoder('utf8')('strict');parts=[]
 for i in range(0,len(raw),97):parts.append(decoder.decode(raw[i:i+97],False))
 parts.append(decoder.decode(b'',True));text=''.join(parts)
 if len(text)>32768:raise ValueError('scalar cap')
 w,body=window(text);local=None
 if body is not None:
  synthetic=out.is_relative_to(R/'results/E985/v1/qualification')
  if synthetic:target=out.with_suffix('.window.txt')
  else:
   if out.parent!=R/'results/E985/v1/run':raise ValueError('actual output')
   root=R/p['actual_local_only_root']
   if not root.is_dir():raise ValueError('actual root not owned')
   target=root.joinpath(out.stem+'.window.txt')
  rawview=body.encode();target.open('xb').write(rawview);local={'path':target.relative_to(R).as_posix(),'bytes':len(rawview),'SHA256':hashlib.sha256(rawview).hexdigest(),'actual_source_view_local_only':not synthetic}
 with out.open('x',encoding='ascii')as f:json.dump({'local_window':local,'no_source_content_in_metadata':True},f,indent=2);f.write('\n')
 if hashlib.sha256(path.read_bytes()).hexdigest()!=h:raise ValueError('input mutated')
 crlf=cr=lf=0;i=0
 while i<len(text):
  if text[i]=='\r':
   if i+1<len(text)and text[i+1]=='\n':crlf+=1;i+=2;continue
   cr+=1
  elif text[i]=='\n':lf+=1
  i+=1
 return {'source_bytes':len(raw),'source_SHA256':h,'Git_blob_SHA1':git,'source_scalars':len(text),'line_endings':{'CRLF':crlf,'CR':cr,'LF':lf},'fixed_window':w,'prediction_pass':body is not None,'P1':'LOCAL_FIXED_CODE_WINDOW_READY_ONLY'if body is not None else'NO_LITERAL_LOCATOR_WINDOW','source_not_executed':True,'all_source_examples_quarantined':True}
