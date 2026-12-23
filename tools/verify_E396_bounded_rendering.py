from pathlib import Path
import sys,time,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E394_rendering_oracle import shapes
from tools.E396_bounded_rendering_oracle import oracle,decision
reg=load('data/metadata/E396_preregistration.json');verify_bindings(reg['bindings']);check_guard('E396_bounded_rendering_producer_v1');start=time.perf_counter();R=Path('results/E396/v1');assert load(R/'fixtures.json')==dict(tests=15,failures=0,errors=0);ss=shapes();count=0;total=0;states=0;placements=0;zero=0;monotonic=0;reasons={b:{} for b in reg['budgets']}
def audit_graph(d,pts,key,budget,result):
    raw=set(map(tuple,pts))
    if raw:
        ox=min(x for x,y in raw);oy=min(y for x,y in raw);obs={(x-ox,y-oy) for x,y in raw};w=max(x for x,y in obs)+1;h=max(y for x,y in obs)+1;origin=[ox,oy]
    else:obs=set();w=h=0;origin=[0,0]
    assert d['origin']==origin and d['size']==[w,h] and d['pixel_error_budget']==budget;cs=[];maxh=h
    for label,part in sorted(key.items()):
        x0=min(x for x,y in part);y0=min(y for x,y in part);part={(x-x0,y-y0) for x,y in part};tw=max(x for x,y in part)+1;th=max(y for x,y in part)+1;maxh=max(maxh,th)
        for x in range(w-tw+1):
            layer={(xx+x,y) for xx,y in part};extra=len(layer-obs)
            if extra<=budget:cs.append(dict(id=len(cs),label=label,start=x,end=x+tw,size=[tw,th],bits_hex=hex(sum(1<<(y*w+xx) for xx,y in layer)),unobserved_layer_pixels=extra))
    assert d['candidates']==cs and d['canvas_height']==maxh;s=d['states'];assert s[0]==dict(id=0,end=0,covered_bits_hex='0x0') and [x['id'] for x in s]==list(range(len(s)));reach={0}
    for a,b,ci,gap in sorted(d['edges'],key=lambda e:s[e[0]]['end']):
        assert a in reach;reach.add(b);c=cs[ci];assert s[b]['end']==c['end']>s[a]['end'];assert c['start']==0 and gap is None if a==0 else gap in d['allowed_gaps'] and c['start']==s[a]['end']+gap;assert int(s[b]['covered_bits_hex'],16)==int(s[a]['covered_bits_hex'],16)|int(c['bits_hex'],16)
    assert reach==set(range(len(s)));bits=sum(1<<(y*w+x) for x,y in obs);costs={x['id']:(int(x['covered_bits_hex'],16)^bits).bit_count() for x in s if x['end']==w};term=sorted(i for i,c in costs.items() if c<=budget);assert d['terminal_state_ids']==term and d['terminal_costs']=={str(i):costs[i] for i in term};counts=[0]*len(s)
    for sid in sorted(range(len(s)),key=lambda i:s[i]['end'],reverse=True):counts[sid]=int(sid in term)+sum(counts[b] for a,b,ci,g in d['edges'] if a==sid)
    assert counts==d['suffix_route_counts'] and counts[0]==d['proven_rendering_count_lower_bound'];records=[]
    for path,cost in zip(d['retained_routes'],d['retained_route_costs']):
        node=0;layers=[]
        for ei in path:
            a,b,ci,gap=d['edges'][ei];assert a==node;node=b;layers.append([cs[ci][k] for k in ['label','start','end']])
        assert node in term and cost==costs[node];records.append(dict(layers=layers,error=cost))
    assert len(d['retained_routes'])==len(d['retained_route_costs']) and sorted(records,key=lambda r:r['layers'])==result['renderings']
    return len(s),len(cs)

with (R/'all_cases.jsonl').open(encoding='utf8') as compact,gzip.open(R/'all_full_graphs.jsonl.gz','rt',encoding='utf8') as full,Path('results/E394/v1/all_cases.jsonl').open(encoding='utf8') as old:
    for mask in range(256):
        pts=[(i%4,i//4) for i in range(8) if mask&(1<<i)]
        for i,a in enumerate(ss):
            for j,b in enumerate(ss):
                for gi,gaps in enumerate(reg['gap_laws']):
                    previous=set()
                    for budget in reg['budgets']:
                        paths=oracle(pts,{'a':a,'b':b},gaps,budget);dd=decision(paths);expected=dict(status='COMPLETE',exact_rendering_count=len(paths),proven_rendering_count_lower_bound=len(paths),graph_construction_complete=True,renderings=paths,retained_sequences_exhaustive=True,**dd);ids=dict(mask=mask,key=[i,j],gap_law=gi,budget=budget);actual=json.loads(next(compact));assert actual==dict(**ids,result=expected);graphrow=json.loads(next(full));assert all(graphrow[k]==v for k,v in ids.items());d=graphrow['graph'];assert d['graph_construction_complete'] and d['exact_rendering_count']==len(paths) and all(d[k]==v for k,v in dd.items());ns,np=audit_graph(d,pts,{'a':a,'b':b},budget,expected);states+=ns;placements+=np
                        current={json.dumps(r,sort_keys=True) for r in paths};assert previous<=current;previous=current
                        if budget==0:
                            baseline=json.loads(next(old));legacy=dict(expected);legacy['renderings']=[r['layers'] for r in paths];assert baseline==dict(mask=mask,key=[i,j],gap_law=gi,result=legacy);assert all(r['error']==0 for r in paths);zero+=1
                        elif budget==2:monotonic+=1
                        reasons[budget][dd['reason']]=reasons[budget].get(dd['reason'],0)+1;count+=1;total+=len(paths)
                        if count%2048==0:dump(R/'independent_checkpoint.json',dict(cases=count,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
    assert not compact.read() and not full.read() and not old.read()
controls=load(R/'cap_controls.json');assert len(controls)==27;censored=0
for c in controls:
    pts=[(i%4,i//4) for i in range(8) if c['mask']&(1<<i)];key={'a':ss[0],'b':ss[0]};paths=oracle(pts,key,[-1,0,1],1);d=c['graph'];r=c['result'];audit_graph(d,pts,key,1,r);assert all(p in paths for p in r['renderings']) and r['proven_rendering_count_lower_bound']<=len(paths)
    if c['kind']=='route':assert r['graph_construction_complete'] and r['exact_rendering_count']==len(paths) and len(r['renderings'])==min(c['cap'],len(paths)) and (r['status']=='COMPLETE')==(len(paths)<=c['cap'])
    elif r['graph_construction_complete']:assert r['exact_rendering_count']==len(paths) and r['renderings']==paths
    else:assert r['exact_rendering_count'] is None
    if r['status']=='CENSORED':censored+=1;assert r['refused'] and r['supported_sequence'] is None and not r['retained_sequences_exhaustive'] and r['reason']=='CENSORED'
    else:assert all(r[k]==v for k,v in decision(paths).items()) and r['renderings']==paths
h=load(R/'huge_alias_fixture.json');assert h['exact_rendering_count']==2**100 and len(h['retained_routes'])==3 and h['status']=='CENSORED' and h['supported_sequence'] is None and h['refused'];assert len(h['states'])==101 and len(h['edges'])==200 and h['retained_route_costs']==[0,0,0]
c=load(R/'missing_key_counterexample.json');p=oracle(c['observed_points'],c['remaining_key'],[0],2);assert p==[dict(layers=[['b',0,2]],error=2)] and c['wrong_unique_supported'] and c['graph']['supported_sequence']==['b'];s=load(R/'summary.json');assert s['cases']==count==147456 and s['all_renderings']==total and zero==monotonic==49152;pred=dict(Q1='PASS',Q2='PASS',Q3='PASS',Q4='PASS');dump(R/'independent_validation.json',dict(status='pass',cases=count,all_renderings=total,zero_equivalence_cases=zero,nested_budget_cases=monotonic,full_graph_states=states,admissible_placements=placements,decision_counts_by_budget=reasons,cap_controls=27,censored_controls=censored,missing_key_wrong_unique_counterexample_preserved=True,final_predictions=pred,no_production_decoder_import=True,independent_full_point_unions_candidates_transitions_counts_and_error_sets=True,seconds=time.perf_counter()-start));print(dict(status='pass',cases=count,renderings=total,decision_counts=reasons,seconds=time.perf_counter()-start))
