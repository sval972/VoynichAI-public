import ast,os,sys,subprocess,json
from tools import E1096_io as io
from tools.E1096_context_contract import check as context_check
def freeze():
    io.verify(io.OWNED);q=io.read('data/metadata/E1096_owned_qualification.json');assert q['status']=='PASS' and io.verify_map(q['bindings']);io.guard('OP_E1096_owned_qualification_v1')
    b=io.read('data/metadata/E1096_binary_wrapper_qualification.json');assert b['status']=='PASS' and io.verify_map(b['bindings']);io.guard('OP_E1096_binary_wrapper_qualification_v1')
    assert not io.local(io.BASE+'/contexts').exists() and not io.local(io.BASE+'/launch_permit.json').exists()
    paths=set(io.read(io.OWNED)['bindings'])|{io.OWNED,io.REG,io.SPEC,io.PROFILE,'tools/console_ascii_bytes_v1.py','tools/E1011_git_batches.py','tools/run_with_storage_base_guard_v6_tree.py'}
    for folder,pattern in [('tools','*E1096*'),('data/metadata','E1096*'),('experiments','E1096*'),('results/E1096','*'),('logs/storage_resume_2026_10_03','OP_E1096*')]:paths.update(p.relative_to(io.R).as_posix() for p in (io.R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1096_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1096_freeze_v1_guard.json'}
    for p in paths:
        if p.endswith('.py'):ast.parse(io.local(p).read_text())
    io.storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p) for p in sorted(paths)},runtime_files=io.read(io.PROFILE)['profile']['runtime_records'],actual_context_trials=0,real_source_GETs=0,no_denied_runtime_path_read=True));print('E1096 owned method/profile/binary wrapper/code frozen before actual contexts; no source.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();io.guard('OP_E1096_freeze_v1');f=io.read(io.FREEZE);verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip()
    io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1096 committed owned release verified; actual context trials not yet started.')
def final():
    io.verify();io.guard('OP_E1096_launch_gate_v1');f=io.read(io.FREEZE);profile=io.read(io.PROFILE)['profile'];fixture=io.read('data/metadata/E1096_owned_fixture.json');rows=[]
    for role,suffix in [('ORDINARY_HTML','ordinary'),('REVIEWED_NETWORK_HTML','reviewed')]:
        folder=io.BASE+'/contexts/'+role;r=io.read(folder+'/result.json');t=io.read(folder+'/worker_terminal.json');assert t['result_SHA256']==io.sha(folder+'/result.json')
        plan=io.read('data/metadata/E1096_'+suffix+'_tool_arguments.json');chain=io.read(folder+'/original_tool_chain.json');g=io.guard('OP_E1096_'+suffix+'_context_v1')
        cb=io.read(folder+'/positive_callback/callback_result.json') if r['controls'][0]['gate_pass'] else None
        row=context_check(r,io.read(folder+'/worker_intent.json'),t,g,plan,chain,profile,fixture,cb,io.sha(io.FREEZE),io.sha(io.PROFILE),[io.local(p).as_posix() for p in f['bindings']]);rows.append(row)
        if cb is not None and role=='REVIEWED_NETWORK_HTML':assert io.sha(cb['retention']['entity']['path'])==fixture['SHA256']
    values=[r['forecast_pass'] for r in rows];primary=True if all(v is True for v in values) else False if all(v is not None for v in values) else None
    paths=set(f['bindings'])|{io.FREEZE,io.BASE+'/launch_permit.json'};paths.update(p.relative_to(io.R).as_posix() for p in io.local(io.BASE+'/contexts').rglob('*') if p.is_file())
    a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',primary=primary,status='OWNED_STAGE_SPECIFIC_CONTEXT_REGRESSION',rows=rows,all_owned_children_ended=True,real_source_GETs=0,bindings={p:io.sha(p) for p in sorted(paths)})
    io.write(io.BASE+'/independent_audit.json',a);assert io.read(io.BASE+'/independent_audit.json')==a;print('E1096 both genuine owned context contracts independently checked; no source.')
def prepare():
    io.verify();io.guard('OP_E1096_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and io.verify_map(a['bindings'])
    public={k:a[k] for k in ['P0','primary','status','rows','all_owned_children_ended','real_source_GETs']};raw=b'E1096 COMPLETE OWNED STAGE REGRESSION\n'+json.dumps(public,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')+b'\nEND E1096. Engineering qualification only; no source/meaning admitted.\n';assert len(raw)<=8192
    root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1096 complete bounded owned result window prepared.')
def exact(r,raw):
    assert type(r) is dict and type(r.get('exit_code')) is int and r['exit_code']==0 and r.get('session_id') is None and type(r.get('output')) is str and r['output'].encode('ascii')==raw;return True
def record():
    io.verify();io.guard('OP_E1096_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=8192 and io.sha(i['path'])==i['SHA256'] and exact(io.read(root+'/original_tool_return.json'),raw)
    io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1096 whole exact original owned result receipt verified.')
