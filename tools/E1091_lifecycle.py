import os,subprocess,ast,json
from tools import E1091_io as io
from tools.E1091_driver import run
from tools.E1091_final_contract import verify_audit,save_final,render
def parent():
    assert io.parent.verify()and io.parent.verify_map(io.read(io.REG)['bindings']);s=io.read(io.SPEC);assert io.sha(s['source'])==s['source_SHA256']and io.local(s['source']).stat().st_size==s['source_bytes']and io.read('data/metadata/E1090_process_outcome.json')['primary']is True
def freeze():
    parent();assert io.source_untouched();names=['data/metadata/E1091_owned_graph_qualification_v1.json','data/metadata/E1091_final_contract_qualification_v1.json'];tags=['OP_E1091_owned_graph_qualification_v1','OP_E1091_final_contract_qualification_v1']
    for name,tag in zip(names,tags):assert io.read(name)['status']=='PASS'and io.parent.verify_map(io.read(name)['bindings']);io.guard(tag)
    for p in ['launch_permit.json','source_config.json','source_run','independent_audit.json','original_final_failure_audit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
    paths={io.REG,io.SPEC,io.parent.FREEZE,'experiments/E1089_PROSPECTIVE_FONT_GRAPH_GATE_AMENDMENT_v1.md','tools/E1089_pair_links.py','tools/E1089_font_A.py','tools/E1089_font_B.py','tools/E1011_git_batches.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/check_staged_text_lint_OP.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'}
    for folder,pattern in [('tools','*E1091*'),('data/metadata','E1091*'),('experiments','E1091*'),('results/E1091','*'),('logs/storage_resume_2026_10_03','OP_E1091*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1091_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1091_freeze_v1_guard.json'}
    for p in paths:
        if p.endswith('.py'):ast.parse(io.local(p).read_text())
    io.storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.read(io.parent.FREEZE)['runtime_files'],parent_runtime_SHA256=io.sha(io.parent.FREEZE),source_graph_callbacks=0,expected_final_controller='tools/run_E1091_final_OP.py'));print('E1091 qualified graph/full-final contracts and full parent runtime frozen; no actual source callback.')
def launch():
    from tools.E1011_git_batches import verify_committed
    assert io.verify()and io.source_untouched();parent();io.guard('OP_E1091_freeze_v1');f=io.read(io.FREEZE);verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1091 committed metadata-only graph release verified; no actual source callback.')
def permit():
    assert io.verify();parent();g=io.guard('OP_E1091_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert type(p['creator_pid'])is int and p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)
def final():
    permit();assert io.source_untouched();s=io.read(io.SPEC);config=io.BASE+'/source_config.json';io.write(config,{k:s[k]for k in ['source','source_bytes','source_SHA256','expected_page_count']});a=run(config,io.BASE+'/source_run');a.update(config=config,creator_pid=os.getpid())
    required=a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']is a['source_identity_after']is True
    if required:
        for actor in a['actors']:
            v=io.read(actor['result']);required=required and actor['success']is True and v['runtime_gate_pass']is True and type(v['graph_callback_entries'])is int and v['graph_callback_entries']==1
    if not required:
        io.write(io.BASE+'/original_final_failure_audit.json',dict(utc=io.now(),status='ORIGINAL_REQUIRED_GRAPH_STAGE_FAILURE',original_audit=a,normal_independent_audit_not_written=True));raise RuntimeError('Original required graph stage failure; no normal final or retry')
    assert io.parent.verify_map(a['bindings']);save_final(io.BASE+'/independent_audit.json',a);io.storage();assert io.verify();print('E1091 original two-source-metadata-worker outcomes retained; zero text/raster/image APIs.')
def completed():
    permit();a=io.read(io.BASE+'/independent_audit.json');g=io.guard('OP_E1091_final_v1');assert verify_audit(a,g,io.read(io.SPEC));return a
def prepare():
    a=completed();raw=render(a,io.read(io.SPEC));root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1091 complete bounded graph metadata summary prepared; no source view yet.')
def record():
    from tools.E1085_io import exact_return
    a=completed();io.guard('OP_E1091_reading_prepare_v1');root=io.BASE+'/reading';intent=io.read(root+'/intent.json');raw=io.local(intent['path']).read_bytes();assert raw==render(a,io.read(io.SPEC))and len(raw)==intent['bytes']and io.sha(intent['path'])==intent['SHA256']and exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_original_saved_before_display=True,exact_whole_bytes_received=True,original_SHA256=io.sha(root+'/original_tool_return.json')));print('E1091 whole graph metadata exact original/once receipt verified.')
