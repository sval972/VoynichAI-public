import os,sys,subprocess
from fractions import Fraction
from tools import E1058_io as io
from tools.E1010_process_tree_v2 import stop_tree

def certificate(d):
 assert len(d['columns'])==16 and d['rank']+d['nullity']==16 and d['additional_aliases']==d['nullity']-2>=0 and d['full_design_rank']==14 and len(d['canonical_nullspace'])==d['nullity'];basis=[[Fraction(*p)for p in v]for v in d['canonical_nullspace']]
 from tools.E1058_algebra_B import echelon
 assert len(echelon(basis,16)[1])==len(basis)
 for p in d['profiles']:
  if not p['groups']:continue
  active={f+':'+x for f,x in zip(['H','L','I'],p['profile'])};row=[int(c in active)for c in d['columns']]
  for v in basis:assert len(v)==16 and sum(x*y for x,y in zip(v,row))==0
 for v in [[1]*5+[-1]*3+[0]*8,[1]*5+[0]*3+[-1]*8]:
  for p in d['profiles']:
   if p['groups']:assert sum(v[d['columns'].index(f+':'+x)]for f,x in zip(['H','L','I'],p['profile']))==0
 assert len(d['contrasts'])==41 and all(type(x['estimable'])is bool for x in d['contrasts']);aug=d['lexicographic_completion'];assert len(aug)==d['minimum_additional_profile_rows']==14-d['rank']
 for i,r in enumerate(aug):assert r['rank_before']==d['rank']+i and r['rank_after']==d['rank']+i+1
 return True

def run(config,out,owned=False):
 c=io.read(config);io.validate(c,owned);s=io.read(io.SPEC)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.verify();io.guard('OP_E1058_launch_gate_v1');assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);actors=[];values=[];provenance=True
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'_stdout.bin').open('xb')as stdout,io.local(out+'/'+role+'_stderr.bin').open('xb')as stderr:
   cmd=[sys.executable,'-B','-X','utf8',str(io.R/'tools/E1058_worker.py'),role,config,dest]+(['OWNED']if owned else[]);child=subprocess.Popen(cmd,cwd=io.R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else s['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  term=out+'/'+role+'_terminal.json';io.write(term,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=2**20;actors.append(dict(role=role,result=dest,terminal=term,success=ok))
  if ok:
   v=io.read(dest)
   if not(v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid()):provenance=False
   values.append(v)
   if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
    p=io.local(v['ledger']['path']);assert p.is_relative_to(io.local(out))
    if fault=='ledger_missing':p.unlink()
    elif fault=='ledger_mutation':
     with p.open('ab')as f:f.write(b'OWNED')
    else:
     with p.open('r+b')as f:f.truncate(max(0,p.stat().st_size-2))
  if fault=='input_mutation':
   assert owned;p=io.local(c['sources'][0]['path']);assert p.is_relative_to(io.local(io.BASE+'/qualification'))
   with p.open('ab')as f:f.write(b'OWNED')
 P0='PASS_SCOPED_PROVENANCE';status='UNASSESSED';projection=None;agreement=None;unchanged=True
 try:io.validate(c,owned)
 except Exception:unchanged=False
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
 elif not provenance or not unchanged:P0='NOT_READY_PROVENANCE'
 else:
  try:
   for v in values:
    d=v['ledger'];assert io.local(d['path']).is_relative_to(io.local(out))and io.local(d['path']).stat().st_size<=2**20 and io.sha(d['path'])==d['SHA256']and io.read(d['path'])==dict(status=v['status'],projection=v['projection']);assert v['status']in ['COMPLETE','INPUT_CONTRACT_REFUSAL']and(v['projection']is None)==(v['status']=='INPUT_CONTRACT_REFUSAL')
   agreement=values[0]['status']==values[1]['status']and values[0]['projection']==values[1]['projection']
   if agreement:
    if values[0]['status']=='COMPLETE':
     projection=values[0]['projection'];assert len(projection)==len(c['sources'])and all(certificate(x['design'])for x in projection);status='EXACT_METADATA_DESIGNS_AGREED'
    else:status='INPUT_CONTRACT_REFUSAL'
   else:status='WITNESS_DISAGREEMENT'
  except Exception:P0='NOT_READY_PROVENANCE';projection=agreement=None
 paths=[config]+[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths};bindings.update({x['path']:x['SHA256']for x in c['sources']+[c['split']]})
 return dict(utc=io.now(),P0=P0,status=status,primary=None if projection is None else all(x['design']['rank']<14 for x in projection),projection=projection,complete_ledgers_identical=agreement,actors=actors,bindings=bindings,all_owned_children_ended=True,source_identity_after=unchanged,response_values=0,native_transcription_body_reads=0,network_source_requests=0)
