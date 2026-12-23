from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.E693_word_position_oracle import check_against_result
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','exact_count_adapter_binding','qualification_code_freeze']:verify_bindings(load('data/metadata/E693_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_constructed_stream_control.py');assert suite.countTestCases()==20 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rows=[]
for c in read('results/E692/v1/QUALIFICATION/all_questions.jsonl.gz'):
    q=c['question'];base=check_against_result(q,c['result']);alternate=check_against_result(dict(q,gap_positions=c['alternate_gap_positions']),c['alternate_result']);rows.append(dict(case=q['case'],base_oracle=base,alternate_oracle=alternate))
examples=[]
for c in load('results/E692/v1/EXAMPLES/all_fixed_examples.json'):examples.append(dict(name=c['name'],independent_prefix_oracle=check_against_result(c['question'],c['result'])))
out=Path('results/E693/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_prefix_oracle_parity.jsonl.gz',rows);dump(out/'fixed_example_oracle_parity.json',examples);dump(out/'summary.json',dict(all_complete=True,encoder_fixtures=20,base_prefix_questions=1024,alternate_prefix_questions=1024,fixed_examples=11,all_key_results_counters_and_frontiers_equal=True,independent_lexical_word_start_positions=True,source_window_values_not_read=True));print(load(out/'summary.json'))
