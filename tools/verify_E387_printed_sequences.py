from pathlib import Path
import sys,time,gzip,json,itertools
from functools import lru_cache
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E387_independent_interval_oracle import canon,normalized_bits,score_record,graph_oracle
reg=load('data/metadata/E387_preregistration.json');verify_bindings(reg['bindings']);freeze=load('data/metadata/E387_case_freeze.json');verify_bindings(freeze['bindings'])
for tag in ['E387_printed_sequences_constructor_v1','E387_printed_sequences_producer_v1']:check_guard(tag)
start=time.perf_counter();R=Path('results/E387/v1');assert load(R/'fixtures.json')==dict(tests=36,failures=0,errors=0)
source=load('results/E385/v1/source_pixel_ledgers.json');norm=load('results/E385/v1/normalized_representations.json')['32']['130'];templates={k:sum(1<<b for b in v) for k,v in norm.items()};labels=list(templates)
with gzip.open(R/'base_normalized_patterns.jsonl.gz','rt',encoding='utf8') as f:patterns=[json.loads(line) for line in f]
assert [p['id'] for p in patterns]==list(range(len(patterns))) and len({p['bits_hex'] for p in patterns})==len(patterns)
for p in patterns:assert p==score_record(int(p['bits_hex'],16),templates,p['id'])
cached=lru_cache(maxsize=4096)(normalized_bits);stats=[];wrong=[];total_intervals=0;seen=set();expected_case_keys=[]
for t in reg['thresholds']:
    for i,k in enumerate(labels):
        for family,word,gap in [('single',[k],0),('repeat_gap4',[k,k],4),('next_gap0',[k,labels[(i+1)%23]],0)]:expected_case_keys.append((t,family,k,word,gap))
def inspect(points,read,ps,ts):
    global total_intervals
    pts,origin,size=canon(points);assert read['origin']==origin and read['size']==size;w,h=size;occupied={x for x,y in pts};expected=[];edges=[]
    for a in range(w):
        if a not in occupied:edges.append([a,a+1,None]);continue
        for b in range(a+1,w+1):
            if b-1 not in occupied:continue
            fragment=tuple((x-a,y) for x,y in pts if a<=x<b);ymin=min(y for x,y in fragment);fragment=tuple((x,y-ymin) for x,y in fragment);bits=cached(fragment)
            j=len(expected);assert j<len(read['intervals']);aa,bb,sid=read['intervals'][j];assert (aa,bb)==(a,b) and ps[sid]['bits_hex']==hex(bits);expected.append([a,b,sid]);total_intervals+=1
            if ts is templates:seen.add(sid)
            label=ps[sid]['decision']['accepted_label']
            if label is not None:edges.append([a,b,label])
    assert read['intervals']==expected
    graph=graph_oracle(w,edges,reg['route_cap']);assert read['graph']==graph;return graph
with gzip.open('results/E387/cases/positive_cases.jsonl.gz','rt',encoding='utf8') as cf,gzip.open(R/'all_positive_interval_graphs.jsonl.gz','rt',encoding='utf8') as rf:
    for index,(t,family,k,word,gap) in enumerate(expected_case_keys):
        case=json.loads(next(cf));actual=json.loads(next(rf));assert (case['threshold'],case['family'],case['supplied_sequence'],case['gap'])==(t,family,word,gap);ledger=source[str(t)];bw,bh=ledger['band_size'];entries={e['label']:e for e in ledger['entries']};points=[];places=[];refs=[];offset=0
        for pi,label in enumerate(word):
            ent=entries[label];raw=[(p%bw,p//bw) for p in ent['pixels']];local,origin,size=canon(raw);placed=[(x+offset,y) for x,y in local];points.extend(placed);places.append(dict(part_index=pi,span=[offset,offset+size[0]],source_origin=origin,source_size=size,points=[list(p) for p in placed]));refs.append(dict(label=label,threshold=t,pixels=ent['pixels'],component_indices=[c['source_list_index'] for c in ent['components']]));offset+=size[0]+gap
        assert case['points']==[list(p) for p in points] and case['placements']==places and case['source_refs']==refs and case['id']==f't{t}_{family}_{k}'
        graph=inspect(case['points'],actual['read'],patterns,templates);truth=all([p['span'][0],p['span'][1],label] in graph['ordered_edges'] for p,label in zip(places,word));base=dict(id=case['id'],threshold=t,family=family,true_partition_in_graph=truth,accepted_correct=graph['accepted_sequence']==word,accepted_wrong=graph['accepted_sequence'] is not None and graph['accepted_sequence']!=word)
        assert actual==base|dict(read=actual['read']);stats.append(base|dict(reason=graph['reason'],exact_route_count=graph['exact_route_count'],intervals=len(actual['read']['intervals'])))
        if t==130:
            rotated={k:labels[(labels.index(k)+1)%23] for k in labels};edges=[(a,b,rotated[label] if label is not None else None) for a,b,label in graph['ordered_edges']];g=graph_oracle(actual['read']['size'][0],edges,reg['route_cap']);wrong.append(dict(id=case['id'],key_map=rotated,graph=g,accepted_original_correct=g['accepted_sequence']==word))
        dump(R/'independent_checkpoint.json',dict(cases=index+1,intervals=total_intervals,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
    assert not cf.read() and not rf.read()
assert seen==set(range(len(patterns))) and stats==load(R/'all_positive_summary_records.json') and wrong==load(R/'wrong_key_controls.json')
aliases=load(R/'alias_controls.json');assert [a['label'] for a in aliases]==labels
with gzip.open('results/E387/cases/positive_cases.jsonl.gz','rt',encoding='utf8') as f:singles={c['supplied_sequence'][0]:c for line in f if (c:=json.loads(line))['threshold']==130 and c['family']=='single'}
for a in aliases:
    ts=dict(templates);ts['ALIAS_'+a['label']]=ts[a['label']]
    for p in a['patterns']:assert p==score_record(int(p['bits_hex'],16),ts,p['id'])
    g=inspect(singles[a['label']]['points'],a['read'],a['patterns'],ts);assert a['refused']==g['refused']
blank=load(R/'blank_control.json');assert blank==dict(origin=[0,0],size=[0,0],intervals=[],graph=graph_oracle(0,[],reg['route_cap']))
summary=[]
for t in reg['thresholds']:
    ss=[s for s in stats if s['threshold']==t];reasons={k:sum(s['reason']==k for s in ss) for k in sorted({s['reason'] for s in ss})};summary.append(dict(threshold=t,cases=len(ss),true_partition_in_graph=sum(s['true_partition_in_graph'] for s in ss),accepted_correct=sum(s['accepted_correct'] for s in ss),accepted_wrong=sum(s['accepted_wrong'] for s in ss),refused=sum(s['reason']!='UNIQUE_ROUTE' for s in ss),reason_counts=reasons,intervals=sum(s['intervals'] for s in ss)))
s=load(R/'summary.json');assert s['transfer']==summary and s['normalized_patterns']==len(patterns) and s['alias_cases']==len(aliases)==23 and s['wrong_key_cases']==len(wrong)==69
primary=next(s for s in summary if s['threshold']==130);pred=dict(R1='PASS',R2='PASS' if primary['true_partition_in_graph']==69 else 'FAIL',R3='PASS' if primary['accepted_correct']>=63 and primary['accepted_wrong']==0 else 'FAIL',R4='PASS' if blank['graph']['refused'] and all(a['refused'] for a in aliases) else 'FAIL',R5='PASS' if not any(w['accepted_original_correct'] for w in wrong) else 'FAIL');old=load(R/'predictions.json');assert old['R1']=='PENDING_INDEPENDENT' and all(old[k]==v for k,v in pred.items() if k!='R1')
assert time.perf_counter()-start<reg['seconds_cap'];dump(R/'independent_validation.json',dict(status='pass',positive_cases=len(stats),all_intervals_with_aliases=total_intervals,base_normalized_patterns=len(patterns),base_score_entries=len(patterns)*23,alias_cases=len(aliases),wrong_key_cases=len(wrong),final_predictions=pred,seconds=time.perf_counter()-start,independent_grid_cell_row_overlap=True,independent_forward_route_counts_heap_enumeration=True,no_production_image_or_graph_import=True));print(dict(status='pass',predictions=pred,seconds=time.perf_counter()-start))
