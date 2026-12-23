from pathlib import Path
import sys,time,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E387_interval_reader import Evaluator
from tools.E386_sequence_graph import solve
reg=load('data/metadata/E387_preregistration.json');verify_bindings(reg['bindings']);freeze=load('data/metadata/E387_case_freeze.json');verify_bindings(freeze['bindings']);check_guard('E387_printed_sequences_constructor_v1');start=time.perf_counter()
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(s) for s in ['tests.test_E374_template_shapes','tests.test_E386_sequence_graph','tests.test_E387_interval_reader']]);res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==36
R=Path('results/E387/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=36,failures=0,errors=0))
templates={k:frozenset(v) for k,v in load('results/E385/v1/normalized_representations.json')['32']['130'].items()};labels=list(templates);e=Evaluator(templates,32);stats=[];wrong=[]
with gzip.open('results/E387/cases/positive_cases.jsonl.gz','rt',encoding='utf8') as inp,gzip.open(R/'all_positive_interval_graphs.jsonl.gz','wt',encoding='utf8',newline='\n') as out:
    for index,line in enumerate(inp):
        case=json.loads(line);read=e.read(case['points'],reg['route_cap']);graph=read['graph'];truth=all([p['span'][0],p['span'][1],label] in graph['ordered_edges'] for p,label in zip(case['placements'],case['supplied_sequence']))
        c=dict(id=case['id'],threshold=case['threshold'],family=case['family'],read=read,true_partition_in_graph=truth,accepted_correct=graph['accepted_sequence']==case['supplied_sequence'],accepted_wrong=graph['accepted_sequence'] is not None and graph['accepted_sequence']!=case['supplied_sequence']);out.write(json.dumps(c,separators=(',',':'))+'\n');stats.append({k:v for k,v in c.items() if k!='read'}|dict(reason=graph['reason'],exact_route_count=graph['exact_route_count'],intervals=len(read['intervals'])))
        if case['threshold']==130:
            rotated={k:labels[(labels.index(k)+1)%23] for k in labels};edges=[(a,b,rotated[k] if k is not None else None) for a,b,k in graph['ordered_edges']];g=solve(read['size'][0],edges,reg['route_cap']);wrong.append(dict(id=case['id'],key_map=rotated,graph=g,accepted_original_correct=g['accepted_sequence']==case['supplied_sequence']))
        dump(R/'checkpoint.json',dict(cases=index+1,unique_patterns=len(e.patterns),seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
with gzip.open(R/'base_normalized_patterns.jsonl.gz','wt',encoding='utf8',newline='\n') as f:
    for p in e.patterns:f.write(json.dumps(p,separators=(',',':'))+'\n')
dump(R/'all_positive_summary_records.json',stats);dump(R/'wrong_key_controls.json',wrong)
aliases=[]
with gzip.open('results/E387/cases/positive_cases.jsonl.gz','rt',encoding='utf8') as f:singles={c['supplied_sequence'][0]:c for line in f if (c:=json.loads(line))['threshold']==130 and c['family']=='single'}
for label in labels:
    aliased=dict(templates);aliased['ALIAS_'+label]=templates[label];ae=Evaluator(aliased,32);r=ae.read(singles[label]['points'],reg['route_cap']);aliases.append(dict(label=label,read=r,patterns=ae.patterns,refused=r['graph']['refused']));dump(R/'alias_checkpoint.json',dict(letters=len(aliases),seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
dump(R/'alias_controls.json',aliases);blank=e.read([],reg['route_cap']);dump(R/'blank_control.json',blank)
summary=[]
for t in reg['thresholds']:
    ss=[s for s in stats if s['threshold']==t];reasons={k:sum(s['reason']==k for s in ss) for k in sorted({s['reason'] for s in ss})};summary.append(dict(threshold=t,cases=len(ss),true_partition_in_graph=sum(s['true_partition_in_graph'] for s in ss),accepted_correct=sum(s['accepted_correct'] for s in ss),accepted_wrong=sum(s['accepted_wrong'] for s in ss),refused=sum(s['reason']!='UNIQUE_ROUTE' for s in ss),reason_counts=reasons,intervals=sum(s['intervals'] for s in ss)))
primary=next(s for s in summary if s['threshold']==130);pred=dict(R1='PENDING_INDEPENDENT',R2='PASS' if primary['true_partition_in_graph']==69 else 'FAIL',R3='PASS' if primary['accepted_correct']>=63 and primary['accepted_wrong']==0 else 'FAIL',R4='PASS' if blank['graph']['refused'] and all(a['refused'] for a in aliases) else 'FAIL',R5='PASS' if not any(w['accepted_original_correct'] for w in wrong) else 'FAIL')
dump(R/'summary.json',dict(transfer=summary,normalized_patterns=len(e.patterns),alias_cases=len(aliases),wrong_key_cases=len(wrong),cache=str(e.evaluate.cache_info()),seconds=time.perf_counter()-start));dump(R/'predictions.json',pred)
assert time.perf_counter()-start<reg['seconds_cap'] and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(predictions=pred,transfer=summary,seconds=time.perf_counter()-start))
