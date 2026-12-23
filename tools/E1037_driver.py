from pathlib import Path
import sys,os,subprocess,json,hashlib,binascii
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1037_io as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config);problem=c['problem']
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC)) and config==io.BASE+'/actual_config.json' and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before=io.sha(problem['archive']['path']);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1037_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline' else problem['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  terminal=out+'/'+role+'_terminal.json';io.write(terminal,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=terminal,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  ledger=io.local(out+'/'+role+'_ledger.jsonl')
  if fault=='ledger_missing':ledger.unlink()
  elif fault=='ledger_mutation':
   with ledger.open('ab')as f:f.write(b'OWNED')
  elif fault=='ledger_truncation':
   with ledger.open('r+b')as f:f.truncate(ledger.stat().st_size-1)
  elif fault=='input_mutation':
   with io.local(problem['archive']['path']).open('ab')as f:f.write(b'OWNED')
  elif fault in ['file_missing','file_mutation','file_truncation']and ok and v['files']:
   file=io.local(v['files'][0]['path'])
   if fault=='file_missing':file.unlink()
   elif fault=='file_mutation':
    with file.open('ab')as f:f.write(b'OWNED')
   else:
    with file.open('r+b')as f:f.truncate(file.stat().st_size-1)
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_OPAQUE_MEMBER_INTEGRITY';projection=None;equal=files_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 else:
  try:
   ledgers=[];allfiles=[]
   for v in values:
    d=v['ledger'];path=io.local(d['path']);assert path.is_relative_to(io.local(out)) and path.stat().st_size==d['bytes']<=65536 and io.sha(d['path'])==d['SHA256'];raw=path.read_bytes();payload=json.loads(raw);assert io.canonical(payload)==raw and payload['projection']==v['projection'] and v['archive_identity_after'] is True;ledgers.append(raw)
    records=payload['records']
    if v['status']=='COMPLETE':
     assert type(records)is list and len(records)==2 and [r['source_index']for r in records]==[0,1] and len(v['files'])==2
     assert v['projection']==dict(complete_members=2,measured_total_bytes=sum(r['measured_bytes']for r in records),all_declared_sizes_CRCs_match=all(r['matches_declared_size_CRC']for r in records),primary=all(r['matches_declared_size_CRC']for r in records),text_or_record_parses=0,source_payload_human_views=0)
     bytefiles=[]
     for r,f in zip(records,v['files']):
      path=io.local(f['path']);assert path.is_relative_to(io.local(out+'/'+v['role']+'_payload')) and f['source_index']==r['source_index'] and path.stat().st_size==f['bytes']==r['measured_bytes']<=problem['member_cap'] and io.sha(f['path'])==f['SHA256']==r['measured_SHA256'];data=path.read_bytes();assert binascii.crc32(data)==r['measured_CRC32'] and r['matches_declared_size_CRC'] is (len(data)==r['source_metadata']['reported_uncompressed_bytes'] and r['measured_CRC32']==r['source_metadata']['reported_CRC32']);bytefiles.append(data)
     if v['role']=='B':
      assert len(v['native_terminals'])==2
      for i,tp in enumerate(v['native_terminals']):
       assert io.local(tp).is_relative_to(io.local(out+'/B_payload'));t=io.read(tp);assert t['parent_pid']==v['pid']and t['child_ended']and t['returncode']==0 and not t['timeout']and not t['capture_errors']and not t['stdout_overflow']and not t['stderr_overflow']and t['command']==[problem['native_executable'],'-xOf',str(io.local(problem['archive']['path'])),'--',records[i]['source_metadata']['name']]
       for key in ['stdout','stderr']:
        f=t[key];assert io.local(f['path']).is_relative_to(io.local(out+'/B_payload')) and io.local(f['path']).stat().st_size==f['bytes'] and io.sha(f['path'])==f['SHA256']
       assert t['stdout']['path']==v['files'][i]['path']
     else:assert v['native_terminals']==[]
     allfiles.append(bytefiles)
    else:assert records is None and v['files']is None and v['projection']is None
   assert ledgers[0]==ledgers[1]and before==io.sha(problem['archive']['path'])==problem['archive']['SHA256'];equal=True
   if allfiles:assert len(allfiles)==2 and allfiles[0]==allfiles[1];files_equal=True
   projection=values[0]['projection'];P1='INTACT_OPAQUE_TWO_MEMBER_BYTES_ONLY'if projection is not None and projection['primary']is True else'COMPLETE_MEMBER_DECLARATION_NONPASS'if projection is not None else'NOT_READY_OPAQUE_MEMBER_INTEGRITY'
  except (AssertionError,OSError,ValueError,KeyError,TypeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config,problem['archive']['path']]+[p.relative_to(R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],projection=projection,complete_ledgers_identical=equal,all_full_member_files_identical=files_equal,actors=actors,bindings=bindings,all_owned_children_ended=True,archive_identity_after=before==io.sha(problem['archive']['path']),text_or_record_or_native_analyses=0)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1037 exact opaque integrity audit ended; no source content displayed/interpreted.')
