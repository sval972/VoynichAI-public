from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import sys,math,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E540_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E540_scoring_input_binding_v1.json')['bindings']);verify_bindings(load('data/metadata/E540_output_binding_v1.json')['bindings']);o=Path('results/E540/v1');model=load('results/E522/v1/frozen_fitted_model.json');alphabet=sorted(set(''.join(r['scoring_text'] for r in load('results/E520/v1/external_scoring_segments.json'))));assert model['alphabet']==alphabet;codes={c:i for i,c in enumerate(alphabet)};end=len(codes);unknown=end+1;V=end+2;counts=defaultdict(Counter)
for row in load('results/E520/v1/external_scoring_segments.json'):
    events=[codes[c] for c in row['scoring_text']]+[end];padded=[-1]*5+events
    for i,event in enumerate(events):
        for width in range(6):counts[tuple(padded[5+i-width:5+i])][event]+=1
assert model['rows']==[dict(context=list(k),counts=[[v,n] for v,n in sorted(row.items())]) for k,row in sorted(counts.items())] and model['alpha']==.5 and model['tau']==5
@lru_cache(maxsize=200000)
def probability(context,event):
    result=(counts[()].get(event,0)+.5)/(sum(counts[()].values())+.5*V)
    for width in range(1,len(context)+1):
        row=counts.get(context[-width:],{});result=(row.get(event,0)+5*result)/(sum(row.values())+5)
    return result
source=load('results/E498/v1/case_0.json')['input'];spans=load('results/E520/v1/legacy_scoring_segments.json');keys=load('results/E537/v1/ORACLE_PLUS_100_HASH_00_decoded_raw_keys.json');bridge=load(o/'audit_key_reading_bridge.json');worker=load(o/'frozen_scoring_inputs.json');assert sorted(r['key'] for r in bridge)==keys and len(bridge)==16
for row,w in zip(bridge,worker):
    assert row['identity']==hashlib.sha256(json.dumps(row['key'],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()==w['identity'];mapping=dict(row['key']);words=[''.join(mapping[u] for u in q) for q in source['encoded']];assert row['words']==words and row['key_CP_cost']==sum(len(v) for v in mapping.values())
    expected=[dict(line_index=s['line_index'],source_word_indices=s['source_word_indices'],text=' '.join(words[i] for i in s['source_word_indices'])) for s in spans];assert row['segments']==expected and w['segments']==[dict(line_index=s['line_index'],text=s['text']) for s in expected] and row['scored_events']==sum(len(s['text'])+1 for s in expected)
saved=load(o/'all_scores.json');assert len(saved)==48;by={};checked=0
for row in worker:
    for order in [0,2,5]:
        score=next(r for r in saved if r['identity']==row['identity'] and r['order']==order);total=[];nevents=0;nunknown=0;assert len(score['segment_scores'])==52
        for segment,record in zip(row['segments'],score['segment_scores']):
            text=segment['text'];events=[codes.get(c,unknown) for c in text]+[end];padded=[-1]*order+events;value=math.fsum(math.log(probability(tuple(padded[i:i+order]),event)) for i,event in enumerate(events));r=record['result'];assert record['line_index']==segment['line_index'] and r['events']==len(events) and r['codepoints']==len(text) and math.isclose(r['log_probability'],value,rel_tol=1e-12,abs_tol=1e-7) and r['unknown_occurrences']==sum(c==unknown for c in events);total.append(value);nevents+=len(events);nunknown+=sum(c==unknown for c in events);checked+=1
        assert math.isclose(score['total_log_probability'],math.fsum(total),rel_tol=1e-12,abs_tol=1e-7) and math.isclose(score['mean_log_probability'],math.fsum(total)/nevents,abs_tol=1e-9) and score['total_events']==nevents and score['unknown']==nunknown;by[row['identity'],order]=score
summary=load(o/'summary.json');actual=next(r['identity'] for r in bridge if r['key']==source['actual_observed_key']);assert summary['actual_identity']==actual
for rank,equal,missing in zip(load(o/'rankings.json'),load(o/'equal_length_controls.json'),load(o/'missing_answer_controls.json')):
    order,field=rank['order'],rank['field'];correct=by[actual,order];wrong=[by[r['identity'],order] for r in bridge if r['identity']!=actual];best=max(r[field] for r in wrong);same=[r for r in wrong if r['total_events']==correct['total_events']]
    assert rank['actual_rank']==1+sum(r[field]>correct[field]+1e-8 for r in wrong) and rank['actual_strictly_best']==(correct[field]>best+1e-8) and math.isclose(rank['actual_minus_best_wrong'],correct[field]-best,abs_tol=1e-7)
    winners=[r['identity'] for r in wrong if abs(r[field]-best)<=1e-8];assert rank['best_wrong']==missing['raw_winners']==winners and not missing['actual_present'] and not missing['calibrated_abstention'];assert equal['competitors']==len(same) and equal['status']==('NOT_TESTABLE_NO_EQUAL_LENGTH_COMPETITOR' if not same else 'PASS' if all(correct[field]>r[field]+1e-8 for r in same) else 'FAIL')
    prior=next(r for r in load('results/E522/v1/all_scores.json') if r['identity']=='ORACLE_TRUTH' and r['order']==order);assert math.isclose(correct[field],prior[field],abs_tol=1e-8)
lengths={r['identity']:r['scored_events'] for r in bridge};best=min(lengths.values());assert summary['length_best_identities']==[i for i,n in lengths.items() if n==best]
for row in load(o/'length_and_context_gain_ledger.json'):assert math.isclose(row['context_gain'],by[row['identity'],5]['total_log_probability']-by[row['identity'],0]['total_log_probability'],abs_tol=1e-8)
assert summary['P1']==('SUPPORTED' if all(r['actual_strictly_best'] for r in summary['rankings'] if r['order']==5) else 'FAIL_ACTUAL_NOT_BEST_BOTH_ORDER5')
dump(o/'independent_frozen_prior_audit.json',dict(status='pass',model_rows=len(model['rows']),candidate_keys=16,aggregate_scores=48,segment_scores=checked,all_readings_ranks_controls_and_parity_checked=True,independent_suffix_arithmetic=True,prior_refitted=False,no_native_or_new_protected_data=True))
