from pathlib import Path
import sys,time,json,gzip
from fractions import Fraction as F
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E387_independent_interval_oracle import graph_oracle
reg=load('data/metadata/E390_preregistration.json');verify_bindings(reg['bindings']);check_guard('E390_spelling_controls_producer_v1');start=time.perf_counter();R=Path('results/E390/v1');assert load(R/'fixtures.json')==dict(tests=34,failures=0,errors=0)
def spell(g):
    complete=g['status']=='COMPLETE';words=sorted({tuple(g['ordered_edges'][i][2] for i in p if g['ordered_edges'][i][2] is not None) for p in g['retained_routes']})
    if not complete:reason='CENSORED'
    elif not g['retained_routes']:reason='NO_PATH'
    elif len(words)>1:reason='SEQUENCE_AMBIGUITY'
    elif not words[0]:reason='BLANK'
    else:reason='SUPPORTED_UNIQUE_SPELLING'
    accepted=reason=='SUPPORTED_UNIQUE_SPELLING';return dict(supported_sequence=list(words[0]) if accepted else None,refused=not accepted,reason=reason,graph_partition_unique=complete and g['exact_route_count']==1,exact_graph_routes=g['exact_route_count'],not_physical_truth_or_translation=True)
math_counts={}
with Path('results/E386/v1/all_cases.jsonl').open(encoding='utf8') as inp,(R/'all_math_decisions.jsonl').open(encoding='utf8') as out:
    for i,line in enumerate(inp):
        source=json.loads(line);expected=spell(source['result']);assert json.loads(next(out))==dict(index=i,decision=expected);math_counts[expected['reason']]=math_counts.get(expected['reason'],0)+1
    assert i+1==63145 and not out.read()
def records(p):
    with gzip.open(p,'rt',encoding='utf8') as f:return [json.loads(s) for s in f]
cases=records('results/E387/cases/positive_cases.jsonl.gz');reads=records('results/E387/v1/all_positive_interval_graphs.jsonl.gz');by_id={c['id']:c for c in cases};read_by={r['id']:r for r in reads};positive=[]
for c,r in zip(cases,reads,strict=True):
    assert c['id']==r['id'];d=spell(r['read']['graph']);positive.append(dict(id=c['id'],threshold=c['threshold'],decision=d,source_correct=d['supported_sequence']==c['supplied_sequence'],source_wrong=d['supported_sequence'] is not None and d['supported_sequence']!=c['supplied_sequence']))
assert positive==load(R/'all_base_spelling_decisions.json');aliases=[dict(label=a['label'],decision=spell(a['read']['graph'])) for a in load('results/E387/v1/alias_controls.json')];blank=spell(load('results/E387/v1/blank_control.json')['graph']);wrong=[dict(id=c['id'],decision=spell(c['graph']),source_correct=spell(c['graph'])['supported_sequence']==by_id[c['id']]['supplied_sequence']) for c in load('results/E387/v1/wrong_key_controls.json')];assert aliases==load(R/'alias_decisions.json') and blank==load(R/'blank_decision.json') and wrong==load(R/'wrong_key_decisions.json')
omissions=load('data/metadata/E390_omission_case_freeze.json')['cases'];expected_omissions=[dict(id=c['id']+'_omit_'+label,source_case_id=c['id'],removed_template=label,supplied_sequence=c['supplied_sequence']) for c in cases if c['threshold']==130 for label in sorted(set(c['supplied_sequence']))];assert omissions==expected_omissions and len(omissions)==92;needed={sid for c in omissions for a,b,sid in read_by[c['source_case_id']]['read']['intervals']};base={}
with gzip.open('results/E387/v1/base_normalized_patterns.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        p=json.loads(line)
        if p['id'] in needed:base[p['id']]=p['scores']
assert set(base)==needed;completed={};pattern_rows=0;all_routes=0
with gzip.open(R/'all_omission_pattern_decisions.jsonl.gz','rt',encoding='utf8') as pp,gzip.open(R/'all_omission_graphs.jsonl.gz','rt',encoding='utf8') as gg:
    for removed in sorted({c['removed_template'] for c in omissions}):
        batch=[c for c in omissions if c['removed_template']==removed];pids=sorted({sid for c in batch for a,b,sid in read_by[c['source_case_id']]['read']['intervals']});local={}
        for sid in pids:
            pairs={k:v for k,v in base[sid].items() if k!=removed};ss={k:F(*v) for k,v in pairs.items()};vs=sorted(ss.values());best=vs[-1];second=vs[-2];top=sorted(k for k,v in ss.items() if v==best);margin=best-second;accept=len(top)==1 and best>=F(4,5) and margin>=F(1,10);d=dict(top_labels=top,accepted_label=top[0] if accept else None,best=[best.numerator,best.denominator],second=[second.numerator,second.denominator],margin=[margin.numerator,margin.denominator],query_nonempty=True,refused=not accept);assert json.loads(next(pp))==dict(removed_template=removed,source_pattern_id=sid,remaining_scores=pairs,decision=d);local[sid]=d;pattern_rows+=1
        for case in batch:
            read=read_by[case['source_case_id']]['read'];edges=[e for e in read['graph']['ordered_edges'] if e[2] is None]
            for a,b,sid in read['intervals']:
                if local[sid]['accepted_label'] is not None:edges.append([a,b,local[sid]['accepted_label']])
            g=graph_oracle(read['size'][0],edges,reg['route_cap']);d=spell(g);expected=dict(**case,graph=g,decision=d,source_correct=d['supported_sequence']==case['supplied_sequence'],false_supported_spelling=d['supported_sequence'] is not None and d['supported_sequence']!=case['supplied_sequence']);assert json.loads(next(gg))==expected;completed[case['id']]={k:v for k,v in expected.items() if k!='graph'}|dict(exact_graph_routes=g['exact_route_count'],status=g['status']);all_routes+=g['exact_route_count'];dump(R/'independent_checkpoint.json',dict(omission_cases=len(completed),pattern_rows=pattern_rows,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
    assert not pp.read() and not gg.read()
ordered=[completed[c['id']] for c in omissions];assert ordered==load(R/'all_omission_summary_records.json');summary=[]
for t in [100,130,160]:
    ss=[r for r in positive if r['threshold']==t];summary.append(dict(threshold=t,cases=len(ss),supported_correct=sum(r['source_correct'] for r in ss),supported_wrong=sum(r['source_wrong'] for r in ss),refused=sum(r['decision']['refused'] for r in ss),supported_with_multiple_graph_partitions=sum(not r['decision']['refused'] and not r['decision']['graph_partition_unique'] for r in ss)))
reason_counts={k:sum(r['decision']['reason']==k for r in ordered) for k in sorted({r['decision']['reason'] for r in ordered})};s=load(R/'summary.json');assert s['base_transfer']==summary and s['math_reason_counts']==math_counts and s['omission_pattern_rows']==pattern_rows and s['omission_reason_counts']==reason_counts and s['omission_false_supported_spellings']==sum(r['false_supported_spelling'] for r in ordered)
p=next(s for s in summary if s['threshold']==130);pred=dict(S1='PASS',S2='PASS' if p['supported_correct']==69 and p['supported_wrong']==0 and p['supported_with_multiple_graph_partitions']==35 else 'FAIL',S3='PASS' if blank['refused'] and all(a['decision']['refused'] for a in aliases) else 'FAIL',S4='PASS' if not any(r['source_correct'] for r in wrong) else 'FAIL',S5='PASS' if all(r['decision']['refused'] for r in ordered) else 'FAIL');old=load(R/'predictions.json');assert old['S1']=='PENDING_INDEPENDENT' and all(old[k]==v for k,v in pred.items() if k!='S1');assert time.perf_counter()-start<reg['seconds_cap'];dump(R/'independent_validation.json',dict(status='pass',math_graphs=63145,all_positive_decisions=len(positive),omission_cases=len(ordered),omission_pattern_rows=pattern_rows,all_omission_graph_routes=all_routes,alias_cases=len(aliases),wrong_key_cases=len(wrong),final_predictions=pred,independent_exact_key_omission_scores_and_forward_graphs=True,independent_route_emission_spelling_sets=True,no_production_decider_graph_or_spelling_import=True,seconds=time.perf_counter()-start));print(dict(status='pass',predictions=pred,seconds=time.perf_counter()-start))
