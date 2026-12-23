from pathlib import Path
import sys,time,json,gzip,gc
from functools import lru_cache
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E387_independent_interval_oracle import canon,normalized_bits,score_record,graph_oracle
reg=load('data/metadata/E393_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E393_case_freeze.json')['bindings']);check_guard('E393_shared_ink_producer_v1');start=time.perf_counter();R=Path('results/E393/v1');assert load(R/'fixtures.json')==dict(tests=42,errors=0,failures=0)
source=load('results/E385/v1/source_pixel_ledgers.json')['130'];sw,sh=source['band_size'];entries=source['entries'];labels=[e['label'] for e in entries];templates={k:sum(1<<v for v in vals) for k,vals in load('results/E385/v1/normalized_representations.json')['32']['130'].items()}
def spelling(g):
    words=sorted({tuple(g['ordered_edges'][j][2] for j in path if g['ordered_edges'][j][2] is not None) for path in g['retained_routes']});complete=g['status']=='COMPLETE';reason='CENSORED' if not complete else 'NO_PATH' if not g['retained_routes'] else 'SEQUENCE_AMBIGUITY' if len(words)>1 else 'BLANK' if not words[0] else 'SUPPORTED_UNIQUE_SPELLING';accept=reason=='SUPPORTED_UNIQUE_SPELLING'
    return dict(supported_sequence=list(words[0]) if accept else None,refused=not accept,reason=reason,graph_partition_unique=complete and g['exact_route_count']==1,exact_graph_routes=g['exact_route_count'],not_physical_truth_or_translation=True)
def independent_read(points,key,actual=None,patterns=None):
    pts,origin,size=canon(points);w,h=size;occupied={x for x,y in pts};edges=[];intervals=[];cache=lru_cache(maxsize=4096)(normalized_bits);ids={};records=[]
    if patterns is not None:
        assert [p['id'] for p in patterns]==list(range(len(patterns))) and len({p['bits_hex'] for p in patterns})==len(patterns)
        for p in patterns:assert p==score_record(int(p['bits_hex'],16),key,p['id'])
    for a in range(w):
        if a not in occupied:edges.append([a,a+1,None]);continue
        for b in range(a+1,w+1):
            if b-1 not in occupied:continue
            part=tuple((x-a,y) for x,y in pts if a<=x<b);bits=cache(part)
            if bits not in ids:
                sid=len(ids);ids[bits]=sid
                if patterns is None:records.append(score_record(bits,key,sid))
                else:assert patterns[sid]['bits_hex']==hex(bits)
            sid=ids[bits];intervals.append([a,b,sid]);label=(records if patterns is None else patterns)[sid]['decision']['accepted_label']
            if label is not None:edges.append([a,b,label])
    if patterns is not None:assert len(ids)==len(patterns)
    read=dict(origin=origin,size=size,intervals=intervals,graph=graph_oracle(w,edges,reg['route_cap']));cache.cache_clear()
    if actual is not None:assert read==actual
    return read

with gzip.open('results/E393/cases/cases.jsonl.gz','rt',encoding='utf8') as f:cases=[json.loads(s) for s in f]
assert len(cases)==69;summ=[];wrong=[];total_intervals=0;total_patterns=0;splitchecks=[]
for ci,c in enumerate(cases):
    i=ci//3;overlap=reg['overlaps'][ci%3];chosen=[entries[i],entries[(i+1)%23]];layers=[];places=[];refs=[]
    for part,e in enumerate(chosen):
        src={(p%sw,p//sw) for p in e['pixels']};assert len(src)==len(e['pixels']);ox=min(x for x,y in src);oy=min(y for x,y in src);width=max(x for x,y in src)-ox+1;height=max(y for x,y in src)-oy+1;offset=0 if part==0 else places[0]['size'][0]-overlap;layer={(x-ox+offset,y-oy) for x,y in src};layers.append(layer);places.append(dict(source_origin=[ox,oy],size=[width,height],offset=[offset,0],span=[offset,offset+width]));refs.append(dict(label=e['label'],pixels=e['pixels'],component_indices=[comp['source_list_index'] for comp in e['components']]))
    union=layers[0]|layers[1];shared=layers[0]&layers[1];w=max(x for x,y in union)+1;splits=[s for s in range(w+1) if {p for p in union if p[0]<s}==layers[0] and {p for p in union if p[0]>=s}==layers[1]];obstruction=dict(required_split_lower_bound=max(x for x,y in layers[0])+1,required_split_upper_bound=min(x for x,y in layers[1]),exclusive_column_split_possible=bool(splits),exclusive_pixel_ownership_possible=all(sum(p in layer for layer in layers)==1 for p in union))
    expected=dict(points=[list(p) for p in sorted(union)],layers=[[list(p) for p in sorted(s)] for s in layers],placements=places,shared_pixels=[list(p) for p in sorted(shared)],overlap_columns=overlap,id=f'overlap{overlap}_{chosen[0]["label"]}',supplied_sequence=[e['label'] for e in chosen],source_refs=refs,obstruction=obstruction);assert c==expected;splitchecks.append(dict(case=c['id'],all_split_candidates=w+1,reproducing_splits=splits,shared_pixels=len(shared),both_layers_preserved=True))
    stored=load(R/(c['id']+'_read.json'))
    with gzip.open(R/(c['id']+'_patterns.jsonl.gz'),'rt',encoding='utf8') as f:patterns=[json.loads(s) for s in f]
    read=independent_read(c['points'],templates,stored['read'],patterns);d=spelling(read['graph']);assert stored['decision']==d;rotated={k:labels[(labels.index(k)+1)%23] for k in labels};g=graph_oracle(read['size'][0],[(a,b,rotated[k] if k is not None else None) for a,b,k in read['graph']['ordered_edges']],reg['route_cap']);wd=spelling(g);wrong.append(dict(case=c['id'],graph=g,decision=wd,supplied_original_match=wd['supported_sequence']==c['supplied_sequence']))
    summ.append(dict(case=c['id'],overlap=overlap,true_shared_pixels=len(shared),exclusive_column_split_possible=bool(splits),exclusive_pixel_ownership_possible=not bool(shared),patterns=len(patterns),intervals=len(read['intervals']),graph_routes=read['graph']['exact_route_count'],graph_status=read['graph']['status'],decision=d,correct_supported=d['supported_sequence']==c['supplied_sequence'],wrong_supported=d['supported_sequence'] is not None and d['supported_sequence']!=c['supplied_sequence']));total_intervals+=len(read['intervals']);total_patterns+=len(patterns);dump(R/'independent_checkpoint.json',dict(cases=len(summ),all_intervals=total_intervals,seconds=time.perf_counter()-start));del patterns;gc.collect();assert time.perf_counter()-start<reg['seconds_cap']
alias=independent_read(cases[0]['points'],{k:templates[labels[0]] for k in labels});blank=independent_read([],templates);controls=dict(alias=dict(read=alias,decision=spelling(alias['graph'])),blank=dict(read=blank,decision=spelling(blank['graph'])));assert load(R/'alias_blank_controls.json')==controls and load(R/'wrong_key_controls.json')==wrong
s=load(R/'summary.json');assert s['cases']==summ and s['correct']==sum(x['correct_supported'] for x in summ) and s['wrong']==sum(x['wrong_supported'] for x in summ) and s['refused']==sum(x['decision']['refused'] for x in summ)
pred=dict(O1='PASS',O2='PASS' if not any(x['exclusive_column_split_possible'] for x in summ) else 'FAIL',O3='PASS' if s['correct']>=reg['correct_spelling_gate'] and s['wrong']==0 else 'FAIL',O4='PASS' if not any(w['supplied_original_match'] for w in wrong) and controls['alias']['decision']['refused'] and controls['blank']['decision']['refused'] else 'FAIL');old=load(R/'predictions.json');assert all(old[k]==v for k,v in pred.items() if k!='O1');dump(R/'all_split_checks.json',splitchecks);dump(R/'independent_validation.json',dict(status='pass',cases=69,all_candidate_intervals=total_intervals,all_patterns=total_patterns,all_score_entries=total_patterns*23,all_column_splits_checked=sum(x['all_split_candidates'] for x in splitchecks),final_predictions=pred,no_production_source_adapter_overlap_helper_reader_scorer_graph_or_spelling_import=True,seconds=time.perf_counter()-start));assert sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(status='pass',predictions=pred,seconds=time.perf_counter()-start))
