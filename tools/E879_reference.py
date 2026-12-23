from pathlib import Path
import os,hashlib
from tools.E874_path_reference import prepare,record_path

def identity(path,cap,attempt,copy_read=False):
 original=path.stat();assert path.is_file() and original.st_size<=cap;amount=0;hash_state=hashlib.sha256();key='raw_copy_bytes_read' if copy_read else 'source_bytes_read';opened='raw_copy_opened' if copy_read else 'source_opened'
 with path.open('rb') as stream:
  attempt[opened]=True
  while True:
   part=stream.read(1048576)
   if not part:break
   amount+=len(part);attempt[key]=amount
   if amount>cap:raise ValueError('stream cap')
   hash_state.update(part)
 current=path.stat();assert original.st_size==current.st_size==amount and original.st_mtime_ns==current.st_mtime_ns
 return amount,hash_state.hexdigest(),current.st_mtime_ns

def snapshot(data,root):
 value=dict(ready=False,rows=[],source_bytes=0,attempt_ledger=[],diagnostic=None)
 try:
  count=data['exact_file_count'];assert len(data['exact_source_paths'])==len(data['exact_relative_paths'])==count and len({p.lower() for p in data['exact_source_paths']})==count
  destination=Path(os.path.realpath(os.path.join(root,data['raw_snapshot_root'])));assert destination.is_relative_to(root) and destination.is_dir();profile=prepare(data['profile'])
  for i in range(count):
   literal=data['exact_source_paths'][i];relative=data['exact_relative_paths'][i];attempt=dict(source_path=literal,relative_path=relative,stage='REGISTERED_PATH',source_opened=False,source_bytes_read=0,copy_bytes_written=0,raw_copy_opened=False,raw_copy_bytes_read=0);value['attempt_ledger'].append(attempt);pieces=relative.split('/');assert pieces[0]in data['first_relative_components'] and not any(p in ('','.','..') for p in pieces)
   attempt['stage']='BOUNDARY_CHECK';source=record_path(profile,relative);assert source.as_posix()==literal;attempt['stage']='SIZE_CHECK';size=source.stat().st_size;assert size<=data['per_file_cap'] and value['source_bytes']+size<=data['aggregate_source_cap'];copy_path=Path(os.path.realpath(os.path.join(destination,relative)));assert copy_path.is_relative_to(destination);attempt['raw_copy_path']=copy_path.relative_to(root).as_posix()
   attempt['stage']='SOURCE_HASH';number,digest,mtime=identity(source,data['per_file_cap'],attempt);attempt['stage']='RAW_COPY_VERIFY';amount,copy_digest,_=identity(copy_path,data['per_file_cap'],attempt,True);assert amount==number and copy_digest==digest;attempt['stage']='COMPLETE'
   value['rows'].append(dict(path=source.as_posix(),relative_path=relative,bytes=number,SHA256=digest,source_mtime_ns=mtime,raw_copy_path=copy_path.relative_to(root).as_posix(),raw_copy_bytes=amount,raw_copy_SHA256=copy_digest));value['source_bytes']+=number
  value['ready']=len(value['rows'])==count
 except (OSError,ValueError,AssertionError) as e:value['diagnostic']=dict(type=type(e).__name__,message=str(e),completed_files=len(value['rows']),last_attempt=None if not value['attempt_ledger'] else value['attempt_ledger'][-1])
 return value
