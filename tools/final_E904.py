from pathlib import Path
import sys
import math
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E904_io import read,write,sha,now,local,permit,guard,REG,FREEZE,BASE
from tools.E904_audit_cases import audit_cases
permit()
guard('OP_E904_pipeline_v1')
pipe=read(BASE+'/pipeline.json')
assert pipe['all_owned_children_ended']
f=read(FREEZE)
bindings={**f['bindings'],FREEZE:sha(FREEZE),BASE+'/pipeline.json':sha(BASE+'/pipeline.json')}
for path in local(BASE+'/run').rglob('*'):
    if path.is_file() and path.suffix not in ['.pyc','.pyo']:
        bindings[path.relative_to(R).as_posix()]=sha(path.relative_to(R))
missing=[role for role in ['producer','reference'] if not local(BASE+'/run/'+role+'.json').is_file()]
process_ok=len(pipe['actors'])==2 and all(x['returncode']==0 and not x['timed_out'] and x['reaped'] for x in pipe['actors'])
if missing or not process_ok:
    result=dict(utc=now(),P0='PARTIAL_REQUIRED_DERIVATION_STAGE',P1='UNASSESSED',prediction_pass=None,
        analysis=None,original_missing_receipts=missing,all_owned_children_ended=True,bindings=bindings)
else:
    p,q=[read(BASE+'/run/'+role+'.json') for role in ['producer','reference']]
    assert p['role']=='producer' and q['role']=='reference' and p['pid']!=q['pid']
    for worker,process in zip([p,q],pipe['actors']):
        assert worker['pid']==process['pid'] and worker['source_hashes_unchanged']
        assert worker['fresh_source_cache_before_project_imports'] and worker['source_cache_pyc_count']==0
        assert worker['isolated_no_site_no_bytecode'] and worker['no_model_or_image_library_imports']
    assert p['source_hashes']==q['source_hashes'] and p['status']==q['status'] and p['result']==q['result']
    if p['status']!='DERIVATION_COMPLETE':
        result=dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_INPUT_CONTRACT',prediction_pass=None,
            analysis=None,all_owned_children_ended=True,bindings=bindings)
    else:
        reg=read(REG)
        for path,h in p['source_hashes'].items():
            assert sha(path)==h==reg['bindings'][path]
        source=read(reg['source_path'])['value']['baseline']['worker_checks']
        a=p['result']
        assert a['class_order']==[361,362,363,364] and a['original_margin']==1e-7 and a['physical_images']==4
        verification=audit_cases(source,a)
        predicted=all(r['counts']['unknown_accepted']>0 for r in a['roles'])
        assert a['prediction_pass']is predicted
        observed=any(r['counts']['unknown_accepted']>0 for r in a['roles'])
        result=dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',
            P1='UNCHANGED_RULE_ACCEPTS_MISSING_TRUTH_IN_CONTROL' if observed else 'NO_UNKNOWN_ACCEPTANCE_IN_FIXED_CONTROL',
            prediction_pass=predicted,analysis=a,independent_case_and_source_value_checks=verification,
            separate_original_roles_not_independent_plant_samples=True,
            no_new_model_source_image_native_or_holdout_use=True,no_threshold_adopted=True,
            all_owned_children_ended=True,bindings=bindings)
write(BASE+'/independent_audit.json',result)
print('E904 independent final retained; all cases/counts/gaps checked without displaying real score tables.')
