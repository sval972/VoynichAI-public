import os,sys,subprocess,json
from tools import E1059_io as io
from tools.E1010_process_tree_v2 import stop_tree

def run(config,out,owned=False):
 c=io.read(config);io.validate(c,owned);p=c['plan']
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.verify();io.guard('OP_E1059_launch_gate_v1');assert config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);actors=[];values=[];provenance=True
 for role in ['A','B']:
  if role=='B'and(len(values)!=1 or values[0]['status']!='COMPLETE'or not provenance):break
  dest=out+'/'+role+'.json';fault=c['faults'].get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'_stdout.bin').open('xb')as stdout,io.local(out+'/'+role+'_stderr.bin').open('xb')as stderr:
   cmd=[sys.executable,'-B','-X','utf8',str(io.R/'tools/E1059_worker.py'),role,config,dest]+(['OWNED']if owned else[]);child=subprocess.Popen(cmd,cwd=io.R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else p['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  term=out+'/'+role+'_terminal.json';io.write(term,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=8192;actors.append(dict(role=role,result=dest,terminal=term,success=ok))
  if ok:
   v=io.read(dest);values.append(v)
   if not(v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid()):provenance=False
  if owned and role=='A'and len(values)==1 and values[0]['status']=='COMPLETE':
   mutation=c['faults'].get('artifact');paper=io.local(p['new_paper']);root=io.local(p['artifact_root']);assert paper.is_relative_to(io.local(io.BASE+'/qualification'))and root.is_relative_to(io.local(io.BASE+'/qualification'))
   if mutation=='manuscript':
    with(paper/'manuscript.md').open('a')as f:f.write('\nOWNED 9876\n')
   elif mutation=='table_prefix':
    path=paper/'claim_table.md';path.write_bytes(b'OWNED'+path.read_bytes())
   elif mutation in ['inherited_claim','new_claim']:
    path=root/'claims.json';data=json.loads(path.read_bytes());data[0 if mutation=='inherited_claim'else-1]['value']+=1;path.write_text(json.dumps(data),encoding='utf8')
   elif mutation=='extra_file':(paper/'unexpected.txt').open('x').write('OWNED')
   elif mutation=='lineage':
    path=paper/'lineage_manifest.json';data=json.loads(path.read_bytes());data['published']=True;path.write_text(json.dumps(data),encoding='utf8')
   elif mutation=='old_file_mutation':
    path=io.local(next(iter(p['old_files'])));assert path.is_relative_to(io.local(io.BASE+'/qualification'))
    with path.open('ab')as f:f.write(b'OWNED')
   elif mutation is not None:raise ValueError('owned mutation')
 P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED';projection=None;agree=None;unchanged=True
 try:io.validate(c,owned)
 except Exception:unchanged=False
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
 elif not provenance or not unchanged:P0='NOT_READY_PROVENANCE'
 elif any(v['status']!='COMPLETE'for v in values):P1='CONTRACT_REFUSAL'
 else:
  a,b=[v['projection']for v in values];agree=all(a[k]==b[k]for k in ['inherited_claims','new_claims','total_claims','new_display_instances'])
  if agree:projection=b;P1='PASS_SELECTED_CLAIMS_CONTEXT_LINEAGE_LINKS'
  else:P1='WITNESS_DISAGREEMENT'
 paths=[config]+[x.relative_to(io.R).as_posix()for x in io.local(out).rglob('*')if x.is_file()]
 for folder in [p['new_paper'],p['artifact_root']]:
  if io.local(folder).exists():paths +=[x.relative_to(io.R).as_posix()for x in io.local(folder).rglob('*')if x.is_file()and x.suffix not in ['.pyc','.pyo']]
 bindings={x:io.sha(x)for x in paths};bindings.update(p['input_bindings']);result=dict(utc=io.now(),P0=P0,P1=P1,projection=projection,complete_selected_witness_agreement=agree,actors=actors,bindings=bindings,all_owned_children_ended=True,input_identity_after=unchanged)
 if projection is not None:result.update(projection)
 return result
