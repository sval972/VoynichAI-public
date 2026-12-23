from pathlib import Path
import sys,time,json,gzip,hashlib
from functools import lru_cache
from fractions import Fraction as F
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E387_independent_interval_oracle import canon,normalized_bits,score_record,graph_oracle
reg=load('data/metadata/E391_preregistration.json');verify_bindings(reg['bindings']);check_guard('E391_Paris_spelling_producer_v1');start=time.perf_counter();R=Path('results/E391/v1');assert load(R/'fixtures.json')==dict(tests=34,failures=0,errors=0)
templates={k:sum(1<<b for b in v) for k,v in load('results/E385/v1/normalized_representations.json')['32']['130'].items()};labels=list(templates)
with Image.open(reg['source']) as image:
    actual_size=list(image.size)
    with image.crop(reg['source_box']).convert('RGB') as crop:
        gray=[]
        for r,g,b in crop.getdata():
            whole,remainder=divmod(299*r+587*g+114*b,1000);gray.append(whole+int(remainder>=500))
gray=bytes(gray);gray_sha=hashlib.sha256(gray).hexdigest();source_sha=sha(reg['source']);summary=[];wrong=[];total_intervals=0;total_patterns=0;mask_checks=[];all_patterns={}
def spelling(g):
    words=sorted({tuple(g['ordered_edges'][j][2] for j in path if g['ordered_edges'][j][2] is not None) for path in g['retained_routes']});complete=g['status']=='COMPLETE'
    reason='CENSORED' if not complete else 'NO_PATH' if not g['retained_routes'] else 'SEQUENCE_AMBIGUITY' if len(words)>1 else 'BLANK' if not words[0] else 'SUPPORTED_UNIQUE_SPELLING';accept=reason=='SUPPORTED_UNIQUE_SPELLING'
    return dict(supported_sequence=list(words[0]) if accept else None,refused=not accept,reason=reason,graph_partition_unique=complete and g['exact_route_count']==1,exact_graph_routes=g['exact_route_count'],not_physical_truth_or_translation=True)
for threshold in reg['thresholds']:
    mask=bytes(v<=threshold for v in gray);pixels=[i for i,v in enumerate(mask) if v];points=[(p%122,p//122) for p in pixels]
    for conn in [4,8]:
        old=load(f'results/E365/v1/word_t{threshold}_c{conn}.json');mode=next(m for m in old['mask_modes'] if m['kind']=='ALL_INK');assert old['word_box']==reg['source_box'] and old['word_size']==[122,54] and old['source_size']==actual_size and old['source_sha256']==source_sha and old['gray_sha256']==gray_sha and mode['foreground_pixels']==pixels and mode['mask_sha256']==hashlib.sha256(mask).hexdigest();component_pixels=[i for c in old['all_foreground_components'] for i in c['pixels']];assert sorted(component_pixels)==pixels and len(component_pixels)==len(set(component_pixels));mask_checks.append(dict(threshold=threshold,connectivity=conn,all_foreground_pixels=len(pixels),exact_original_mask=True))
    assert load(R/f'source_points_t{threshold}.json')==dict(source=reg['source'],source_sha256=source_sha,word_box=reg['source_box'],word_size=[122,54],mask_sha256=hashlib.sha256(mask).hexdigest(),foreground_pixels=pixels,points=[list(p) for p in points],all_small_noise_and_shared_strokes_retained=True)
    actual=load(R/f'interval_graph_t{threshold}.json');read=actual['read'];pts,origin,size=canon(points);assert read['origin']==origin and read['size']==size;w,h=size;patterns=[]
    with gzip.open(R/f'all_patterns_t{threshold}.jsonl.gz','rt',encoding='utf8') as f:
        for line in f:patterns.append(json.loads(line))
    assert [p['id'] for p in patterns]==list(range(len(patterns))) and len({p['bits_hex'] for p in patterns})==len(patterns)
    for p in patterns:assert p==score_record(int(p['bits_hex'],16),templates,p['id'])
    cached=lru_cache(maxsize=4096)(normalized_bits);occupied={x for x,y in pts};intervals=[];edges=[];used=set()
    for a in range(w):
        if a not in occupied:edges.append([a,a+1,None]);continue
        for b in range(a+1,w+1):
            if b-1 not in occupied:continue
            part=tuple((x-a,y) for x,y in pts if a<=x<b);ymin=min(y for x,y in part);part=tuple((x,y-ymin) for x,y in part);bits=cached(part);j=len(intervals);aa,bb,sid=read['intervals'][j];assert (aa,bb)==(a,b) and patterns[sid]['bits_hex']==hex(bits);intervals.append([a,b,sid]);used.add(sid);label=patterns[sid]['decision']['accepted_label']
            if label is not None:edges.append([a,b,label])
    assert read['intervals']==intervals and used==set(range(len(patterns)));graph=graph_oracle(w,edges,reg['route_cap']);d=spelling(graph);assert read['graph']==graph and actual==dict(threshold=threshold,read=read,decision=d,supplied_reference_match=d['supported_sequence']==reg['expected_sequence'],mismatching_supported_output=d['supported_sequence'] is not None and d['supported_sequence']!=reg['expected_sequence'])
    summary.append(dict(threshold=threshold,source_foreground_pixels=len(pixels),source_nonempty_size=size,intervals=len(intervals),patterns=len(patterns),graph_routes=graph['exact_route_count'],graph_status=graph['status'],decision=d,supplied_reference_match=d['supported_sequence']==reg['expected_sequence'],mismatching_supported_output=d['supported_sequence'] is not None and d['supported_sequence']!=reg['expected_sequence']));total_intervals+=len(intervals);total_patterns+=len(patterns)
    rotated={k:labels[(labels.index(k)+1)%23] for k in labels};wg=graph_oracle(w,[(a,b,rotated[k] if k is not None else None) for a,b,k in graph['ordered_edges']],reg['route_cap']);wd=spelling(wg);wrong.append(dict(threshold=threshold,key_map=rotated,graph=wg,decision=wd,supplied_original_match=wd['supported_sequence']==reg['expected_sequence']));all_patterns[threshold]=patterns;dump(R/'independent_checkpoint.json',dict(thresholds_checked=len(summary),intervals=total_intervals,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap'];cached.cache_clear()
assert wrong==load(R/'wrong_key_controls.json');primary=load(R/'interval_graph_t130.json')['read'];patterns=all_patterns[130];omissions=[];omission_rows=0
for removed in reg['removed_templates']:
    decisions=[]
    with gzip.open(R/f'omission_patterns_{removed}.jsonl.gz','rt',encoding='utf8') as f:
        for p in patterns:
            sid=p['id'];pairs={k:v for k,v in p['scores'].items() if k!=removed};ss={k:F(*v) for k,v in pairs.items()};values=sorted(ss.values(),reverse=True);best,second=values[:2];top=sorted(k for k,v in ss.items() if v==best);margin=best-second;accept=len(top)==1 and best>=F(4,5) and margin>=F(1,10);d=dict(top_labels=top,accepted_label=top[0] if accept else None,best=[best.numerator,best.denominator],second=[second.numerator,second.denominator],margin=[margin.numerator,margin.denominator],query_nonempty=True,refused=not accept);assert json.loads(next(f))==dict(source_pattern_id=sid,remaining_scores=pairs,decision=d);decisions.append(d);omission_rows+=1
        assert not f.read()
    edges=[e for e in primary['graph']['ordered_edges'] if e[2] is None]
    for a,b,sid in primary['intervals']:
        if decisions[sid]['accepted_label'] is not None:edges.append([a,b,decisions[sid]['accepted_label']])
    graph=graph_oracle(primary['size'][0],edges,reg['route_cap']);omissions.append(dict(removed_template=removed,graph=graph,decision=spelling(graph)));assert time.perf_counter()-start<reg['seconds_cap']
assert omissions==load(R/'omission_controls.json');bg=graph_oracle(0,[],reg['route_cap']);blank=dict(read=dict(origin=[0,0],size=[0,0],intervals=[],graph=bg),decision=spelling(bg));assert blank==load(R/'blank_control.json');s=load(R/'summary.json');assert s['thresholds']==summary and s['omissions']==len(omissions)==4
p=next(s for s in summary if s['threshold']==130);pred=dict(W1='PASS',W2='PASS' if p['supplied_reference_match'] else 'FAIL',W3='PASS' if all(s['supplied_reference_match'] and not s['mismatching_supported_output'] for s in summary) else 'FAIL',W4='PASS' if all(o['decision']['refused'] for o in omissions) and blank['decision']['refused'] else 'FAIL',W5='PASS' if not any(w['supplied_original_match'] for w in wrong) else 'FAIL');old=load(R/'predictions.json');assert old['W1']=='PENDING_INDEPENDENT' and all(old[k]==v for k,v in pred.items() if k!='W1');assert time.perf_counter()-start<reg['seconds_cap'];dump(R/'source_mask_checks.json',mask_checks);dump(R/'independent_validation.json',dict(status='pass',thresholds=len(summary),all_candidate_intervals=total_intervals,all_normalized_patterns=total_patterns,all_base_score_entries=total_patterns*23,all_omission_score_entries=omission_rows*22,source_mask_checks=len(mask_checks),omission_cases=4,wrong_key_cases=3,final_predictions=pred,independent_original_source_masks_and_grid_row_overlap=True,independent_scores_forward_graphs_and_emission_sets=True,no_production_reader_decider_graph_or_spelling_import=True,source_physical_truth_unestablished=True,seconds=time.perf_counter()-start));print(dict(status='pass',predictions=pred,seconds=time.perf_counter()-start))
