from pathlib import Path
import sys,os,subprocess,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1038_io as io
from tools.E1010_process_tree_v2 import stop_tree
def verify_ledger(value,p,out):
 d=value['ledger'];path=io.local(d['path']);assert path.is_relative_to(io.local(out))and path.stat().st_size==d['bytes']<=p['ledger_cap']and io.sha(d['path'])==d['SHA256'];logical=path.read_bytes();rows=[json.loads(line)for line in logical.splitlines(keepends=True)];assert b''.join(io.canonical(r)for r in rows)==logical
 if value['status']!='COMPLETE':assert rows==[]and value['projection']is None and value['metadata']is None and value['selected']is None;return logical,None
 source=io.local(p['inputs'][value['role']]['path']).read_bytes();cursor=output=0;parts=[];headers=[]
 for i,r in enumerate(rows):
  assert set(r)==set('line_index start end raw_bytes raw_SHA256 kind role writer_number site repetition TRAIN_output_start TRAIN_output_end'.split())and type(r['line_index'])is int and r['line_index']==i and type(r['start'])is int and r['start']==cursor and type(r['end'])is int and cursor<r['end']<=len(source)and type(r['raw_bytes'])is int and r['raw_bytes']==r['end']-cursor
  raw=source[cursor:r['end']];assert len(raw)<=p['line_byte_cap']and hashlib.sha256(raw).hexdigest()==r['raw_SHA256']and (raw.endswith(b'\n')or r['end']==len(source))and b'\n'not in raw[:-1];cursor=r['end']
  assert r['kind']in ['OPAQUE_BLANK','OPAQUE_COMMENT','TRAIN_HEADER','TST_HEADER_ROUTING_METADATA_ONLY','TRAIN_BODY_OPAQUE','TST_BODY_OPAQUE']
  expected_role='trn'if r['kind']in ['TRAIN_HEADER','TRAIN_BODY_OPAQUE']else'tst'if r['kind']in ['TST_HEADER_ROUTING_METADATA_ONLY','TST_BODY_OPAQUE']else None;assert r['role']==expected_role
  if r['kind']in ['TRAIN_HEADER','TST_HEADER_ROUTING_METADATA_ONLY']:
   assert r['role']in ['trn','tst']and type(r['writer_number'])is int and 1<=r['writer_number']<=60 and r['site']in ['UJI','UPV']and type(r['repetition'])is int and r['repetition']in [1,2];headers.append(r)
  else:assert all(r[k]is None for k in ['writer_number','site','repetition'])
  if r['role']=='trn':
   assert r['kind']in ['TRAIN_HEADER','TRAIN_BODY_OPAQUE']and type(r['TRAIN_output_start'])is int and type(r['TRAIN_output_end'])is int and r['TRAIN_output_start']==output and r['TRAIN_output_end']==output+len(raw);parts.append(raw);output+=len(raw)
  else:assert r['TRAIN_output_start']is r['TRAIN_output_end']is None
 assert cursor==len(source)and len(rows)<=p['line_cap'];writers={}
 for h in headers:
  n=h['writer_number'];w=writers.setdefault(n,dict(writer_number=n,sites=set(),roles=set(),records=0));w['sites'].add(h['site']);w['roles'].add(h['role']);w['records']+=1
 m=dict(headers=len(headers),trn_records=sum(h['role']=='trn'for h in headers),tst_records=sum(h['role']=='tst'for h in headers),writers=[dict(writer_number=n,sites=sorted(w['sites']),roles=sorted(w['roles']),records=w['records'])for n,w in sorted(writers.items())]);assert m==value['metadata']and io.summarize(m,p)==value['projection']
 f=value['selected'];path=io.local(f['path']);assert path.is_relative_to(io.local(out))and path.stat().st_size==f['bytes']==output<=p['source_cap']and io.sha(f['path'])==f['SHA256'];selected=path.read_bytes();assert selected==b''.join(parts);return logical,selected
def run(config,out,owned=False):
 c=io.read(config);p=c['problem']
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before={role:io.sha(d['path'])for role,d in p['inputs'].items()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1038_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else p['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  ledger=io.local(out+'/'+role+'_ledger.jsonl')
  if fault=='ledger_missing':ledger.unlink()
  elif fault=='ledger_mutation':
   with ledger.open('ab')as f:f.write(b'OWNED')
  elif fault=='ledger_truncation':
   with ledger.open('r+b')as f:f.truncate(ledger.stat().st_size-1)
  elif fault=='input_mutation':
   with io.local(p['inputs'][role]['path']).open('ab')as f:f.write(b'OWNED')
  elif fault in ['file_missing','file_mutation','file_truncation']and ok and v['selected']:
   path=io.local(v['selected']['path'])
   if fault=='file_missing':path.unlink()
   elif fault=='file_mutation':
    with path.open('ab')as f:f.write(b'OWNED')
   else:
    with path.open('r+b')as f:f.truncate(path.stat().st_size-1)
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_STRICT_SPLIT_ROUTING';projection=None;equal=selected_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['metadata']!=values[1]['metadata']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 else:
  try:
   full=[verify_ledger(v,p,out)for v in values];assert full[0]==full[1]and all(v['inputs_identity_after']for v in values)and before=={role:io.sha(d['path'])for role,d in p['inputs'].items()}and all(before[role]==d['SHA256']for role,d in p['inputs'].items());equal=True;projection=values[0]['projection']
   if projection is not None:selected_equal=True;P1='DECLARED_SPLIT_ROUTING_ONLY'if projection['primary']is True else'DECLARED_SPLIT_HEADER_NONPASS'
  except (AssertionError,OSError,ValueError,KeyError,TypeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[d['path']for d in p['inputs'].values()]+[f.relative_to(R).as_posix()for f in io.local(out).rglob('*')if f.is_file()];bindings={f:io.sha(f)for f in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({f:io.sha(f)for f in [io.FREEZE,io.BASE+'/launch_permit.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],secondary_prediction_pass=None if owned else io.read('data/metadata/E1038_qualification.json')['source_free_secondary_pass'],projection=projection,complete_ledgers_identical=equal,all_selected_TRAIN_bytes_identical=selected_equal,actors=actors,bindings=bindings,all_owned_children_ended=True,inputs_identity_after=before=={role:io.sha(d['path'])for role,d in p['inputs'].items()},test_characters_and_bodies_NOT_DECODED=True,limited_split_header_evaluation=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1038 limited header/byte routing audit ended; no raw source or test text displayed/decoded.')
