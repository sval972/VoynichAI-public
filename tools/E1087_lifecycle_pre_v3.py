import os,sys,subprocess,ast
from tools import E1087_io as io
from tools.E1087_runtime import gate,gated,union
from tools.E1010_process_tree_v2 import stop_tree
def freeze():
    io.preserved();q=io.read('data/metadata/E1087_qualification_v2.json');assert q['status']=='PASS';io.guard('OP_E1087_qualification_v2')
    for name in [io.REG,'data/metadata/E1087_qualification_v2.json']:
        for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
    root=io.BASE+'/owned';caps={name:io.read(root+'/'+name+'_context.json')['capsule']for name in ['controller','bundled']};assert gate(caps['controller'],'controller');records=union(list(caps.values()));assert records==io.read('data/metadata/E1087_runtime_union.json')['records']
    for p in [io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/launch_permit.json']:assert not io.local(p).exists()
    paths=set(io.read(io.REG)['bindings'])|{io.REG}
    for folder,pattern in [('tools','*E1087*'),('data/metadata','E1087*'),('experiments','E1087*'),('results/E1087','*'),('logs/storage_resume_2026_10_03','OP_E1087*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1087_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1087_freeze_v1_guard.json'};paths.update(['tools/E1054_io.py','tools/E1013_lifecycle.py','data/metadata/E1056_dependency_installation.json','data/metadata/E1056_selected_engine_runtime.json','tools/E1074_partial_preservation.py','tools/OP012_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'])
    for p in paths:
        if p.endswith('.py'):ast.parse(io.local(p).read_text())
    io.storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=records,context_capsules=caps,actual_source_APIs=0));print('E1087 both complete actual-context capsules and production-gate code frozen; no source document.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify_code();io.guard('OP_E1087_freeze_v1');f=io.read(io.FREEZE);assert gate(f['context_capsules']['controller'],'controller');verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1087 committed owned-only production qualification release verified.')
def actual():
    io.verify_code();g=io.guard('OP_E1087_launch_gate_v1');permit=io.read(io.BASE+'/launch_permit.json');assert permit['creator_pid']==g['worker_pid']and permit['freeze_SHA256']==io.sha(io.FREEZE)
    root=io.BASE+'/owned';f=io.read(io.FREEZE);controller=gated(f['context_capsules']['controller'],'controller',lambda:io.owned(root+'/marker.bin').read_bytes().decode('ascii'));out=io.BASE+'/run';io.local(out).mkdir(exist_ok=False);s=io.read(io.SPEC);actors=[];receipts=[]
    for role in ['A','B']:
        for case in ['positive','wrong_context','dropped_record','changed_hash']:
            name=role+'_'+case;dest=root+'/'+name+'_final.json';command=[s['bundled_python'],'-B','-X','utf8',str(io.R/'tools/E1087_owned_worker.py'),role,case,dest];timeout=False;cleanup=None
            with io.local(out+'/'+name+'_stdout.bin').open('xb')as o,io.local(out+'/'+name+'_stderr.bin').open('xb')as e:
                p=subprocess.Popen(command,cwd=io.R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                try:code=p.wait(timeout=s['actor_seconds'])
                except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(p,io.local(out+'/'+name+'_cleanup'));code=p.wait(timeout=2)
            term=out+'/'+name+'_terminal.json';io.write(term,dict(parent_pid=os.getpid(),child_pid=p.pid,command=command,returncode=code,child_ended=p.poll()is not None,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.owned(dest).is_file();actors.append(dict(role=role,case=case,result=dest,terminal=term,success=ok))
            if ok:
                value=io.read(dest);assert value['pid']==p.pid and value['parent_pid']==os.getpid()and value['role']==role and value['case']==case and value['actual_source_APIs']==0;receipts.append(value)
    ready=controller['gate_pass']is True and controller['callback_entries']==1 and len(receipts)==8
    for r in receipts:
        if r['case']=='positive':ready=ready and r['gate_pass']is True and r['callback_entries']==1 and r['value']['text']==io.read(root+'/fixture_identity.json')['hand_oracles'][r['role']]
        else:ready=ready and r['gate_pass']is False and r['callback_entries']==0 and r['value']is None
    paths=[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()]+[a['result']for a in actors if a['success']]+[io.FREEZE,io.BASE+'/launch_permit.json'];bindings=dict(f['bindings']);bindings.update({p:io.sha(p)for p in paths});a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE'if len(receipts)==8 else'PARTIAL_REQUIRED_ACTOR',primary=True if ready else None,status='ACTUAL_INTERPRETER_GATES_QUALIFIED'if ready else'OWNED_PRODUCTION_GATE_NOT_READY',controller=controller,receipts=receipts,actors=actors,all_owned_children_ended=True,actual_source_APIs=0,bindings=bindings);io.verify_code();io.storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE';print('E1087 eight owned production-gate workers ended; no source or E1086 retry.')
