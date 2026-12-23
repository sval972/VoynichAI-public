from pathlib import Path
import sys,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E576_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E576_refusal_audit_binding.json')['bindings'])
guard=load('logs/storage_resume_2026_10_03/E576_ORACLE_QUALIFICATION_AND_INPUT_PREPARATION_guard.json');assert guard['worker_returncode']==1 and guard['stop_reason'] is None and not guard['storage_events']
out=Path('results/E576/v1');assert not (out/'solver_inputs.json').exists() and not (out/'summary.json').exists();source=load('results/E498/v1/case_0.json')['input']['actual_plaintext'];eligible=[];seen=set()
for index,word in enumerate(source):
    groups=[]
    for c in word:
        if unicodedata.category(c).startswith('M') and groups and not unicodedata.category(groups[-1][0]).startswith('M'):groups[-1]+=c
        else:groups.append(c)
    if word not in seen and len(groups)==2 and all(unicodedata.category(g[0]).startswith('L') for g in groups):seen.add(word);eligible.append(dict(index=index,literal_word=word,units=groups))
chosen=[eligible[0]];steps=[]
while True:
    known={g for row in chosen for g in row['units']};nextrow=next((row for row in eligible if row not in chosen and set(row['units'])&known),None)
    if nextrow is None:break
    chosen.append(nextrow);steps.append(nextrow['index'])
assert len(chosen)<4;assert 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');assert 'No connected four-word extension; no fallback' in Path('logs/storage_resume_2026_10_03/E576_ORACLE_QUALIFICATION_AND_INPUT_PREPARATION.log').read_text(encoding='utf8')
dump(out/'independent_refusal_audit.json',dict(status='verified_registered_selection_refusal',seed=eligible[0],reachable_wordtypes=chosen,reachable_count=len(chosen),eligible_type_count=len(eligible),P1=True,P2='NOT_EVALUATED_NO_INPUTS',P3='NOT_EVALUATED_NO_INFERENCE',P4='NOT_EVALUATED_NO_INPUTS',P5='NOT_EVALUATED_NO_INPUTS',source_bytes_and_rules_preserved=True,no_fallback_seed_or_cap_change=True,prior_worker_exit1_is_selection_ValueError_not_physical_storage=True,no_native_claim=True));print(load(out/'independent_refusal_audit.json'))
