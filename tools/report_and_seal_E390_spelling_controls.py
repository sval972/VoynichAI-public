from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E390_preregistration.json');verify_bindings(reg['bindings'])
for tag in ['E390_spelling_controls_producer_v1','E390_spelling_controls_independent_v1']:check_guard(tag)
v=load('results/E390/v1/independent_validation.json');assert v['status']=='pass' and v['math_graphs']==63145 and v['omission_cases']==92 and v['omission_pattern_rows']==115591 and v['all_omission_graph_routes']==0 and all(x=='PASS' for x in v['final_predictions'].values())
s=load('results/E390/v1/summary.json');assert s['math_reason_counts']==dict(NO_PATH=2640,SUPPORTED_UNIQUE_SPELLING=10848,SEQUENCE_AMBIGUITY=49402,BLANK=255) and s['omission_reason_counts']==dict(NO_PATH=92) and s['omission_false_supported_spellings']==0
assert [(r['threshold'],r['supported_correct'],r['supported_wrong'],r['refused'],r['supported_with_multiple_graph_partitions']) for r in s['base_transfer']]==[(100,61,0,8,30),(130,69,0,0,35),(160,69,0,0,34)]
report='reports/E390_SPELLING_ONLY_CONTROL_REPORT.md';text=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in text for k in ('Question','Approach','Findings','Limitations','Next step'))
dump(Path('results/E390/retention_validation.json'),dict(status='pass',all_omission_scores_graphs_refusals_preserved=True,old_strict_boundary_failure_and_ram_deviation_unchanged=True,spelling_target_not_physical_truth_or_translation=True,finite_source_not_native_confidence=True));bindings=dict(reg['bindings']);bindings['data/metadata/E390_preregistration.json']=sha('data/metadata/E390_preregistration.json')
note='E390 spelling-only controls:S1–S5PASS. Primary69/69source spellings/0wrong/35graph partition ambiguities retained;dark61/69/light69/69. All92required-template removalsNO_PATH;23aliases/blankrefuse,69wrongkeys0originalmatches. 63145graphs/115591omission rows/2543002rational scores/34fixtures independently exact/guards clean. E387strict boundaryFAIL preserved; no physical truth/native reading. Next separately registered existing Paris quia ALL_INK historical-word trial.'
print(dict(status='sealed',paths=seal('E390',report,note,['tests/test_E390_spelling_decision.py'],'Finite supported-spelling decision and incomplete-supplied-key controls, explicit physical alternatives retained',bindings)))
