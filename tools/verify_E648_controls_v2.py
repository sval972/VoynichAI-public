from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read,certificate
from tools.E648_independent_ledger import audit_ledger
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze','control_method_v2_freeze','control_output_v2_freeze','budget_v2_freeze']:verify_bindings(load('data/metadata/E648_'+n+'.json')['bindings'])
check_guard('E648_BLIND_LENGTH_LEARNING_CONTROLS_V2');out=Path('results/E648/v1/CONTROLS_V2');s=load(out/'summary.json');assert s['halt'] is None
pack={c['case_id']:c for c in read('results/E648/v1/INPUT/models_and_complete_factors_without_answers.jsonl.gz')};truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};old=load('results/E644/v1/BLIND/audited_case_answers.json');answers={};counts=collections.Counter();bycondition={};start=time.monotonic();totalcubes=0
for path in s['case_paths']:
    d,=read(path);cid=d['case_id'];assert cid not in answers and d['no_teacher_key_lengths_or_word_seed'];c=pack[cid];spec=c['spec'];r=d['result'];assert r['status'] in ['POSSIBLE','UNKNOWN_CENSORED'];a=audit_ledger(spec['unit_inventory'],spec['atom_alphabet'],c['groups'],r);totalcubes+=a['verified_cubes'];t=truth[cid];answer=dict(status=r['status'],view=t['view'],style=t['style'],k=t['k'],attempts=a['attempts'],verified_cubes=a['verified_cubes'],unresolved_profiles=a['unresolved_profiles'],teacher_equations_reproduced=None,observed_teacher_units=None)
    if r['status']=='POSSIBLE':
        key=dict(r['witness']['bindings']);full=a['positive_full_key'];certificate(key,spec);certificate(full,spec);teacher=dict(t['actual_key']);observed=set(u for w in t['intended_words'] for u in w);agree=[all(u in key for u in w) and ''.join(key[u] for u in w)==raw for w,raw in zip(t['intended_words'],t['true_raws'])];answer['teacher_equations_reproduced']=sum(agree);answer['observed_teacher_units']=dict(equal=sum(key.get(u)==teacher[u] for u in observed),different=sum(u in key and key[u]!=teacher[u] for u in observed),unbound=sum(u not in key for u in observed),total=len(observed))
    counts[r['status']]+=1;answers[cid]=answer;bycondition.setdefault(t['style']+'|'+str(t['k']),collections.Counter())[r['status']]+=1
    assert time.monotonic()-start<1200
assert len(answers)==s['processed'] and dict(counts)==s['counts'] and set(s['not_run'])==set(pack)-set(answers)
joint=set(answers)&set(old);ap=sum(old[c]['status']=='POSSIBLE' for c in joint);bp=sum(answers[c]['status']=='POSSIBLE' for c in joint);full=len(joint)==32;gate=full and bp==32
dump(out/'audited_case_answers.json',answers);dump(out/'independent_control_audit.json',dict(status='pass_literal_keys_proof_ledgers_and_budget_scopes',all_complete=True,cases_attempted=len(answers),counts=dict(counts),grouped_counts=bycondition,total_verified_cubes=totalcubes,joint_attempted=len(joint),old_blind_positives_on_joint=ap,new_blind_positives_on_joint=bp,prediction_P3=('PASS' if bp>ap else 'FAIL') if full else ('PARTIAL_PASS' if bp>ap else 'PARTIAL_FAIL'),readiness_gate='PASS' if gate else 'FAIL',no_native_search_authorized_on_failure=True,not_equal_budget_speed_benchmark=True,teacher_information_audit_only_after_freeze=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_CONTROLS',counts=dict(counts),gate='PASS' if gate else 'FAIL'))
