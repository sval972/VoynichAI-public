from pathlib import Path
import sys,time,json,gzip,unittest
from fractions import Fraction as F
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E374_template_shapes import decide
from tools.E386_sequence_graph import solve
from tools.E390_spelling_decision import decide_spelling
reg=load('data/metadata/E390_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(s) for s in ['tests.test_E374_template_shapes','tests.test_E386_sequence_graph','tests.test_E390_spelling_decision']]);res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==34
R=Path('results/E390/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=34,failures=0,errors=0));math_counts={}
with Path('results/E386/v1/all_cases.jsonl').open(encoding='utf8') as inp,(R/'all_math_decisions.jsonl').open('w',encoding='utf8') as out:
    for i,line in enumerate(inp):
        c=json.loads(line);d=decide_spelling(c['result']);out.write(json.dumps(dict(index=i,decision=d),separators=(',',':'))+'\n');math_counts[d['reason']]=math_counts.get(d['reason'],0)+1
assert i+1==63145
def records(p):
    with gzip.open(p,'rt',encoding='utf8') as f:return [json.loads(s) for s in f]
cases=records('results/E387/cases/positive_cases.jsonl.gz');reads=records('results/E387/v1/all_positive_interval_graphs.jsonl.gz');by_id={c['id']:c for c in cases};read_by={r['id']:r for r in reads};positive=[]
for c,r in zip(cases,reads,strict=True):
    assert c['id']==r['id'];d=decide_spelling(r['read']['graph']);positive.append(dict(id=c['id'],threshold=c['threshold'],decision=d,source_correct=d['supported_sequence']==c['supplied_sequence'],source_wrong=d['supported_sequence'] is not None and d['supported_sequence']!=c['supplied_sequence']))
dump(R/'all_base_spelling_decisions.json',positive);aliases=[dict(label=a['label'],decision=decide_spelling(a['read']['graph'])) for a in load('results/E387/v1/alias_controls.json')];blank=decide_spelling(load('results/E387/v1/blank_control.json')['graph']);wrong=[dict(id=c['id'],decision=decide_spelling(c['graph']),source_correct=decide_spelling(c['graph'])['supported_sequence']==by_id[c['id']]['supplied_sequence']) for c in load('results/E387/v1/wrong_key_controls.json')];dump(R/'alias_decisions.json',aliases);dump(R/'blank_decision.json',blank);dump(R/'wrong_key_decisions.json',wrong)
omissions=load('data/metadata/E390_omission_case_freeze.json')['cases'];needed={sid for c in omissions for a,b,sid in read_by[c['source_case_id']]['read']['intervals']};base={}
with gzip.open('results/E387/v1/base_normalized_patterns.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        p=json.loads(line)
        if p['id'] in needed:base[p['id']]=p['scores']
assert set(base)==needed;completed={};pattern_rows=0
with gzip.open(R/'all_omission_pattern_decisions.jsonl.gz','wt',encoding='utf8',newline='\n') as pp,gzip.open(R/'all_omission_graphs.jsonl.gz','wt',encoding='utf8',newline='\n') as gg:
    for removed in sorted({c['removed_template'] for c in omissions}):
        batch=[c for c in omissions if c['removed_template']==removed];pattern_ids=sorted({sid for c in batch for a,b,sid in read_by[c['source_case_id']]['read']['intervals']});rescored={}
        for sid in pattern_ids:
            assert removed in base[sid];pairs={k:v for k,v in base[sid].items() if k!=removed};d=decide({k:F(*v) for k,v in pairs.items()},True);rescored[sid]=d;pp.write(json.dumps(dict(removed_template=removed,source_pattern_id=sid,remaining_scores=pairs,decision=d),separators=(',',':'))+'\n');pattern_rows+=1
        for case in batch:
            read=read_by[case['source_case_id']]['read'];edges=[tuple(e) for e in read['graph']['ordered_edges'] if e[2] is None]
            for a,b,sid in read['intervals']:
                label=rescored[sid]['accepted_label']
                if label is not None:edges.append((a,b,label))
            graph=solve(read['size'][0],edges,reg['route_cap']);d=decide_spelling(graph);assert removed not in {e[2] for e in graph['ordered_edges']};rec=dict(**case,graph=graph,decision=d,source_correct=d['supported_sequence']==case['supplied_sequence'],false_supported_spelling=d['supported_sequence'] is not None and d['supported_sequence']!=case['supplied_sequence']);gg.write(json.dumps(rec,separators=(',',':'))+'\n');completed[case['id']]={k:v for k,v in rec.items() if k!='graph'}|dict(exact_graph_routes=graph['exact_route_count'],status=graph['status']);dump(R/'checkpoint.json',dict(omission_cases=len(completed),pattern_rows=pattern_rows,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
        del rescored
ordered=[completed[c['id']] for c in omissions];assert len(ordered)==92;dump(R/'all_omission_summary_records.json',ordered);summary=[]
for t in [100,130,160]:
    ss=[r for r in positive if r['threshold']==t];summary.append(dict(threshold=t,cases=len(ss),supported_correct=sum(r['source_correct'] for r in ss),supported_wrong=sum(r['source_wrong'] for r in ss),refused=sum(r['decision']['refused'] for r in ss),supported_with_multiple_graph_partitions=sum(not r['decision']['refused'] and not r['decision']['graph_partition_unique'] for r in ss)))
primary=next(s for s in summary if s['threshold']==130);pred=dict(S1='PENDING_INDEPENDENT',S2='PASS' if primary['supported_correct']==69 and primary['supported_wrong']==0 and primary['supported_with_multiple_graph_partitions']==35 else 'FAIL',S3='PASS' if blank['refused'] and all(a['decision']['refused'] for a in aliases) else 'FAIL',S4='PASS' if not any(r['source_correct'] for r in wrong) else 'FAIL',S5='PASS' if all(r['decision']['refused'] for r in ordered) else 'FAIL');reason_counts={k:sum(r['decision']['reason']==k for r in ordered) for k in sorted({r['decision']['reason'] for r in ordered})}
dump(R/'summary.json',dict(math_graphs=63145,math_reason_counts=math_counts,base_transfer=summary,omission_cases=92,omission_pattern_rows=pattern_rows,omission_reason_counts=reason_counts,omission_false_supported_spellings=sum(r['false_supported_spelling'] for r in ordered),alias_cases=23,wrong_key_cases=69,seconds=time.perf_counter()-start));dump(R/'predictions.json',pred);assert time.perf_counter()-start<reg['seconds_cap'] and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(predictions=pred,base_transfer=summary,omission_reason_counts=reason_counts,seconds=time.perf_counter()-start))
