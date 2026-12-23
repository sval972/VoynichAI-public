from pathlib import Path
import sys,itertools,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E575_preregistration.json','data/metadata/E575_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E575_DISJOINT_PAIR_SYMMETRY_CERTIFICATES');out=Path('results/E575/v1');inputs=load('results/E574/v1/solver_inputs.json');truth=load('results/E574/v1/audit_truth.json');selection=load('results/E574/v1/selection.json');all_words=selection['unit_words'];assert len(set(u for w in all_words for u in w))==8 and all(len(w)==2 for w in all_words);summary=load(out/'summary.json');assert summary['status']=='COMPLETE' and summary['total_key_records']==72;rows=[]
for spec in inputs:
    i=spec['case_id'];data=load(out/('case_'+str(i)+'.json'));n=len(spec['plaintext_words']);actual=dict(truth[i]['actual_key']);expected=set()
    for edge_order in itertools.permutations(range(n)):
        base={}
        for target,source in enumerate(edge_order):
            for destination_unit,source_unit in zip(all_words[target],all_words[source]):base[destination_unit]=actual[source_unit]
        unused=[u for u in spec['unit_inventory'] if u not in base]
        for unused_values in itertools.permutations([actual[u] for u in unused]):
            key=dict(base);key.update(zip(unused,unused_values));expected.add(tuple(sorted(key.items())))
    got={tuple(map(tuple,c['key'])) for c in data['certificates']};assert got==expected and len(got)==math.factorial(n)*math.factorial(8-2*n);messages=set();actualimages=[''.join(actual[u] for u in word) for word in all_words];assert len(set(actualimages))==4
    for c in data['certificates']:
        k=dict(c['key']);permutation=dict(c['permutation']);assert set(permutation)==set(range(8)) and set(permutation.values())==set(range(8));assert {tuple(permutation[u] for u in w) for w in spec['plaintext_words']}==set(map(tuple,spec['plaintext_words']));assert all(k[u]==actual[permutation[u]] for u in range(8));assert sorted(k.values())==data['fixed_actual_codeword_set']==sorted(actual.values());assert len(set(k.values()))==8
        domains=[[j for j,w in enumerate(spec['plaintext_words']) if ''.join(k[u] for u in w)==raw] for raw in spec['observed_occurrences']];assert domains==c['occurrence_domains'] and all(len(d)==1 for d in domains);vectors=[list(v) for v in itertools.product(*domains)];assert vectors==c['reading_vectors'];messages.update(map(tuple,vectors))
    assert sorted(messages)==list(map(tuple,data['distinct_reading_vectors'])) and len(messages)==math.factorial(n);assert data['result']['permutations_checked']==40320 and data['result']['status']=='COMPLETE';rows.append(dict(case_id=i,constructed_keys=len(got),distinct_messages=len(messages),same_codeword_set=True,complete_pair_structure_group=True))
assert 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_symmetry_audit.json',dict(status='pass_constructive_known_pair_symmetry',P1=True,P2=True,P3=True,P4=True,rows=rows,constructed_key_records=72,group_counts_not_all_compatible_keys=True,no_generic_automorphism_enumerator_import=True,no_native_claim=True));print(load(out/'independent_symmetry_audit.json'))
