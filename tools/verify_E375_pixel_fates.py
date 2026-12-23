from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E375_preregistration.json');verify_bindings(reg['bindings']);check_guard('E375_pixel_fates_producer_v1');start=time.perf_counter()
assert load('results/E375/v1/fixtures.json')==dict(tests=10,failures=0,errors=0)
original={t:load(f'results/E358/v1/ownership_t{t}_c8.json') for t in (130,100,160)};output=load('results/E375/v1/all_pixel_fate_records.json');score=load('results/E374/v1/all_score_records.json');assert len(output)==46
indices={}
for t,r in original.items():
    width,height=r['band_size'];index={};component_ids=set()
    for e in r['all_global_components']:
        c=e['component'];assert e['component_index'] not in component_ids;component_ids.add(e['component_index']);ps=c['pixels'];assert len(ps)==len(set(ps))==c['area'] and all(type(p) is int and 0<=p<width*height for p in ps)
        xs=[p%width for p in ps];ys=[p//width for p in ps];assert c['bbox']==[min(xs),min(ys),max(xs)+1,max(ys)+1]
        for p in ps:assert p not in index;index[p]=dict(component_index=e['component_index'],owner=e['owner'],component_area=c['area'])
    indices[t]=index
expected=[];missing_total=0
for t in (100,160):
    for i,c in enumerate(reg['cells']):
        label=c['id'][4:];comp={}
        for tt in (130,t):
            es=[e for e in original[tt]['all_global_components'] if e['owner']==i and e['component']['area']>=12];assert len(es)==1;comp[tt]=es[0]
        a,b=comp[130],comp[t];rp=a['component']['pixels'];qp=b['component']['pixels'];r=set(rp);q=set(qp);lost=[]
        for p in rp:
            if p in q:continue
            entry=indices[t].get(p)
            if entry is None:name='absent'
            elif entry['owner'] is None:name='present_unknown_owner'
            elif entry['owner']==i:name='present_same_owner_other_component'
            else:name='present_other_owner'
            lost.append(dict(pixel=p,fate=name,query_component=entry))
        lost.sort(key=lambda x:x['pixel']);missing_total+=len(lost);assert len(lost)+len(r&q)==len(r) and len({x['pixel'] for x in lost})==len(lost)
        ab=a['component']['bbox'];bb=b['component']['bbox'];rd=[ab[2]-ab[0],ab[3]-ab[1]];qd=[bb[2]-bb[0],bb[3]-bb[1]];ratios=[F(abs(qd[j]-rd[j]),rd[j]) for j in (0,1)];raw=F(len(r&q),len(r|q))
        comparison=dict(reference_component_index=a['component_index'],query_component_index=b['component_index'],reference_bbox=ab,query_bbox=bb,reference_dimensions=rd,query_dimensions=qd,reference_area=len(r),query_area=len(q),shared_pixels=sorted(r&q),query_only_pixels=sorted(q-r),reference_missing_pixel_fates=lost,raw_pixel_jaccard=[raw.numerator,raw.denominator],absolute_relative_dimension_changes=[[f.numerator,f.denominator] for f in ratios],extent_shift_at_least_one_fifth=any(5*f.numerator>=f.denominator for f in ratios),fate_counts={name:sum(x['fate']==name for x in lost) for name in ('absent','present_same_owner_other_component','present_other_owner','present_unknown_owner')},global_reference_foreground=len(indices[130]),global_query_foreground=len(indices[t]),global_query_subset_reference=all(p in indices[130] for p in indices[t]),global_reference_subset_query=all(p in indices[t] for p in indices[130]))
        decision=[x for x in score if x['stage']=='threshold_transfer' and x['grid']==32 and x['threshold']==t and x['true_supplied_identity']==label];assert len(decision)==1
        expected.append(dict(label=label,threshold=t,owner=i,comparison=comparison,original_E374_primary_decision=decision[0]['decision'],original_E374_forced_unique_correct=decision[0]['forced_unique_correct']))
assert expected==output
summary=[dict(label=r['label'],threshold=r['threshold'],dimensions=[r['comparison']['reference_dimensions'],r['comparison']['query_dimensions']],area=[r['comparison']['reference_area'],r['comparison']['query_area']],fates=r['comparison']['fate_counts'],query_only=len(r['comparison']['query_only_pixels']),extent_change=r['comparison']['absolute_relative_dimension_changes'],extent_one_fifth=r['comparison']['extent_shift_at_least_one_fifth'],original_refused=r['original_E374_primary_decision']['refused']) for r in expected];assert summary==load('results/E375/v1/summary.json')
selected=[r for r in summary if r['threshold']==100 and r['label'] in reg['conditional_extent_prediction_labels']];pred=dict(D1='PASS',D2='PASS' if all(x['extent_one_fifth'] for x in selected) else 'FAIL');old=load('results/E375/v1/predictions.json');assert old['D1']=='PENDING_INDEPENDENT' and old['D2']==pred['D2']
assert all(x['comparison']['global_query_subset_reference'] for x in expected if x['threshold']==100) and all(x['comparison']['global_reference_subset_query'] for x in expected if x['threshold']==160)
sec=time.perf_counter()-start;assert sec<reg['math_seconds_cap'];p=Path('results/E375/v1/independent_validation.json');assert not p.exists();dump(p,dict(status='pass',pixel_fate_records=46,missing_reference_pixels=missing_total,source_dimension_and_membership_oracle=True,exact_disjoint_pixel_fate_partitions=True,global_foreground_threshold_monotonicity=True,no_production_diagnostic_import=True,final_predictions=pred,not_independent_source_or_causal_evidence=True,seconds=sec));print(dict(status='pass',predictions=pred,missing_reference_pixels=missing_total,seconds=sec))
