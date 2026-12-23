from pathlib import Path
from fractions import Fraction as F
import sys,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.independent_local_context_audit import audit
p=load('data/metadata/E461_preregistration.json');f=load('data/metadata/E461_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E461_FIXED_CONTEXTS');o=Path('results/E461/v1');assert not (o/'independent_context_audit.json').exists();s=load(o/'summary.json');source=sorted(load('results/E438/v1/mapped_records.json'),key=lambda v:v['id']);assert len(source)==len(p['contexts'])==len(s['rows'])==19;original=p['source_original_size'];working=p['source_working_size'];rows=[]
with np.load('results/E456/v1/fitted_candidate.npz',allow_pickle=False) as z:matches={k:z[k].copy() for k in ['matched_source','fit_indices','check_indices']}
with np.load('results/E458/v1/selection.npz',allow_pickle=False) as z:centers=z['centers'].copy()
for raw,registered,r in zip(source,p['contexts'],s['rows']):
    assert raw['id']==registered['id']==r['id'] and raw['source_index']==registered['source_index']==r['source_index'];a,b,c,d=map(F,raw['raw_envelope_fraction']);bounds=[a-39,b-39,c+39,d+39];mapped=[bounds[0]*working[0]/original[0],bounds[1]*working[1]/original[1],bounds[2]*working[0]/original[0],bounds[3]*working[1]/original[1]];box=[math.floor(mapped[0]),math.floor(mapped[1]),math.ceil(mapped[2]),math.ceil(mapped[3])];clipped=[max(0,box[0]),max(0,box[1]),min(working[0],box[2]),min(working[1],box[3])];empty=clipped[2]<=clipped[0] or clipped[3]<=clipped[1];plan=dict(raw_expanded_edge_envelope_fraction=list(map(str,bounds)),working_expanded_edge_envelope_fraction=list(map(str,mapped)),unclipped_working_box=box,clipped_working_box=clipped,clipping_applied=box!=clipped,empty=empty,permitted=box==clipped and not empty,edge_scale_without_center_offset=True);assert plan==registered['plan']==r['plan']
    for subset in ['fit_indices','check_indices']:
        ids=[]
        for idx in matches[subset]:
            x,y=map(float,matches['matched_source'][idx]);sx=(x+.5)*original[0]/working[0];sy=(y+.5)*original[1]/working[1]
            if bounds[0]<=sx<bounds[2] and bounds[1]<=sy<bounds[3]:ids.append(int(idx))
        assert r['coverage'][subset]==dict(pair_indices=ids,count=len(ids),distinct_source_positions=len(set(tuple(map(float,matches['matched_source'][i])) for i in ids)))
    near=[i for i,(x,y) in enumerate(centers) if bounds[0]<=(int(x)+.5)*original[0]/working[0]<bounds[2] and bounds[1]<=(int(y)+.5)*original[1]/working[1]<bounds[3]];assert near==r['coverage']['E458_patch_center_indices']
    if plan['permitted']:
        spec=load(o/r['case']/'case_input.json');assert spec['box']==box and spec['poses']==p['poses'] and all(spec[k]==p[k] for k in ['source_path','target_path','support_path']);a=audit(o/r['case']);m=load(o/r['case']/'metrics.json');assert r['status']==a['decision'];secondary=m['candidate_minus_nominal_paired_score'];assert r['nominal_gap_supported']==(secondary is not None and secondary>=.1);rows.append(dict(id=r['id'],**a))
    else:assert r['status']=='UNKNOWN_CLIPPED_OR_EMPTY' and not r['nominal_gap_supported']
supported=sum(r['status']=='SUPPORTED_LOCAL_IMAGE_AGREEMENT' for r in s['rows']);nominal=sum(r['nominal_gap_supported'] for r in s['rows']);assert s['supported']==supported and s['nominal_gap_supported']==nominal;assert s['P2']==('SUPPORTED' if supported>=15 else 'FAIL_OR_UNKNOWN') and s['P4']==('SUPPORTED' if nominal>=15 else 'FAIL_OR_UNKNOWN');assert s['P3']==('SUPPORTED' if next(r for r in s['rows'] if r['id']==1)['status']=='SUPPORTED_LOCAL_IMAGE_AGREEMENT' else 'FAIL_OR_UNKNOWN');assert 'Ran 17 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train';verify_bindings(f['bindings']);dump(o/'independent_context_audit.json',dict(status='pass',contexts=19,supported=supported,nominal_gap_supported=nominal,scalar_samples=sum(r['scalar_samples'] for r in rows),scalar_correlations=sum(r['scalar_correlations'] for r in rows),max_sample_discrepancy=max((r['max_sample_discrepancy'] for r in rows),default=0),rows=rows,no_native_physical_units_or_language_truth=True,decoder_shared=True));print(load(o/'independent_context_audit.json'))
