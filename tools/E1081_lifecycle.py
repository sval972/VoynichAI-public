import os,sys,subprocess
from tools import E1081_io as io
def parent():
    s=io.read(io.SPEC);a=io.read('results/E1080/v1/independent_audit.json')
    assert a['primary']is True and io.read('results/E1080/v1/reading/return.json')['status']=='COMPLETE'and io.read('results/E1080/report_artifact_manifest.json')['status']=='pass'
    for target,item in zip(s['targets'],a['projection']['summary']['selected_pair']):
        p=item['metadata'];assert target['role']==item['role']and target['url']==p['image_body_id']and target['expected_dimensions']==[p['image_body_width'],p['image_body_height']]
    assert len(s['targets'])==2
def freeze():
    from tools.E1081_preflight import validate
    assert validate();parent();q=io.read('data/metadata/E1081_qualification.json');assert q['status']=='PASS';io.guard('OP_E1081_qualification_v1');io.guard('OP_E1081_context_qualification_v1');io.guard('OP_E1081_pair_qualification_v1')
    names=[io.REG,'data/metadata/E1081_qualification.json','data/metadata/E1081_context_qualification.json','data/metadata/E1081_pair_qualification.json']
    paths=set(names)
    for name in names:
        for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p;paths.add(p)
    for t in io.read(io.SPEC)['targets']:assert not io.local(t['raw_root']).exists()
    assert not io.local(io.BASE+'/request_intent.json').exists()
    for folder,pattern in [('tools','*E1081*'),('data/metadata','E1081*'),('experiments','E1081*'),('results/E1081','*'),('logs/storage_resume_2026_10_03','OP_E1081*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1081_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1081_freeze_v1_guard.json'}
    paths.update(['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/OP012_io.py','tools/E1074_partial_preservation.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'])
    io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1081_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),network_runtime_files=io.network_runtime(),runtime_version=sys.version,actual_source_requests=0));print('E1081 qualified fixed pair source/code and separate runtime contexts frozen; zero GETs.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();parent();io.guard('OP_E1081_freeze_v1');f=io.read(io.FREEZE);assert io.runtime()==f['runtime_files']and io.network_runtime()==f['network_runtime_files'];verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1081 committed fixed-pair release verified before source stage.')
def source():
    from tools.E1081_transport import acquire
    io.verify();parent();g=io.guard('OP_E1081_launch_gate_v1');permit=io.read(io.BASE+'/launch_permit.json');assert permit['creator_pid']==g['worker_pid']and permit['freeze_SHA256']==io.sha(io.FREEZE)and io.network_runtime()==io.read(io.FREEZE)['network_runtime_files'];s=io.read(io.SPEC)
    io.write(io.BASE+'/request_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),targets=s['targets'],GET_budget=2,once_each=True,prospective_execution_spec_SHA256=io.sha('data/metadata/E1081_source_tool_arguments.json')))
    for target in s['targets']:
        io.local(target['raw_root']).mkdir(parents=True,exist_ok=False);meta=acquire(dict(s,**target),io.local(target['raw_root']+'/retained_entity.bin'));io.write(io.BASE+'/acquisition_'+target['role']+'.json',dict(utc=io.now(),**meta));io.storage()
    print('E1081 two fixed once-only GET stages ended; outcomes/raw/errors private, no decode or human pixels.')
def actual():
    from tools.E1081_context import validate_capture
    from tools.E1081_acquisition_check import check
    from tools.E1081_driver import run
    from tools.E1081_pair_decision import decide
    from tools.E1081_pair_reference import verify
    io.verify();parent();io.guard('OP_E1081_source_v1');validate_capture(io.read(io.BASE+'/source_original_tool_chain.json'),io.read('data/metadata/E1081_source_tool_arguments.json'));assert io.runtime()==io.read(io.FREEZE)['runtime_files'];s=io.read(io.SPEC);rows=[];bindings={}
    for target in s['targets']:
        role=target['role'];path=io.BASE+'/acquisition_'+role+'.json';meta=io.read(path);proof=check(meta,target,s);proofpath=io.BASE+'/acquisition_check_'+role+'.json';io.write(proofpath,dict(utc=io.now(),**proof))
        if proof['entity_admitted']:
            e=meta['entity'];config=io.BASE+'/analysis_'+role+'.json';io.write(config,dict(scope_target=role,source=e['path'],source_bytes=e['retained_bytes'],source_SHA256=e['sha256'],expected_dimensions=target['expected_dimensions']));audit=run(config,io.BASE+'/run/'+role)
        else:audit=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',status=meta['body_status'],primary=None,common=None,complete_common_contracts_identical=None,actors=[],bindings={},all_owned_children_ended=True,source_identity_after=True)
        auditpath=io.BASE+'/target_audit_'+role+'.json';io.write(auditpath,audit);bindings.update(audit['bindings']);bindings.update({p:io.sha(p)for p in [path,proofpath,auditpath]})
        if meta['entity']is not None:bindings[meta['entity']['path']]=meta['entity']['sha256']
        rows.append(dict(role=role,acquisition=meta,audit=audit))
    result=decide(rows);assert verify(rows,result);bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/request_intent.json',io.BASE+'/source_original_tool_chain.json']});result.update(utc=io.now(),target_outcomes=rows,bindings=bindings,all_owned_children_ended=True,source_identity_after=True,network_source_requests=2,human_pixel_views=0);io.verify();parent();io.storage();io.write(io.BASE+'/independent_audit.json',result);assert all(r['audit']['P0']=='PASS_SCOPED_PROVENANCE'for r in rows);print('E1081 both image technical outcomes and independent joint rule checked; no human pixels.')
def prepare():
    io.verify();parent();io.guard('OP_E1081_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']
    for p,h in a['bindings'].items():assert io.sha(p)==h,p
    raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1081 bounded whole pair technical summary prepared; zero image views.')
def record():
    io.verify();parent();io.guard('OP_E1081_reading_prepare_v1');root=io.BASE+'/reading';v=io.read(root+'/intent.json');raw=io.local(v['path']).read_bytes();assert len(raw)==v['bytes']<=io.read(io.SPEC)['view_cap']and io.sha(v['path'])==v['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1081 complete whole technical metadata return verified once.')
