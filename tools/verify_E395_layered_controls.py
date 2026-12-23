from pathlib import Path
import sys,time,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E394_rendering_oracle import oracle,decision
reg=load('data/metadata/E395_preregistration.json');verify_bindings(reg['bindings']);check_guard('E395_layered_controls_producer_v1');start=time.perf_counter();R=Path('results/E395/v1');assert load(R/'fixtures.json')==dict(tests=14,failures=0,errors=0);source=load('results/E385/v1/source_pixel_ledgers.json')['130'];sw,sh=source['band_size'];templates={e['label']:[(p%sw,p//sw) for p in e['pixels']] for e in source['entries']};labels=list(templates);assert load(R/'source_key.json')==dict(templates={k:[list(p) for p in v] for k,v in templates.items()},original_source_pixels={e['label']:e['pixels'] for e in source['entries']},source_size=source['band_size']);checks=0;totalstates=0;totalplacements=0;totalrenderings=0
def audit(name,points,key):
    global checks,totalstates,totalplacements,totalrenderings
    d=load(R/(name+'.json'));raw=set(map(tuple,points))
    if raw:
        ox=min(x for x,y in raw);oy=min(y for x,y in raw);pts={(x-ox,y-oy) for x,y in raw};w=max(x for x,y in pts)+1;h=max(y for x,y in pts)+1;origin=[ox,oy]
    else:pts=set();w=h=0;origin=[0,0]
    assert d['origin']==origin and d['size']==[w,h] and d['allowed_gaps']==reg['gaps'];candidates=[]
    for k,v in sorted(key.items()):
        xx=min(x for x,y in v);yy=min(y for x,y in v);part={(x-xx,y-yy) for x,y in v};ww=max(x for x,y in part)+1;hh=max(y for x,y in part)+1
        if hh>h:continue
        for x in range(w-ww+1):
            layer={(px+x,y) for px,y in part}
            if layer<=pts:candidates.append(dict(id=len(candidates),label=k,start=x,end=x+ww,size=[ww,hh],bits_hex=hex(sum(1<<(y*w+px) for px,y in layer))))
    assert d['candidates']==candidates;ss=d['states'];assert [s['id'] for s in ss]==list(range(len(ss))) and ss[0]==dict(id=0,end=0,covered_bits_hex='0x0');observed=sum(1<<(y*w+x) for x,y in pts);reachable={0}
    for s in ss:assert not int(s['covered_bits_hex'],16)&~observed and 0<=s['end']<=w
    for a,b,ci,gap in sorted(d['edges'],key=lambda e:ss[e[0]]['end']):
        assert a in reachable;reachable.add(b);c=candidates[ci];aa=ss[a];bb=ss[b];assert bb['end']==c['end']>aa['end'] and (c['start']==0 and gap is None if a==0 else gap in reg['gaps'] and c['start']==aa['end']+gap);assert int(bb['covered_bits_hex'],16)==int(aa['covered_bits_hex'],16)|int(c['bits_hex'],16)
    assert reachable==set(range(len(ss)));term=[s['id'] for s in ss if s['end']==w and int(s['covered_bits_hex'],16)==observed];assert d['terminal_state_ids']==term;counts=[0]*len(ss)
    for sid in sorted(range(len(ss)),key=lambda i:ss[i]['end'],reverse=True):counts[sid]=int(sid in term)+sum(counts[b] for a,b,ci,g in d['edges'] if a==sid)
    assert counts==d['suffix_route_counts'] and counts[0]==d['proven_rendering_count_lower_bound'];paths=sorted([[[candidates[d['edges'][ei][2]][k] for k in ['label','start','end']] for ei in p] for p in d['retained_routes']]);expected=oracle(points,key,reg['gaps']);assert all(p in expected for p in paths) and len(paths)==len({json.dumps(p) for p in paths})
    if d['graph_construction_complete']:
        assert d['exact_rendering_count']==len(expected)==counts[0] and len(paths)==min(len(expected),reg['route_cap'])
    else:assert d['exact_rendering_count'] is None and counts[0]<=len(expected)
    if d['status']=='COMPLETE':
        dd=decision(expected);assert paths==expected and all(d[k]==v for k,v in dd.items()) and d['retained_sequences_exhaustive']
    else:assert d['refused'] and d['supported_sequence'] is None and d['reason']=='CENSORED' and not d['retained_sequences_exhaustive']
    checks+=1;totalstates+=len(ss);totalplacements+=len(candidates);totalrenderings+=len(expected);dump(R/'independent_checkpoint.json',dict(controls=checks,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap'];return d,paths

with gzip.open('results/E393/cases/cases.jsonl.gz','rt',encoding='utf8') as f:cases=[json.loads(s) for s in f]
positive=[];omissions=[];variants=[];wrong=[]
for c in cases:
    d,paths=audit(c['id']+'_positive',c['points'],templates);truth=[[k,p['span'][0],p['span'][1]] for k,p in zip(c['supplied_sequence'],c['placements'])];positive.append(dict(case=c['id'],supported_sequence=d['supported_sequence'],reason=d['reason'],status=d['status'],exact_renderings=d['exact_rendering_count'],correct=d['supported_sequence']==c['supplied_sequence'],wrong=d['supported_sequence'] is not None and d['supported_sequence']!=c['supplied_sequence'],source_layer_rendering_retained=truth in paths,retained_truth_rendering=truth));rotated={k:labels[(labels.index(k)+1)%23] for k in labels};seqs=sorted({tuple(rotated[k] for k,x,e in path) for path in paths});supported=list(seqs[0]) if d['status']=='COMPLETE' and len(seqs)==1 and seqs[0] else None;wrong.append(dict(case=c['id'],key_map=rotated,renamed_sequences=[list(s) for s in seqs],supported_sequence=supported,original_match=supported==c['supplied_sequence']))
    for removed in c['supplied_sequence']:
        dd,pp=audit(c['id']+'_omit_'+removed,c['points'],{k:v for k,v in templates.items() if k!=removed});omissions.append(dict(case=c['id'],removed_template=removed,status=dd['status'],reason=dd['reason'],supported_sequence=dd['supported_sequence'],refused=dd['refused']))
    removed=min(p for p in map(tuple,c['points']) if list(p) not in c['shared_pixels']);added=(0,max(y for x,y in c['points'])+1)
    for kind,pixel,points in [('delete_nonshared',removed,[p for p in c['points'] if tuple(p)!=removed]),('add_below',added,c['points']+[list(added)])]:
        dd,pp=audit(c['id']+'_'+kind,points,templates);variants.append(dict(case=c['id'],kind=kind,edited_pixel=list(pixel),points=points,status=dd['status'],reason=dd['reason'],supported_sequence=dd['supported_sequence'],refused=dd['refused']))
alias,pp=audit('alias_source_a',templates['a'],{k:templates['a'] for k in labels});blank,pp=audit('blank',[],templates);assert positive==load(R/'positive_controls.json') and omissions==load(R/'omission_controls.json') and variants==load(R/'pixel_variants.json') and wrong==load(R/'wrong_key_controls.json');s=load(R/'summary.json');assert s['correct']==sum(p['correct'] for p in positive) and s['wrong']==sum(p['wrong'] for p in positive) and s['refused']==sum(p['supported_sequence'] is None for p in positive) and s['full_control_graphs']==checks==347 and s['source_audit_binding']==sha('results/E393/v1/independent_validation.json')
pred=dict(L1='PASS',L2='PASS' if s['correct']>=reg['correct_gate'] and s['wrong']==0 else 'FAIL',L3='PASS' if all(p['source_layer_rendering_retained'] for p in positive) else 'FAIL',L4='PASS' if all(p['refused'] for p in omissions) else 'FAIL',L5='PASS' if all(p['refused'] for p in variants) else 'FAIL',L6='PASS' if alias['refused'] and blank['refused'] and not any(p['original_match'] for p in wrong) else 'FAIL');old=load(R/'predictions.json');assert all(old[k]==v for k,v in pred.items() if k!='L1');dump(R/'independent_validation.json',dict(status='pass',full_control_graphs=checks,states=totalstates,admissible_placements=totalplacements,all_renderings=totalrenderings,final_predictions=pred,no_production_decoder_import=True,independent_pointset_placements_transitions_counts_and_full_union_sequences=True,seconds=time.perf_counter()-start));print(dict(status='pass',predictions=pred,full_graphs=checks,seconds=time.perf_counter()-start))
