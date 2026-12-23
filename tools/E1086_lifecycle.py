import os,sys,subprocess
from tools import E1086_io as io
def parent():
    s=io.read(io.SPEC);seal=io.read('results/E1085/report_artifact_manifest.json');p='data/metadata/E1085_process_outcome.json';assert io.sha(p)==seal['hashes'][p]and io.read(p)['primary']is True
    assert io.sha(s['source'])==s['source_SHA256']and io.local(s['source']).stat().st_size==s['source_bytes']and io.runtime()==io.read('data/metadata/E1085_code_freeze.json')['decoder_runtime_files'];assert io.read('results/E1085/v1/reading/return.json')['status']=='COMPLETE'
def freeze():
    parent();q=io.read('data/metadata/E1086_qualification.json');assert q['status']=='PASS';io.guard('OP_E1086_qualification_v1')
    for name in [io.REG,'data/metadata/E1086_qualification.json']:
        for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
    for p in [io.BASE+'/analysis_config.json',io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/reading']:assert not io.local(p).exists(),p
    paths=set(io.read(io.REG)['bindings'])|{io.REG}
    for folder,pattern in [('tools','*E1086*'),('data/metadata','E1086*'),('experiments','E1086*'),('results/E1086','*'),('logs/storage_resume_2026_10_03','OP_E1086*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1086_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1086_freeze_v1_guard.json'}
    paths.update(['tools/E1085_io.py','tools/E1073_io.py','tools/E1056_io.py','tools/E1069_io.py','tools/E1067_io.py','tools/E1074_partial_preservation.py','tools/OP012_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'])
    from tools.E1074_partial_preservation import check
    from tools.OP012_io import no_partial_backfill
    assert check()and no_partial_backfill();io.storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,actual_document_text_extractions=0));print('E1086 qualified whole-first-page code/input/runtime/parent frozen; zero source text.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();parent();io.guard('OP_E1086_freeze_v1');f=io.read(io.FREEZE);verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1086 committed release verified; no extraction yet.')
def permit():
    io.verify();parent();g=io.guard('OP_E1086_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)
def actual():
    from tools.E1086_driver import run
    permit();s=io.read(io.SPEC);io.write(io.BASE+'/analysis_config.json',{k:s[k]for k in ['source','source_bytes','source_SHA256']});a=run(io.BASE+'/analysis_config.json',io.BASE+'/run');a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json']});io.verify();parent();io.storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];print('E1086 first-page extraction workers ended; separate complete private witnesses; no human view yet.')
def prepare():
    permit();io.guard('OP_E1086_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']
    for p,h in a['bindings'].items():assert io.sha(p)==h,p
    raw=io.render(a);assert raw is not None;root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1086 complete bounded first-page window prepared; no other-page text.')
def record():
    permit();io.guard('OP_E1086_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=io.read(io.SPEC)['view_cap']and io.sha(i['path'])==i['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1086 whole exact original source-window exec return verified once.')
def semantic_check(a,m):
    assert type(m)is dict and set(m)=={'primary','title_anchors','organization_or_author_anchors','edition_or_date_anchors','explanation','semantic_observers','physical_identity'}and m['semantic_observers']==1 and type(m['semantic_observers'])is int and m['physical_identity']=='NOT_VERIFIED'and type(m['explanation'])is str and m['explanation']
    assert m['primary']is True or m['primary']is False or m['primary']is None
    for field in ['title_anchors','organization_or_author_anchors','edition_or_date_anchors']:
        anchors=m[field];assert type(anchors)is dict and set(anchors)=={'A','B'}
        for role,anchor in anchors.items():
            if anchor is not None:
                assert a['usable']and type(anchor)is str and anchor and anchor in next(w['text']for w in a['witnesses']if w['reader']==role)
    if m['primary']is True or m['primary']is False:assert a['usable']and all(m['title_anchors'][r]is not None for r in ['A','B'])
    return dict(status='PASS_LITERAL_FIELD_LINKAGE_ONLY',primary=m['primary'],independent_semantic_verification=False,semantic_observers=1)
