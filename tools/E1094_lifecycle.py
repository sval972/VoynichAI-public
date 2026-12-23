import sys,os,subprocess,ast
from tools import E1094_io as io
def freeze():
    q=io.read('data/metadata/E1094_qualification.json');assert q['status']=='PASS' and io.verify_map(q['bindings']);io.guard('OP_E1094_qualification_v1')
    j=io.read('data/metadata/E1094_capture_qualification_v1.json');assert j['status']=='PASS_OWNED_V8_ONLY' and j['actual_managed_calls']==0 and j['capture_code_SHA256']==io.sha('data/metadata/E1094_capture_code.js.txt') and j['test_source_SHA256']==io.sha(j['test_source_path'])
    b=io.read('data/metadata/E1094_binary_wrapper_qualification.json');assert b['status']=='PASS_ACTUAL_OWNED_BINARY_WRAPPER' and io.verify_map(b['bindings']);io.guard('OP_E1094_binary_wrapper_qualification_v1')
    assert io.verify(io.OWNED);s=io.read(io.SPEC);assert s['call']==io.read('data/metadata/E1094_query_definition.json')['call_args']
    for p in [s['raw'],s['original'],s['capture_receipt'],io.BASE+'/run',io.BASE+'/raw',io.BASE+'/tool_intent.json']:assert not io.local(p).exists()
    io.write(io.BASE+'/actual_config.json',dict(problem=s));pins=dict(io.read('data/metadata/E1087_code_freeze.json')['bindings']);pins.update(io.read(io.REG)['bindings']);pins[io.REG]=io.sha(io.REG)
    paths=set(pins)|set(q['bindings'])|set(b['bindings'])|{'tools/console_ascii_bytes_v1.py','tools/E1083_assessment.py','tools/E1092_partial_preservation.py','data/metadata/E1092_process_partial.json','data/metadata/E1087_code_freeze.json','tools/E1087_runtime.py','tools/E1087_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E991_ledger_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'}
    for folder,pattern in [('tools','*E1094*'),('data/metadata','E1094*'),('experiments','E1094*'),('results/E1094','*'),('logs/storage_resume_2026_10_03','OP_E1094*')]:paths.update(p.relative_to(io.R).as_posix() for p in (io.R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1094_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1094_freeze_v1_guard.json'}
    for p in paths:
        if p.endswith('.py'):ast.parse(io.local(p).read_text())
    io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1094_freeze_v1',bindings={p:io.sha(p) for p in sorted(paths)},runtime_files=io.read('data/metadata/E1087_code_freeze.json')['runtime_files'],runtime_version=sys.version,actual_managed_calls=0,owned_binary_end_to_end_before_source=True))
    print('E1094 complete query/encoders/actual gates/binary wrapper code qualified and frozen; no source call.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();io.guard('OP_E1094_freeze_v1');f=io.read(io.FREEZE);verify_committed(sorted(set(f['bindings'])|{io.FREEZE}))
    commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip()
    io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1094 committed release verified; sole-call authorization permitted.')
def actual():
    from tools.E1094_driver import run
    io.inputs();a=run(io.BASE+'/actual_config.json',io.BASE+'/run');io.inputs();io.storage();io.write(io.BASE+'/independent_audit.json',a)
    assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['all_owned_children_ended'];print('E1094 complete managed-value encoder workers ended; source remains private.')
def prepare():
    io.inputs();io.guard('OP_E1094_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['inputs_identity_after'] and a['all_owned_children_ended'] and io.verify_map(a['bindings'])
    p=a['projection'];raw=(p['view'] if p is not None and p['view'] is not None else 'E1094 UNASSESSED RETURN CONTRACT; NO SOURCE VIEW.\n').encode('ascii');assert 0<len(raw)<=24576
    root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw)
    io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True,source_view=int(p is not None and p['view'] is not None)));print('E1094 whole bounded binary-helper window prepared; no source human display yet.')
def exact_return(r,raw):
    assert type(r) is dict and type(r['exit_code']) is int and r['exit_code']==0 and r.get('session_id') is None and type(r['output']) is str and r['output'].encode('ascii')==raw;return True
def record():
    io.inputs();io.guard('OP_E1094_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes()
    assert len(raw)==i['bytes']<=24576 and io.sha(i['path'])==i['SHA256'] and exact_return(io.read(root+'/original_tool_return.json'),raw)
    io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json'),source_views=i['source_view']));print('E1094 whole exact original binary-wrapper return verified once.')
