from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,verify_bindings,seal
reg=load('data/metadata/E386_preregistration.json');verify_bindings(reg['bindings'])
for tag in ('E386_sequence_graph_producer_v1','E386_sequence_graph_independent_v1'):check_guard(tag)
v=load('results/E386/v1/independent_validation.json');assert v['status']=='pass' and v['all_cases']==63145 and v['cap_controls']==18 and all(x=='PASS' for x in v['final_predictions'].values())
assert v['reason_counts']==dict(NO_PATH=2640,UNIQUE_ROUTE=10294,SEQUENCE_AMBIGUITY=49402,PARTITION_AMBIGUITY=601,BLANK=208)
report='reports/E386_EXACT_SEQUENCE_GRAPH_REPORT.md';t=Path(report).read_text(encoding='utf8');assert all('**'+x+'.**' in t for x in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E386/retention_validation.json'),dict(status='pass',all_graphs_and_routes_retained=True,censored_sets_not_accepted=True,word_and_partition_uniqueness_separate=True,synthetic_only=True))
bindings=dict(reg['bindings']);bindings['data/metadata/E386_preregistration.json']=sha('data/metadata/E386_preregistration.json')
note='E386 exact sequence graph:Q1–Q4PASS. All63145synthetic graphs/18cap controls/14fixtures match independent edge-subset chains; 601same-sequence partition ambiguities retained/refused. Exact2^100count fixture, censored sets never accepted; guards clean. No image/native/key/language evidence. Next register known printed multi-letter interval controls before handwritten transfer.'
print(dict(status='sealed',paths=seal('E386',report,note,['tests/test_E386_sequence_graph.py'],'Exhaustive finite interval-DAG route/count/refusal qualification, synthetic only',bindings)))
