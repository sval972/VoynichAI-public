import os,subprocess,ast
from tools import E1088_io as io
def parent():
    s=io.read(io.SPEC);assert io.sha(s['source'])==s['source_SHA256']and io.local(s['source']).stat().st_size==s['source_bytes'];assert io.prior.preserved()
    for scope in ['E1085','E1087']:
        p='data/metadata/'+scope+'_process_outcome.json';m=io.read('results/'+scope+'/report_artifact_manifest.json');assert io.sha(p)==m['hashes'][p]and io.read(p)['primary']is True
def freeze():
    parent();q=io.read('data/metadata/E1088_qualification.json');assert q['status']=='PASS';io.guard('OP_E1088_qualification_v1');assert io.verify(io.OWNED_MANIFEST)
    for n in [io.REG,'data/metadata/E1088_qualification.json']:
        assert io.verify_map(io.read(n)['bindings'])
    for p in [io.BASE+'/analysis_config.json',io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/reading',io.BASE+'/launch_permit.json']:assert not io.local(p).exists()
    pins=dict(io.read('data/metadata/E1087_code_freeze.json')['bindings'])
    for p,h in io.read(io.REG)['bindings'].items():assert p not in pins or pins[p]==h;pins[p]=h
    paths=set(pins)|{io.REG,'tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','tools/E1086_partial_preservation.py','tools/E1074_partial_preservation.py','tools/OP012_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'}
    for folder,pattern in [('tools','*E1088*'),('data/metadata','E1088*'),('experiments','E1088*'),('results/E1088','*'),('logs/storage_resume_2026_10_03','OP_E1088*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1088_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1088_freeze_v1_guard.json'}
    for p in paths:
        if p.endswith('.py'):ast.parse(io.local(p).read_text())
    io.storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.read('data/metadata/E1087_code_freeze.json')['runtime_files'],runtime_capsules_from='data/metadata/E1087_code_freeze.json',actual_source_text_APIs=0));print('E1088 wholepage2 navigation code/qualification/complete actual-context capsules frozen; no source text.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();parent();io.guard('OP_E1088_freeze_v1');f=io.read(io.FREEZE);verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1088 committed fixedpage2 release verified; no source text.')
def permit():
    io.verify();parent();g=io.guard('OP_E1088_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)
def actual():
    from tools.E1088_driver import run
    permit();s=io.read(io.SPEC);io.write(io.BASE+'/analysis_config.json',{k:s[k]for k in ['source','source_bytes','source_SHA256']});a=run(io.BASE+'/analysis_config.json',io.BASE+'/run');a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json']});io.verify();parent();io.storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];print('E1088 secondpage extraction workers ended; raw witnesses private, no view yet.')
def prepare():
    permit();io.guard('OP_E1088_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after'];assert io.verify_map(a['bindings']);raw=io.render(a);assert raw is not None;root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1088 complete bounded wholepage2 witness window prepared; no otherpage text.')
def record():
    permit();io.guard('OP_E1088_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=io.read(io.SPEC)['view_cap']and io.sha(i['path'])==i['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1088 whole exact original secondpage exec return verified once.')
def semantic_check(a,m):
    assert type(m)is dict and set(m)=={'primary','entries','compatible_entries','explanation','semantic_observers','identity_assessment','printed_page_to_physical_offset_inferred'}and type(m['semantic_observers'])is int and m['semantic_observers']==1 and m['identity_assessment']=='UNASSESSED_NOT_RECOVERED'and m['printed_page_to_physical_offset_inferred']is False and type(m['explanation'])is str and m['explanation']
    assert m['primary']is True or m['primary']is False or m['primary']is None;assert m['compatible_entries']is True or m['compatible_entries']is False or m['compatible_entries']is None
    assert type(m['entries'])is dict and set(m['entries'])=={'A','B'}
    for role,e in m['entries'].items():
        if e is not None:
            assert a['usable']and type(e)is dict and set(e)=={'entry_anchor','heading_anchor','printed_page_label','topic'}and e['topic']in ['UNITS','COMPOSITION']
            text=next(w['text']for w in a['witnesses']if w['reader']==role)
            for k in ['entry_anchor','heading_anchor','printed_page_label']:assert type(e[k])is str and e[k]and e[k]in text
            assert e['heading_anchor']in e['entry_anchor']and e['printed_page_label']in e['entry_anchor']
    if m['primary']is True:assert a['usable']and m['compatible_entries']is True and all(m['entries'][r]is not None for r in ['A','B'])and m['entries']['A']['topic']==m['entries']['B']['topic']
    if m['primary']is False:assert a['usable']and all(m['entries'][r]is None for r in ['A','B'])
    return dict(status='PASS_LITERAL_NAVIGATION_LINKAGE_ONLY',primary=m['primary'],semantic_observers=1,independent_semantic_verification=False,first_eligible_order_not_independently_verified=True,physical_text_completeness='NOT_VERIFIED',printed_label_offset_inference=False)
