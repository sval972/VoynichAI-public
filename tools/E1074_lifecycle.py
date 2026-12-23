import sys,os,subprocess
from tools import E1074_io as io
def freeze():
    from tools.E1074_preflight import validate_evidence
    validate_evidence();q=io.read('data/metadata/E1074_qualification.json');assert q['status']=='PASS';io.guard('OP_E1074_qualification_v2');io.guard('OP_E1074_context_qualification_v1')
    for name in [io.REG,'data/metadata/E1074_qualification.json','data/metadata/E1074_context_qualification.json']:
        for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
    from tools.OP012_io import no_partial_backfill
    assert no_partial_backfill();s=io.read(io.SPEC)
    for p in [s['raw_root'],io.BASE+'/acquisition.json',io.BASE+'/analysis_config.json',io.BASE+'/run',io.BASE+'/request_intent.json']:assert not io.local(p).exists()
    paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1074_qualification.json','data/metadata/E1074_context_qualification.json'}|set(q['bindings'])
    for folder,pattern in [('tools','*E1074*'),('data/metadata','E1074*'),('experiments','E1074*'),('results/E1074','*'),('logs/storage_resume_2026_10_03','OP_E1074*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1074_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1074_freeze_v1_guard.json'}
    paths.update(['tools/E1056_io.py','tools/E1054_io.py','tools/E1069_io.py','tools/E1067_io.py','tools/E1073_io.py','tools/E1073_pdf_A.py','tools/E1073_pdf_B.py','tools/E1073_assessment.py','tools/E1064_selector_B.py','tools/E1013_lifecycle.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/OP012_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv']);io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1074_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),network_runtime_files=io.network_runtime(),decoder_runtime_files=io.decoder_runtime(),runtime_version=sys.version,actual_source_requests=0));print('E1074 qualified transport/two-PDF-text/input/context/code/runtime frozen; no request.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();io.guard('OP_E1074_freeze_v1');f=io.read(io.FREEZE);assert io.runtime()==f['runtime_files'];verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1074 committed release verified; prospective sole metadata request ready for tool review.')
def source():
    from tools.E1074_transport import acquire
    io.verify();g=io.guard('OP_E1074_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)and io.read(io.FREEZE)['network_runtime_files']==io.network_runtime();io.storage();s=io.read(io.SPEC)
    root=s['raw_root'];io.local(root).mkdir(parents=True,exist_ok=False)
    for path in [root+'/retained_entity.bin',io.BASE+'/acquisition.json',io.BASE+'/source_original_tool_chain.json']:assert not io.local(path).exists()
    io.write(io.BASE+'/request_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),url=s['url'],request_ordinal=1,launch_permit_SHA256=io.sha(io.BASE+'/launch_permit.json'),prospective_execution_spec_SHA256=io.sha('data/metadata/E1074_source_tool_arguments.json')))
    meta=acquire(s,io.local(root+'/retained_entity.bin'));io.write(io.BASE+'/acquisition.json',dict(utc=io.now(),**meta));io.storage();print('E1074 sole registered PDF GET ended; original entity/errors private, no PDF parse or human source display.')
def actual():
    from tools.E1074_acquisition_check import check
    from tools.E1074_driver import run
    io.verify_stage('decoder');proof=check();io.write(io.BASE+'/acquisition_independent_check.json',dict(utc=io.now(),**proof));meta=io.read(io.BASE+'/acquisition.json')
    if proof['entity_admitted']:
        b=meta['entity'];io.write(io.BASE+'/analysis_config.json',dict(source=b['path'],source_bytes=b['retained_bytes'],source_SHA256=b['sha256']));a=run(io.BASE+'/analysis_config.json',io.BASE+'/run')
    else:a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',status=meta['body_status'],primary=None,common=None,text_witnesses=None,container_and_page_contracts_identical=None,actors=[],bindings={},all_owned_children_ended=True,source_identity_after=True)
    a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/request_intent.json',io.BASE+'/acquisition.json',io.BASE+'/source_original_tool_chain.json',io.BASE+'/acquisition_independent_check.json']})
    if meta['entity']is not None:a['bindings'][meta['entity']['path']]=meta['entity']['sha256']
    a.update(network_source_requests=1,human_pixel_views=0);io.verify();io.storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];print('E1074 independent retention/context and two separate PDF text witnesses ended; no image selection or view.')
def prepare():
 io.verify();io.guard('OP_E1074_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 rendered=io.render(a);source_view=int(rendered is not None and a['text_witnesses']is not None);raw=rendered if rendered is not None else b'E1074 COMBINED TEXT WINDOW OVER CAP / NO SOURCE TEXT DISPLAY.\n';root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True,source_views=source_view,combined_window_cap_refused=rendered is None));print('E1074 complete combined selected-text view prepared or refused whole; no source text displayed yet.')
def record():
    io.verify();io.guard('OP_E1074_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=io.read(io.SPEC)['view_cap']and io.sha(i['path'])==i['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,source_views=i['source_views'],combined_window_cap_refused=i['combined_window_cap_refused'],original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1074 complete original bounded metadata return verified once.')
