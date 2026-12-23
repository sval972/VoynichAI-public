from pathlib import Path
import sys,subprocess,os,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
from tools.E1087_runtime import union,schema,digest
from tools.E1010_process_tree_v2 import stop_tree
root=io.BASE+'/owned';folder=root+'/qualification_v3';io.owned(folder).mkdir(exist_ok=False);s=io.read(io.SPEC);caps=[];checks=0
for name,key in [('controller','base_python'),('bundled','bundled_python')]:
    record=io.read(root+'/'+name+'_context.json');t=io.read(root+'/'+name+'_terminal.json');assert t['returncode']==0 and t['child_ended']and t['child_pid']==record['creator_pid']and record['parent_pid']==t['parent_pid']and t['command'][0]==s[key];cap=record['capsule'];assert schema(cap)and cap['context']==name and cap['interpreter']==io.normalized(s[key]);caps.append(cap)
    dest=folder+'/'+name+'.json';command=[s[key],'-B','-X','utf8',str(R/'tools/E1087_qualify_context.py'),dest]
    with io.owned(folder+'/'+name+'_stdout.bin').open('xb')as o,io.owned(folder+'/'+name+'_stderr.bin').open('xb')as e:
        p=subprocess.Popen(command,cwd=R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:code=p.wait(timeout=s['actor_seconds'])
        except subprocess.TimeoutExpired:stop_tree(p,io.owned(folder+'/'+name+'_cleanup'));code=p.wait(timeout=2)
    io.write(folder+'/'+name+'_terminal.json',dict(parent_pid=os.getpid(),child_pid=p.pid,command=command,returncode=code,child_ended=p.poll()is not None));assert code==0;v=io.read(dest);assert v['status']=='PASS'and v['context']==name and v['pid']==p.pid and v['parent_pid']==os.getpid()and v['negative_callbacks']==0 and v['positive_callbacks']==1;checks+=v['checks']
records=union(caps);assert all(digest(v['path'])==v['sha256']for v in records);io.write('data/metadata/E1087_runtime_union_v3.json',dict(utc=io.now(),records=records,complete_both_capsules_preserved=True,all_OS_attestation=False))
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1087*')if p.suffix=='.py']+[io.SPEC,'data/metadata/E1087_runtime_union_v3.json',root+'/controller_context.json',root+'/bundled_context.json',root+'/controller_terminal.json',root+'/bundled_terminal.json',root+'/fixture_identity.json']
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text())
io.preserved();io.storage();io.write('data/metadata/E1087_qualification_v3.json',dict(utc=io.now(),status='PASS',checks=checks,actual_interpreter_contexts=2,negative_callback_entries=0,new_source_APIs=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1087 both actual-interpreter complete runtime/schema/wrong-context/mutation/zero-callback qualification PASS; no source APIs.')
