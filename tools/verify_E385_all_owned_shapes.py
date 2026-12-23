from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E385_preregistration.json');verify_bindings(reg['bindings']);check_guard('E385_template_shapes_producer_v1');start=time.perf_counter()
assert load('results/E385/v1/fixtures.json')==dict(tests=20,failures=0,errors=0)
raw={}
for t in (130,100,160):
    rec=load(f'results/E358/v1/ownership_t{t}_c8.json');width,height=rec['band_size'];d={}
    for i,cell in enumerate(reg['cells']):
        matches=[e['component'] for e in rec['all_global_components'] if e['owner']==i and e['component']['area']>=12];assert len(matches)==1;c=matches[0]
        assert len(c['pixels'])==len(set(c['pixels']))==c['area'] and all(0<=p<width*height for p in c['pixels'])
        owned=[e['component'] for e in rec['all_global_components'] if e['owner']==i];pixels=sorted(p for part in owned for p in part['pixels']);assert len(pixels)==len(set(pixels));d[cell['id'][4:]]=[(p%width,p//width) for p in pixels]
    raw[t]=d


# Full ownership/uncertainty ledger independently replayed; old-major mask is a strict subset or equal.
ledgers=load('results/E385/v1/source_pixel_ledgers.json');membership_checks=[]
for threshold in (130,100,160):
    rec=load(f'results/E358/v1/ownership_t{threshold}_c8.json');ledger=ledgers[str(threshold)];width,height=rec['band_size'];globalpixels=[p for e in rec['all_global_components'] for p in e['component']['pixels']]
    assert len(globalpixels)==len(set(globalpixels)) and ledger['all_foreground_pixels']==sorted(globalpixels) and ledger['band_size']==[width,height]
    unknown=[dict(source_list_index=j,original_component_index=e.get('component_index'),area=e['component']['area'],pixels=e['component']['pixels']) for j,e in enumerate(rec['all_global_components']) if e['owner'] is None]
    assert unknown==ledger['unknown_owner_components'] and ledger['all_small_owned_components_retained']
    for i,(cell,item) in enumerate(zip(reg['cells'],ledger['entries'])):
        components=[dict(source_list_index=j,original_component_index=e.get('component_index'),area=e['component']['area'],pixels=e['component']['pixels']) for j,e in enumerate(rec['all_global_components']) if e['owner']==i]
        pixels=sorted(p for comp in components for p in comp['pixels']);major=next(comp for comp in components if comp['area']>=12);small=[comp for comp in components if comp['area']<12]
        assert item==dict(label=cell['id'][4:],components=components,pixels=pixels,major_component_indices=[major['source_list_index']],small_component_indices=[comp['source_list_index'] for comp in small],small_pixels=sum(comp['area'] for comp in small))
        assert set(major['pixels'])<=set(pixels)
        membership_checks.append(dict(threshold=threshold,label=item['label'],old_major_pixels=len(major['pixels']),all_owned_pixels=len(pixels),added_same_owner_small_pixels=item['small_pixels']))
assert len(membership_checks)==69
dump(Path('results/E385/v1/all_pixel_membership_checks.json'),membership_checks)

def oracle(points,g):
    if not points:return frozenset()
    x0=min(x for x,y in points);y0=min(y for x,y in points);e=max(max(x for x,y in points)-x0+1,max(y for x,y in points)-y0+1)
    # Evaluate each grid cell against exact positive pixel-square overlap.
    columns={gx:[y-y0 for x,y in points if (x-x0)*g<(gx+1)*e and (x-x0+1)*g>gx*e] for gx in range(g)}
    occupied=[]
    for gy in range(g):
        for gx in range(g):
            if any(y*g<(gy+1)*e and (y+1)*g>gy*e for y in columns[gx]):occupied.append(gy*g+gx)
    return frozenset(occupied)

expected={str(g):{str(t):{label:sorted(oracle(p,g)) for label,p in d.items()} for t,d in raw.items()} for g in (32,16)}
assert expected==load('results/E385/v1/normalized_representations.json');invs=[]
for g in (32,16):
    for label,p in raw[130].items():
        for factor in (2,3):
            expanded=[]
            for x,y in p:
                for xx in range(x*factor+3,(x+1)*factor+3):
                    for yy in range(y*factor+5,(y+1)*factor+5):expanded.append((xx,yy))
            invs.append(dict(grid=g,label=label,factor=factor,exact_same_representation=sorted(oracle(expanded,g))==expected[str(g)]['130'][label]))
assert invs==load('results/E385/v1/invariance_records.json')

def rational_scores(q,ts):
    out={}
    for k,m in ts.items():
        union=set(q);union.update(m);inter=sum(p in m for p in q);v=F(inter,len(union)) if union else F(0);out[k]=[v.numerator,v.denominator]
    return out
def decision(scored,nonempty):
    vs={k:F(*v) for k,v in scored.items()};best=max(vs.values());top=sorted(k for k,v in vs.items() if v==best);second=sorted(vs.values(),reverse=True)[1];margin=best-second
    use=bool(nonempty and len(top)==1 and 5*best.numerator>=4*best.denominator and 10*margin.numerator>=margin.denominator)
    return dict(top_labels=top,accepted_label=top[0] if use else None,best=[best.numerator,best.denominator],second=[second.numerator,second.denominator],margin=[margin.numerator,margin.denominator],query_nonempty=nonempty,refused=not use)
labels=list(raw[130]);records=[]
for g in (32,16):
    ts={k:set(v) for k,v in expected[str(g)]['130'].items()}
    for t in (100,160):
        for label,pts in raw[t].items():
            q=set(expected[str(g)][str(t)][label]);sc=rational_scores(q,ts);de=decision(sc,bool(q));records.append(dict(stage='threshold_transfer',grid=g,threshold=t,true_supplied_identity=label,scores=sc,decision=de,accepted_correct=de['accepted_label']==label,accepted_wrong=de['accepted_label'] is not None and de['accepted_label']!=label,forced_unique_correct=de['top_labels']==[label]))
            rotated={labels[(i+1)%len(labels)]:sc[k] for i,k in enumerate(labels)};dd=decision(rotated,bool(q));records.append(dict(stage='wrong_key',grid=g,threshold=t,true_supplied_identity=label,scores=rotated,decision=dd,accepted_original_correct=dd['accepted_label']==label,accepted_wrong_for_original=dd['accepted_label'] is not None and dd['accepted_label']!=label))
    for label,q in ts.items():
        alt={**ts,'ALIAS_'+label:q};sc=rational_scores(q,alt);records.append(dict(stage='alias',grid=g,true_supplied_identity=label,scores=sc,decision=decision(sc,True)))
    sc=rational_scores(set(),ts);records.append(dict(stage='blank',grid=g,scores=sc,decision=decision(sc,False)))
assert records==load('results/E385/v1/all_score_records.json');summ=[]
for g in (32,16):
    for t in (100,160):
        a=[r for r in records if r['stage']=='threshold_transfer' and r['grid']==g and r['threshold']==t];summ.append(dict(grid=g,threshold=t,cases=len(a),accepted_correct=sum(x['accepted_correct'] for x in a),accepted_wrong=sum(x['accepted_wrong'] for x in a),refused=sum(x['decision']['refused'] for x in a),forced_unique_correct=sum(x['forced_unique_correct'] for x in a),ties=sum(len(x['decision']['top_labels'])>1 for x in a)))
summary=load('results/E385/v1/summary.json');assert summary['transfer']==summ and summary['score_records']==len(records)==232 and summary['invariance_records']==len(invs)==92
distinct=len({tuple(m) for m in expected['32']['130'].values()});assert distinct==summary['primary_reference_distinct']
primary=[r for r in summ if r['grid']==32];pred=dict(G1='PASS',G2='PASS' if distinct==23 else 'FAIL',G3='PASS' if all(x['exact_same_representation'] for x in invs) else 'FAIL',G4='PASS' if all(x['accepted_correct']>=21 and x['accepted_wrong']==0 for x in primary) else 'FAIL',G5='PASS' if all(r['decision']['refused'] for r in records if r['stage'] in ('alias','blank')) else 'FAIL',G6='PASS' if all(not r['accepted_original_correct'] for r in records if r['stage']=='wrong_key') else 'FAIL')
old=load('results/E385/v1/predictions.json');assert old['G1']=='PENDING_INDEPENDENT' and all(old[k]==v for k,v in pred.items() if k!='G1')
seconds=time.perf_counter()-start;assert seconds<reg['math_seconds_cap'];p=Path('results/E385/v1/independent_validation.json');assert not p.exists();dump(p,dict(status='pass',all_normalized_source_shapes=138,all_score_records=len(records),all_score_entries=sum(len(r['scores']) for r in records),invariance_records=len(invs),exact_cell_overlap_oracle=True,no_production_shape_import=True,final_predictions=pred,not_independent_handwriting_or_key_recovery=True,seconds=seconds));print(dict(status='pass',predictions=pred,seconds=seconds))
