from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.local_context_execution import execute
p=load('data/metadata/E461_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E461/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E461_context_plan','tests.test_local_context_agreement','tests.test_image_patch_agreement'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 17 tests' in q.stderr
with np.load('results/E456/v1/fitted_candidate.npz',allow_pickle=False) as z:matches={k:z[k].copy() for k in ['matched_source','fit_indices','check_indices']}
with np.load('results/E458/v1/selection.npz',allow_pickle=False) as z:oldcenters=z['centers'].copy()
rows=[];original=p['source_original_size'];working=p['source_working_size']
for record in p['contexts']:
    assert time.monotonic()-start<300;key='id'+str(record['id']);plan=record['plan'];bounds=list(map(__import__('fractions').Fraction,plan['raw_expanded_edge_envelope_fraction']));local={}
    for subset in ['fit_indices','check_indices']:
        ids=[int(i) for i in matches[subset] if bounds[0]<=(float(matches['matched_source'][i,0])+.5)*original[0]/working[0]<bounds[2] and bounds[1]<=(float(matches['matched_source'][i,1])+.5)*original[1]/working[1]<bounds[3]];positions=set(tuple(map(float,matches['matched_source'][i])) for i in ids);local[subset]=dict(pair_indices=ids,count=len(ids),distinct_source_positions=len(positions))
    local['E458_patch_center_indices']=[i for i,(x,y) in enumerate(oldcenters) if bounds[0]<=(int(x)+.5)*original[0]/working[0]<bounds[2] and bounds[1]<=(int(y)+.5)*original[1]/working[1]<bounds[3]]
    if plan['permitted']:
        spec=dict(case=key,source_path=p['source_path'],target_path=p['target_path'],support_path=p['support_path'],poses=p['poses'],source_free_only=False,native_role='TRAIN');m=execute(spec,plan['unclipped_working_box'],o/key);full=load(o/key/'metrics.json');nominal_supported=full['candidate_minus_nominal_paired_score'] is not None and full['candidate_minus_nominal_paired_score']>=.1
    else:m=dict(status='UNKNOWN_CLIPPED_OR_EMPTY',patches=0);nominal_supported=False
    row=dict(id=record['id'],source_index=record['source_index'],case=key,plan=plan,coverage=local,nominal_gap_supported=nominal_supported,**m);rows.append(row);print(dict(id=row['id'],status=row['status'],patches=row['patches'],nominal_gap_supported=nominal_supported),flush=True)
supported=sum(r['status']=='SUPPORTED_LOCAL_IMAGE_AGREEMENT' for r in rows);nominal=sum(r['nominal_gap_supported'] for r in rows);id1=next(r for r in rows if r['id']==1);dump(o/'summary.json',dict(status='pass_execution',contexts=19,supported=supported,nominal_gap_supported=nominal,P2='SUPPORTED' if supported>=15 else 'FAIL_OR_UNKNOWN',P3='SUPPORTED' if id1['status']=='SUPPORTED_LOCAL_IMAGE_AGREEMENT' else 'FAIL_OR_UNKNOWN',P4='SUPPORTED' if nominal>=15 else 'FAIL_OR_UNKNOWN',rows=rows,body_seconds=time.monotonic()-start,manual_views=0,E456_primary_refusal_preserved=True,not_native_protected_validation_or_physical_units=True));print(dict(supported=supported,nominal=nominal))
