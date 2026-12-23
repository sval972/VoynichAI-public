"""Independent interval-union oracle with direct projection-contiguity checks."""
from pathlib import Path
import sys,json,hashlib,time
sys.path.insert(0,str(Path.cwd()))
from tools.research_checkpoint_helpers import check_guard
root=Path.cwd();start=time.perf_counter()
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def sha(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E359_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
for t in ('E357_components_qualification_v1','E358_window_ownership_independent_v1','E359_horizontal_candidates_v1'):check_guard(t)
assert read('results/E359/v1/fixtures.json')==dict(tests=8,failures=0,errors=0)
summ=[];total_components=total_units=total_pixels=0
for d in reg['records']:
    src=read(d['source']);printed=d['role']=='printed_key';cs=[v['component'] for v in src['all_global_components']] if printed else src['all_components'];w,h=d['width'],d['height']
    kept=[];small=[]
    for i,c in enumerate(cs):
        xs=sorted({p%w for p in c['pixels']});ys=[p//w for p in c['pixels']]
        assert xs==list(range(c['bbox'][0],c['bbox'][2])) and c['bbox'][1]==min(ys) and c['bbox'][3]==max(ys)+1
        (kept if c['area']>=12 else small).append(i)
    intervals=sorted((cs[i]['bbox'][0],cs[i]['bbox'][2],i) for i in kept);groups=[]
    for a,b,i in intervals:
        if not groups or a>groups[-1][1]:groups.append([a,b,[i]])
        else:groups[-1][1]=max(b,groups[-1][1]);groups[-1][2].append(i)
    units=[]
    for a,b,ids in groups:
        ids.sort();bbox=[a,min(cs[i]['bbox'][1] for i in ids),b,max(cs[i]['bbox'][3] for i in ids)]
        u=dict(x_span=[a,b],component_indices=ids,foreground_pixels=sum(cs[i]['area'] for i in ids),bbox=bbox)
        if printed:
            owners=[src['all_global_components'][i]['owner'] for i in ids];known=sorted(set(v for v in owners if v is not None));unknown=None in owners
            u.update(component_owner_indices=known,has_unknown_owner=unknown,specific_owner=known[0] if len(known)==1 and not unknown else None,cell_membership_counts=[sum(src['all_global_components'][i]['counts'][j] for i in ids) for j in range(23)])
        units.append(u)
    count=len(units);match=None if d['reference_length'] is None else count==d['reference_length']
    out=dict(units=units,kept_component_indices=kept,excluded_small_component_indices=small,empty_gaps=[[a[1],b[0]] for a,b in zip(groups,groups[1:])],candidate_count=count,retained_component_count=len(kept),small_component_count=len(small),descriptor=d,source_sha256=sha(d['source']),matches_expanded_reference=match)
    assert out==read(f'results/E359/v1/{d["id"]}_t{d["threshold"]}_c{d["connectivity"]}.json')
    assert count<=len(kept) and sum(u['foreground_pixels'] for u in units)==sum(cs[i]['area'] for i in kept)
    summ.append(dict(descriptor=d,candidate_count=count,retained_component_count=len(kept),small_component_count=len(small),matches_expanded_reference=match,specific_owner_sequence=[u['specific_owner'] for u in units] if printed else None))
    total_components+=len(cs);total_units+=count;total_pixels+=sum(c['area'] for c in cs);assert time.perf_counter()-start<=300
assert summ==read('results/E359/v1/summary.json') and len(summ)==60
primary=[s for s in summ if s['descriptor']['connectivity']==8]
key=[s for s in primary if s['descriptor']['role']=='printed_key'];ink=[s for s in primary if s['descriptor']['role']=='historical_ink']
robust=[f'ink_{i}' for i in range(1,7) if all(s['matches_expanded_reference'] is False for s in ink if s['descriptor']['id']==f'ink_{i}')]
g3=all(s['candidate_count']==23 and s['specific_owner_sequence']==list(range(23)) for s in key);g5=all(s['candidate_count']==7 for s in ink if s['descriptor']['id']=='ink_1')
p=read('results/E359/v1/predictions.json');assert p['G1']=='PASS' and p['G2']=='PENDING_INDEPENDENT' and p['G3']==('PASS' if g3 else 'FAIL') and p['G4']==('PASS' if robust else 'FAIL') and p['G5']==('PASS' if g5 else 'FAIL') and p['robust_ink_mismatches']==robust
v=dict(status='pass',records=60,components_checked=total_components,candidate_units_checked=total_units,foreground_membership_entries=total_pixels,independent_interval_union=True,no_production_projection_import=True,all_noise_and_unknown_reference_retained=True,final_gates={k:('PASS' if k=='G2' else p[k]) for k in ('G1','G2','G3','G4','G5')},seconds=time.perf_counter()-start)
(root/'results/E359/v1/independent_validation.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8');print(v)
