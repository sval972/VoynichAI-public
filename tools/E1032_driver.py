from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1032_io as io
from tools.E1032_packet import load
from tools.E1032_worker import summarize
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.source();assert c==dict(source=io.SOURCE) and config==io.BASE+'/actual_config.json' and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in io.local(c['source']).parent.iterdir() if p.is_file()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role) if owned else None;timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1032_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline' else 30)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll()is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  p=io.local(out+'/'+role+'_ledger.jsonl')
  if fault=='ledger_missing':p.unlink()
  elif fault=='ledger_mutation':
   with p.open('ab')as f:f.write(b'owned')
  elif fault=='ledger_truncation':
   with p.open('r+b')as f:f.truncate(p.stat().st_size-1)
  elif fault=='input_mutation':
   with io.local(c['source']).open('ab')as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_COMPLETE_OPAQUE_DIRECTORY';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   full=[]
   for v in values:
    d=v['ledger'];p=io.local(d['path']);assert p.is_relative_to(io.local(out)) and p.stat().st_size==d['bytes']<=8*2**20 and io.sha(d['path'])==d['SHA256'];raw=p.read_bytes();payload=json.loads(raw);assert io.canonical(payload)==raw and payload['projection']==v['projection'] and v['source_bindings']==before and set(payload)=={'metadata','selection','projection'}
    metadata=payload['metadata'];selection=payload['selection']
    if metadata is not None:
     assert metadata['directory_member_count']==len(metadata['members'])<=4096 and [r['index']for r in metadata['members']]==list(range(len(metadata['members']))) and metadata['member_payload_decompressions']==0 and metadata['reported_member_CRCs_not_verified'] is True
     assert selection is not None and selection['primary']==all(selection['conditions'].values()) and selection['file_records']+selection['directory_records']==len(metadata['members'])
     files=[r for r in metadata['members']if not r['directory_by_name']];assert selection['file_records']==len(files)
     expected=dict(exactly_two_files=len(files)==2,expected_basenames_once=sorted(r['name'].split('/')[-1]for r in files)==['mixoutALL_shifted.mat','trajectories.names'],file_metadata_eligible=all(r['reported_uncompressed_bytes']>0 and r['safe_relative_path'] and r['compression_supported'] and not any(r[k]for k in ['directory_by_attr','reported_symlink','reported_special_file'])for r in files),no_duplicate_full_names=len({r['name']for r in metadata['members']})==len(metadata['members']))
     assert selection['conditions']==expected
     import hashlib
     for row in metadata['members']:
      nb=bytes.fromhex(row['original_name_hex']);assert nb.decode(row['name_encoding'])==row['name']and len(nb)==row['original_name_bytes']and hashlib.sha256(nb).hexdigest()==row['original_name_SHA256']
    else:assert selection is None
    assert summarize(load(c['source']),metadata,selection)==v['projection'];full.append(raw)
   after={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in io.local(c['source']).parent.iterdir() if p.is_file()};assert full[0]==full[1] and after==before;equal=True;projection=values[0]['projection'];P1='EXPECTED_OPAQUE_BUNDLE_DIRECTORY_ONLY'if projection['primary']is True else'EXPECTED_BUNDLE_DIRECTORY_NONPASS'if projection['primary']is False else'NOT_READY_COMPLETE_OPAQUE_DIRECTORY'
  except (AssertionError,OSError,ValueError,KeyError,TypeError,UnicodeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.source()
 paths=[config]+list(before)+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],projection=projection,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_member_payload_or_native_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1032 complete opaque bundle directory audit ended; no member body or full directory rows displayed.')
