from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E648_independent_ledger import audit_ledger
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_output_v2_freeze','budget_v2_freeze']:verify_bindings(load('data/metadata/E648_'+n+'.json')['bindings'])
check_guard('E648_LOOP_QUALIFICATION_V2');out=Path('results/E648/v1/QUALIFICATION_V2');s=load(out/'summary.json');start=time.monotonic()
def inputs():
    for path in load('results/E646/v1/summary.json')['batches']:
        for c in read(path):
            if c['kind']=='ORIGINAL_E598':yield c
source=inputs();n=cores=attempts=0;counts=collections.Counter()
for path in s['batches']:
    for record in read(path):
        c=next(source);assert c['case_id']==record['case_id'];r=record['result'];spec=c['spec'];a=audit_ledger(spec['unit_inventory'],spec['atom_alphabet'],c['original_unbound_groups'],r);expected='POSSIBLE' if any(q['result']['status']=='POSSIBLE' for q in c['profiles']) else 'IMPOSSIBLE';assert r['status']==expected and not a['unresolved_profiles'];cores+=a['verified_cubes'];attempts+=a['attempts'];counts[r['status']]+=1;n+=1
        if a['positive_full_key'] is not None:
            key=a['positive_full_key'];encoded={''.join(key[u] for u in word) for word in spec['plaintext_words']};assert all(encoded.intersection(group) for group in spec['observed_option_groups'])
    assert time.monotonic()-start<1200
assert s['status']=='COMPLETE_EXECUTION' and n==s['cases']==8696 and dict(counts)==s['counts'] and 'Ran 70 tests' in (out/'fixtures.txt').read_text(encoding='utf8')
dump(out/'independent_loop_audit.json',dict(status='pass_all_whole_parent_answers_and_proof_ledgers',all_complete=True,cases=n,counts=dict(counts),verified_cubes=cores,profile_attempts=attempts,fixtures=70,full_key_truth_inherited_from_E646_exhaustive_audit=True,no_new_full_key_enumeration_claim=True,no_loop_or_solver_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_LOOP',cases=n,counts=dict(counts)))
