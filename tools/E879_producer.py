from pathlib import Path
import hashlib
from tools.E874_path_producer import prepare,record_path

def copy_identity(path,cap,attempt):
 before=path.stat();assert path.is_file() and before.st_size<=cap;h=hashlib.sha256();amount=0
 with path.open('rb') as source:
  attempt['raw_copy_opened']=True
  while block:=source.read(8*1024*1024):
   amount+=len(block);attempt['raw_copy_bytes_read']=amount
   if amount>cap:raise ValueError('raw copy byte cap')
   h.update(block)
 after=path.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns) and amount==before.st_size
 return amount,h.hexdigest()

def snapshot(data,root):
 result=dict(ready=False,rows=[],source_bytes=0,attempt_ledger=[],diagnostic=None)
 try:
  assert len(data['exact_source_paths'])==len(data['exact_relative_paths'])==data['exact_file_count'] and len(set(p.casefold() for p in data['exact_source_paths']))==data['exact_file_count']
  rawroot=(root/data['raw_snapshot_root']).resolve();assert rawroot.is_relative_to(root) and not rawroot.exists();rawroot.mkdir(parents=True);profile=prepare(data['profile'])
  for expected,name in zip(data['exact_source_paths'],data['exact_relative_paths']):
   attempt=dict(source_path=expected,relative_path=name,stage='REGISTERED_PATH',source_opened=False,source_bytes_read=0,copy_bytes_written=0,raw_copy_opened=False,raw_copy_bytes_read=0);result['attempt_ledger'].append(attempt)
   assert name.split('/')[0]in data['first_relative_components'] and name not in ['','.' ] and all(c not in ['.','..',''] for c in name.split('/'))
   attempt['stage']='BOUNDARY_CHECK';path=record_path(profile,name);assert path.as_posix()==expected
   attempt['stage']='SIZE_CHECK'
   before=path.stat();assert path.is_file() and before.st_size<=data['per_file_cap'] and result['source_bytes']+before.st_size<=data['aggregate_source_cap']
   copy_path=(rawroot/name).resolve();assert copy_path.is_relative_to(rawroot);copy_path.parent.mkdir(parents=True,exist_ok=True);attempt['raw_copy_path']=copy_path.relative_to(root).as_posix();h=hashlib.sha256();n=0;attempt['stage']='SOURCE_COPY'
   with path.open('rb') as source:
    attempt['source_opened']=True
    with copy_path.open('xb') as dest:
     while block:=source.read(8*1024*1024):
      n+=len(block);attempt['source_bytes_read']=n
      if n>data['per_file_cap'] or result['source_bytes']+n>data['aggregate_source_cap']:raise ValueError('source streaming cap')
      h.update(block);written=dest.write(block);attempt['last_write_return']=written if type(written)is int else 'UNSUPPORTED_RETURN_TYPE'
      if type(written)is int:attempt['copy_bytes_written']+=written
      assert type(written)is int and written==len(block)
   after=path.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns) and n==before.st_size
   attempt['stage']='RAW_COPY_VERIFY';copied,copied_sha=copy_identity(copy_path,data['per_file_cap'],attempt);assert copied==n and copied_sha==h.hexdigest();attempt['stage']='COMPLETE'
   result['rows'].append(dict(path=path.as_posix(),relative_path=name,bytes=n,SHA256=h.hexdigest(),source_mtime_ns=after.st_mtime_ns,raw_copy_path=copy_path.relative_to(root).as_posix(),raw_copy_bytes=copied,raw_copy_SHA256=copied_sha));result['source_bytes']+=n
  result['ready']=len(result['rows'])==data['exact_file_count']
 except (OSError,ValueError,AssertionError) as e:result['diagnostic']=dict(type=type(e).__name__,message=str(e),completed_files=len(result['rows']),last_attempt=None if not result['attempt_ledger'] else result['attempt_ledger'][-1])
 return result
