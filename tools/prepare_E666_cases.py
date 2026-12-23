from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.oracle_lexical_information import lexical_information,make_information_case
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E666_'+n+'.json')['bindings'])
out=Path('results/E666/v1/INPUT');out.mkdir(parents=True,exist_ok=False)
tr=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_oracle_lexical_information.py'));assert tr.wasSuccessful()
answers=read('results/E662/v1/CONTROLS/TRUTH_ONLY/probe_answers.jsonl.gz');words={cid:{r['source_sequence_index']:r['word'] for r in answers if r['control_id']==cid} for cid in ['C1','C2','C4']}
bases=[c for c in load('results/E664/v1/INPUT/cases_without_answers.json') if c['resource']=='DESIGN_ONLY'];cases=[];oracles=[];links=[]
for base in bases:
    info=lexical_information(read(base['learning_path']),words[base['control_id']],load(base['dictionary_path']))
    oracles.append(dict(base_case_id=base['case_id'],control_id=base['control_id'],information=info))
    for arm in ['COUNT_ONLY','MEMBERSHIP_ORACLE']:cases.append(make_information_case(base,arm,info))
    links.append(dict(base_case_id=base['case_id'],frozen_strict_result_path=f"results/E664/v1/EXTENSION/cases/{base['case_id']}.json",linked_not_rerun=True))
dump(out/'cases_without_paired_labels.json',cases);dump(out/'oracle_information_AUDIT_ONLY.json',oracles);dump(out/'linked_strict_references.json',links)
dump(out/'summary.json',dict(all_complete=True,fixtures=tr.testsRun,new_cases=len(cases),linked_strict_references=len(links),explicit_source_answer_oracle_metadata=True,teacher_binding_values_not_read=True,no_native_or_hidden_holdout=True))
print(dict(cases=len(cases),oracle_budgets=[(x['base_case_id'],x['information']['missing_type_budget']) for x in oracles]))

