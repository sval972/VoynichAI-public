"""Literal locator and source-preserving scalar window, no source execution."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
def window(text):
 variants=['Casebook','casebook','CASEBOOK'];positions=[text.find(v)for v in variants];found=[p for p in positions if p>=0];start=None if not found else max(0,min(found)-512);end=None if start is None else min(len(text),start+4096);view=None if start is None else text[start:end]
 return dict(first_locator_scalar=None if not found else min(found),variant_counts=[dict(literal=v,count=text.count(v))for v in variants],start_scalar=start,end_scalar=end,window_scalars=0 if view is None else len(view),window_UTF8_SHA256=None if view is None else hashlib.sha256(view.encode()).hexdigest(),omitted_prefix_scalars=len(text)if view is None else start,omitted_suffix_scalars=0 if view is None else len(text)-end),view
def inspect_problem(p,diagnostic):
 fields={'version','source','locator_variants','before_locator_scalars','window_scalars','source_byte_cap','source_scalar_cap','projection_scalar_cap','actual_local_only_root','no_request_execution_or_link_follow'}
 if type(p)is not dict or set(p)!=fields or p['version']!='E985_LOCAL_FIXED_CODE_WINDOW_V1'or p['locator_variants']!=['Casebook','casebook','CASEBOOK']or p['no_request_execution_or_link_follow']is not True:raise ValueError('spec')
 for key,want in [('before_locator_scalars',512),('window_scalars',4096),('source_byte_cap',65536),('source_scalar_cap',32768),('projection_scalar_cap',8192)]:
  if type(p[key])is not int or p[key]!=want:raise ValueError('frozen bound')
 if p['actual_local_only_root']!='data/raw/comparisons/lindemann_bowern/E985':raise ValueError('raw root')
 row=p['source']
 if type(row)is not dict or set(row)!={'repository_path','local_path','url','bytes','git_blob_sha1','sha256'}:raise ValueError('source entry')
 path=(R/row['local_path']).resolve();out=(R/diagnostic).resolve()
 if not path.is_relative_to(R)or not out.is_relative_to(R/'results/E985/v1')or type(row['bytes'])is not int or not 0<=row['bytes']<=65536 or path.stat().st_size!=row['bytes']:raise ValueError('source/output bounds')
 raw=path.read_bytes();h=hashlib.sha256(raw).hexdigest();g=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if h!=row['sha256']or g!=row['git_blob_sha1']:raise ValueError('identity')
 text=raw.decode('utf8')
 if len(text)>32768:raise ValueError('scalar bound')
 w,view=window(text);local=None
 if view is not None:
  if out.is_relative_to(R/'results/E985/v1/qualification'):target=out.with_suffix('.window.txt')
  else:
   if out.parent!=R/'results/E985/v1/run':raise ValueError('actual diagnostic')
   root=R/p['actual_local_only_root']
   if not root.is_dir():raise ValueError('unallocated actual raw root')
   target=root/(out.stem+'.window.txt')
  body=view.encode('utf8');target.open('xb').write(body);local=dict(path=target.relative_to(R).as_posix(),bytes=len(body),SHA256=hashlib.sha256(body).hexdigest(),actual_source_view_local_only=not out.is_relative_to(R/'results/E985/v1/qualification'))
 with out.open('x',encoding='ascii')as f:json.dump(dict(local_window=local,no_source_content_in_metadata=True),f,indent=2);f.write('\n')
 if hashlib.sha256(path.read_bytes()).hexdigest()!=h:raise ValueError('source changed')
 crlf=text.count('\r\n');return dict(source_bytes=len(raw),source_SHA256=h,Git_blob_SHA1=g,source_scalars=len(text),line_endings=dict(CRLF=crlf,CR=text.count('\r')-crlf,LF=text.count('\n')-crlf),fixed_window=w,prediction_pass=view is not None,P1='LOCAL_FIXED_CODE_WINDOW_READY_ONLY'if view is not None else'NO_LITERAL_LOCATOR_WINDOW',source_not_executed=True,all_source_examples_quarantined=True)
