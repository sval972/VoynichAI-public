import ast,subprocess,os,json
from tools import E1097_io as io
from tools.E1097_process_contract import check

def freeze():
    assert io.verify(io.OWNED);io.guard('OP_E1097_unit_qualification_v1');q=io.read('data/metadata/E1097_unit_qualification.json');assert q['status']=='PASS' and all(io.sha(p)==h for p,h in q['bindings'].items());row=check('OWNED')
    io.guard('OP_E1097_process_qualification_v1');p=io.read('data/metadata/E1097_process_qualification.json');assert p['status']=='PASS' and all(io.sha(x)==h for x,h in p['bindings'].items())
    io.guard('OP_E1097_binary_qualification_v1');b=io.read('data/metadata/E1097_binary_qualification.json');assert b['status']=='PASS' and all(io.sha(p)==h for p,h in b['bindings'].items())
    assert not io.local(io.BASE+'/MEASURED').exists();paths=set(io.read(io.OWNED)['bindings'])|{io.OWNED,io.PROFILE}
    for folder,pat in [('tools','*E1097*'),('data/metadata','E1097*'),('experiments','E1097*'),('results/E1097','*'),('logs/storage_resume_2026_10_03','OP_E1097*')]:paths.update(p.relative_to(io.R).as_posix() for p in (io.R/folder).rglob(pat) if p.is_file() and p.suffix not in ['.pyc','.pyo'] and 'freeze_v1' not in p.name)
    for p in paths:
        if p.endswith('.py'):ast.parse(io.local(p).read_text())
    io.storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p) for p in sorted(paths)},runtime_files=io.read(io.PROFILE)['profile']['runtime_records'],whole_worker_qualification=row,source_GETs=0));print('E1097 full owned worker/terminal and binary delivery qualified; method frozen before measured process.')
def launch():
    from tools.E1011_git_batches import verify_committed
    assert io.verify();io.guard('OP_E1097_freeze_v1');verify_committed(sorted(set(io.read(io.FREEZE)['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1097 local committed release verified before measured worker.')
def final():
    assert io.verify();io.guard('OP_E1097_launch_gate_v1');row=check('MEASURED');paths=set(io.read(io.FREEZE)['bindings'])|{io.FREEZE,io.BASE+'/launch_permit.json'};paths.update(p.relative_to(io.R).as_posix() for p in io.local(io.BASE+'/MEASURED').rglob('*') if p.is_file());paths.add(io.BASE+'/MEASURED_intent.json')
    io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',P1='COMPLETE_OWNED_JSON_PERSISTENCE',primary=True,complete_measured_row=row,all_owned_children_ended=True,no_pending_source_intent=True,source_GETs=0,no_original_cause_or_regrade_claim=True,bindings={p:io.sha(p) for p in sorted(paths)}));print('E1097 full measured record/process/terminal independent checks complete; source0.')
def prepare():
    assert io.verify();io.guard('OP_E1097_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert all(io.sha(p)==h for p,h in a['bindings'].items());public={k:v for k,v in a.items() if k not in ['bindings','utc']};raw=b'E1097 COMPLETE OWNED JSON PERSISTENCE\n'+json.dumps(public,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')+b'\nEND E1097. No original-cause proof, source or decipherment admission.\n';assert len(raw)<=8192
    root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);p=root+'/common_ascii.txt';io.local(p).open('xb').write(raw);io.write(root+'/intent.json',dict(path=p,bytes=len(raw),SHA256=io.sha(p)));print('E1097 whole bounded owned summary prepared.')
def exact(r,raw):
    assert type(r) is dict and type(r.get('exit_code')) is int and r['exit_code']==0 and r.get('session_id') is None and type(r.get('output')) is str and r['output'].encode('ascii')==raw;return True
def record():
    assert io.verify();io.guard('OP_E1097_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes'] and io.sha(i['path'])==i['SHA256'] and exact(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_SHA256=io.sha(root+'/original_tool_return.json')));print('E1097 whole original bounded summary exact receipt complete.')
