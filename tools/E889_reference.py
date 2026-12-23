from pathlib import Path
import hashlib
def hash_file(path,cap):
 p=Path(path);a=p.stat();assert p.is_file() and a.st_size<=cap;total=0;h=hashlib.sha256()
 with p.open('rb') as f:
  while True:
   block=f.read(min(8191,cap-total+1))
   if not block:break
   total+=len(block)
   if total>cap:raise ValueError('FILE_CAP')
   h.update(block)
 b=p.stat();assert total==a.st_size==b.st_size and a.st_mtime_ns==b.st_mtime_ns;return dict(bytes=total,SHA256=h.hexdigest(),mtime_ns=b.st_mtime_ns)
def execute(reg,root):
 value=dict(source=None,copy=None,diagnostic=None,ready=False,no_font_parse_or_glyphs=True)
 try:
  value['source']=hash_file(reg['font_source']['path'],reg['source_byte_cap']);p=(root/reg['raw_copy']).resolve();assert p.is_relative_to(root);value['copy']=hash_file(p,reg['source_byte_cap']);wanted={k:reg['font_source'][k] for k in ['bytes','SHA256']};value['ready']=all({k:r[k] for k in wanted}==wanted for r in [value['source'],value['copy']])
 except (OSError,AssertionError,ValueError,TypeError):value['diagnostic']='FIXED_SOURCE_OR_CURRENT_COPY_IDENTITY_REFUSED'
 return value
