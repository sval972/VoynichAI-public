"""Registered conditional origin / one GET / metadata-only PDF lifecycle."""
import os,sys,subprocess,json
from tools import E1085_io as io
from tools.E1085_stage import origin_runtime,verify_origin_runtime,storage

def parent():
    k=io.read('data/metadata/E1085_known_reference_context.json');s=io.read(io.SPEC)
    for p,h in [(k['parent_index_entity_path'],k['parent_index_entity_SHA256']),('results/E1084/v1/independent_audit.json',k['parent_audit_SHA256']),('results/E1084/v1/reading/common_ascii.txt',k['parent_complete_view_SHA256']),('results/E1084/report_artifact_manifest.json',k['parent_closure_SHA256'])]:assert io.sha(p)==h,p
    outcome='data/metadata/E1084_process_outcome.json';seal=io.read('results/E1084/report_artifact_manifest.json');assert io.sha(outcome)==seal['hashes'][outcome]and io.read(outcome)['primary']is True
    assert all(s['origin'][p]==k[p]for p in ['literal_href','literal_supplied_base','parent_index_URL'])and s['url']==k['proposed_derived_URL']and k['parent_selected_anchor_indices']==[20]

def freeze():
    from tools.E1085_preflight import validate_evidence
    assert validate_evidence();parent();s=io.read(io.SPEC)
    qs=['origin_qualification_v2','container_qualification_v1','transport_qualification_v1','acquisition_qualification','context_qualification_v2','response_cleanup_qualification']
    tags=['origin_qualification_v2','container_qualification_v1','transport_qualification_v1','acquisition_qualification_v1','context_qualification_v2','response_cleanup_v2']
    for q,tag in zip(qs,tags):
        v=io.read('data/metadata/E1085_'+q+'.json');assert v['status']=='PASS';io.guard('OP_E1085_'+tag)
        for p,h in v['bindings'].items():assert io.sha(p)==h,p
    for p,h in io.read(io.REG)['bindings'].items():assert io.sha(p)==h,p
    for p in [s['raw_root'],io.BASE+'/origin_audit.json',io.BASE+'/origin_A.json',io.BASE+'/origin_B.json',io.BASE+'/acquisition.json',io.BASE+'/analysis_config.json',io.BASE+'/run',io.BASE+'/request_intent.json',io.BASE+'/source_original_tool_chain.json']:assert not io.local(p).exists(),p
    from tools.OP012_io import no_partial_backfill
    from tools.E1074_partial_preservation import check
    assert no_partial_backfill()and check()
    paths=set(io.read(io.REG)['bindings'])|{io.REG}
    for folder,pattern in [('tools','*E1085*'),('data/metadata','E1085*'),('experiments','E1085*'),('results/E1085','*'),('logs/storage_resume_2026_10_03','OP_E1085*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1085_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1085_freeze_v1_guard.json'}
    paths.update(['tools/E1067_io.py','tools/E1073_io.py','tools/E1056_io.py','tools/E1069_io.py','tools/E1074_partial_preservation.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/OP012_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'])
    storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.decoder_runtime(),network_runtime_files=io.network_runtime(),decoder_runtime_files=io.decoder_runtime(),origin_runtime_files=origin_runtime(),runtime_version=sys.version,actual_source_requests=0,actual_source_reference_resolutions=0));print('E1085 qualified origin/transport/container/context/code/runtime frozen; no source operation.')

def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify_stage('decoder');verify_origin_runtime();parent();io.guard('OP_E1085_freeze_v1');f=io.read(io.FREEZE);verify_committed(sorted(set(f['bindings'])|{io.FREEZE}))
    commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1085 committed qualified release verified; origin gate ready.')

def permit():
    io.verify();parent();g=io.guard('OP_E1085_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)

def origin():
    from tools.E1085_origin_gate import evaluate,admitted_url
    permit();verify_origin_runtime();s=io.read(io.SPEC);before=json.dumps(s['origin'],sort_keys=True);a=evaluate(s['origin']);assert json.dumps(s['origin'],sort_keys=True)==before
    if a['primary']is True:assert admitted_url(a,s)==s['url']
    for row in a['records']:io.write(io.BASE+'/origin_'+row['role']+'.json',row)
    a.update(utc=io.now(),creator_pid=os.getpid(),bindings={p:io.sha(p)for p in [io.SPEC,io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/origin_A.json',io.BASE+'/origin_B.json','data/metadata/E1085_known_reference_context.json']},input_unchanged=True)
    io.write(io.BASE+'/origin_audit.json',a);print('E1085 complete actual origin ledgers retained; no document GET or content read.')

def origin_proof():
    permit();g=io.guard('OP_E1085_origin_v1');a=io.read(io.BASE+'/origin_audit.json');assert a['creator_pid']==g['worker_pid']and a['input_unchanged']and a['new_source_requests']==0
    for p,h in a['bindings'].items():assert io.sha(p)==h,p
    for row in a['records']:assert row==io.read(io.BASE+'/origin_'+row['role']+'.json')
    return a

def source():
    from tools.E1085_transport import acquire
    from tools.E1085_origin_gate import admitted_url
    a=origin_proof();s=io.read(io.SPEC);assert admitted_url(a,s)==s['url'];io.verify_stage('network');storage();root=s['raw_root'];io.local(root).mkdir(parents=True,exist_ok=False)
    for p in [root+'/retained_entity.bin',io.BASE+'/acquisition.json',io.BASE+'/source_original_tool_chain.json']:assert not io.local(p).exists()
    io.write(io.BASE+'/request_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),url=s['url'],request_ordinal=1,origin_audit_SHA256=io.sha(io.BASE+'/origin_audit.json'),launch_permit_SHA256=io.sha(io.BASE+'/launch_permit.json'),prospective_execution_spec_SHA256=io.sha('data/metadata/E1085_source_tool_arguments.json')))
    meta=acquire(s,io.local(root+'/retained_entity.bin'));io.write(io.BASE+'/acquisition.json',dict(utc=io.now(),**meta));storage();print('E1085 sole origin-gated PDF GET ended; raw bytes private; no PDF parsing, text or pixels.')

def actual():
    from tools.E1085_acquisition_check import check
    from tools.E1085_driver import run
    from tools.E1085_origin_gate import admitted_url
    io.verify_stage('decoder');verify_origin_runtime();o=origin_proof();s=io.read(io.SPEC);meta=None;requests=0
    a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',status='ROOT_REFERENCE_ORIGIN_NOT_READY',primary=None,common=None,complete_common_contracts_identical=None,page_inventory_counts=None,actors=[],bindings={},all_owned_children_ended=True,source_identity_after=True)
    if o['primary']is True:
        assert admitted_url(o,s)==s['url'];proof=check();io.write(io.BASE+'/acquisition_independent_check.json',dict(utc=io.now(),**proof));meta=io.read(io.BASE+'/acquisition.json');requests=1
        if proof['entity_admitted']:
            b=meta['entity'];io.write(io.BASE+'/analysis_config.json',dict(source=b['path'],source_bytes=b['retained_bytes'],source_SHA256=b['sha256']));a=run(io.BASE+'/analysis_config.json',io.BASE+'/run')
        else:a['status']=meta['body_status']
        for p in [io.BASE+'/request_intent.json',io.BASE+'/acquisition.json',io.BASE+'/source_original_tool_chain.json',io.BASE+'/acquisition_independent_check.json']:a['bindings'][p]=io.sha(p)
        if meta['entity']is not None:a['bindings'][meta['entity']['path']]=meta['entity']['sha256']
    else:
        for p in [s['raw_root'],io.BASE+'/request_intent.json',io.BASE+'/acquisition.json',io.BASE+'/source_original_tool_chain.json',io.BASE+'/analysis_config.json',io.BASE+'/run']:assert not io.local(p).exists(),p
    a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/origin_audit.json',io.BASE+'/origin_A.json',io.BASE+'/origin_B.json']})
    b=meta['entity']if meta else None;a.update(origin_status=o['status'],origin_verified=o['primary']is True,network_source_requests=requests,source_entity=None if b is None else dict(path=b['path'],bytes=b['retained_bytes'],SHA256=b['sha256']),document_text_extractions=0,document_image_views=0)
    io.verify_stage('decoder');parent();storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];print('E1085 origin/retention/context and complete container/page metadata gates ended; zero text or pixels.')

def prepare():
    permit();io.guard('OP_E1085_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']
    for p,h in a['bindings'].items():assert io.sha(p)==h,p
    raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1085 bounded complete container metadata view prepared; no document content.')

def record():
    permit();io.guard('OP_E1085_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=io.read(io.SPEC)['view_cap']and io.sha(i['path'])==i['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1085 whole original metadata exec return verified once.')
