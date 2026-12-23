import ast,subprocess,json
from tools import E1093_io as io
from tools.E1093_flow_contract import assess,complete,process
def freeze():
    assert io.preserved();q=io.read('data/metadata/E1093_owned_qualification_v2.json');assert q['status']=='PASS' and io.verify_map(q['bindings'])
    v=io.read('data/metadata/E1093_flow_qualification.json');assert v['status']=='PASS' and io.verify_map(v['bindings'])
    io.guard('OP_E1093_owned_qualification_v2');io.guard('OP_E1093_flow_qualification_v1')
    assert not io.local(io.BASE+'/flows').exists() and not io.local(io.BASE+'/launch_permit.json').exists()
    pins=dict(io.read('data/metadata/E1087_code_freeze.json')['bindings']);pins.update(io.read(io.REG)['bindings']);pins[io.REG]=io.sha(io.REG)
    paths=set(pins)|{'tools/console_ascii_bytes_v1.py','tools/run_with_storage_base_guard_v6_tree.py','tools/E1010_process_tree_v2.py','tools/E1011_git_batches.py','tools/E1092_partial_preservation.py','data/metadata/E1092_process_partial.json','data/metadata/E1087_code_freeze.json','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'}
    for folder,pattern in [('tools','*E1093*'),('data/metadata','E1093*'),('experiments','E1093*'),('results/E1093','*'),('logs/storage_resume_2026_10_03','OP_E1093*')]:paths.update(p.relative_to(io.R).as_posix() for p in (io.R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1093_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1093_freeze_v1_guard.json'}
    for p in paths:
        if p.endswith('.py'):ast.parse(io.local(p).read_text())
    io.storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p) for p in sorted(paths)},runtime_files=io.read('data/metadata/E1087_code_freeze.json')['runtime_files'],actual_source_APIs=0,actual_tool_flows_before_freeze=0))
    print('E1093 owned real-console code/helper/qualifications/full context footprints frozen; no actual flows/source.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();io.guard('OP_E1093_freeze_v1');f=io.read(io.FREEZE);verify_committed(sorted(set(f['bindings'])|{io.FREEZE}))
    commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip()
    import os
    io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1093 committed owned console release verified; no actual trial.')
def permit():
    io.verify();g=io.guard('OP_E1093_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==io.sha(io.FREEZE)
def flow_intent(flow):
    permit();s=io.read(io.SPEC);index=s['actual_flow_order'].index(flow)
    for prior in s['actual_flow_order'][:index]:
        folder=io.BASE+'/flows/'+prior;complete(io.read(folder+'/original_tool_return.json'),prior)
        assert io.read(folder+'/worker_terminal.json')['normal_worker_end'] is True and io.local(folder+'/completed_clock.json').is_file()
    folder=io.BASE+'/flows/'+flow;io.local(folder).mkdir(parents=True,exist_ok=False)
    io.write(folder+'/intent.json',dict(utc=io.now(),flow=flow,command=io.command(flow),freeze_SHA256=io.sha(io.FREEZE),once=True,args=dict(cmd=io.command(flow),max_output_tokens=2000,yield_time_ms=30000)))
    print('E1093 next fixed owned console intent prepared:',flow)
def final():
    permit();s=io.read(io.SPEC);f=io.read('data/metadata/E1093_owned_fixture.json');rows=[];all_values=[]
    for flow in s['actual_flow_order']:
        folder=io.BASE+'/flows/'+flow;ctx,_=io.flow_parts(flow);e=io.read(folder+'/original_tool_return.json');row=assess(e,flow)
        assert process(io.read(folder+'/intent.json'),io.read(folder+'/worker_intent.json'),io.read(folder+'/worker_terminal.json'),io.read(folder+'/completed_clock.json'),flow,f['SHA256'],f['bytes'],io.sha(io.FREEZE),io.read('data/metadata/E1087_code_freeze.json')['context_capsules'][ctx]['interpreter'])
        rows.append(dict(flow=flow,**row));all_values.append(row['profile_match'])
    primary=True if all(v is True for v in all_values) else False if all(v is not None for v in all_values) else None
    paths=set(io.read(io.FREEZE)['bindings'])|{io.FREEZE,io.BASE+'/launch_permit.json'}
    paths.update(p.relative_to(io.R).as_posix() for p in io.local(io.BASE+'/flows').rglob('*') if p.is_file())
    a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',primary=primary,status='OWNED_CONSOLE_COMPLETE_FOUR_FLOW_RESULT',rows=rows,all_owned_children_ended=True,actual_source_APIs=0,bindings={p:io.sha(p) for p in sorted(paths)})
    io.write(io.BASE+'/independent_audit.json',a);assert io.read(io.BASE+'/independent_audit.json')==a
    io.storage();print('E1093 complete four owned tool flows checked, audit exclusive-write/reread; zero source APIs.')
