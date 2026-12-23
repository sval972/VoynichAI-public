"""Make explicit new control wrappers; never change any sealed E249 file."""
from pathlib import Path
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
targets={}
for old,new in [('prepare_E249_broader_supplied_length_key.py','prepare_E259_broader_shuffled_hidden_key.py'),('run_E249_broader_supplied_length_key.py','run_E259_broader_shuffled_hidden_key.py'),('verify_E249_broader_supplied_length_key.py','verify_E259_broader_shuffled_hidden_key.py')]:
    src=Path('tools')/old;text=src.read_text(encoding='utf-8');text=text.replace("results/E249/v1","results/E259/v1").replace('E249_preregistration.json','E259_preregistration.json').replace('E249_broader|','E259_shuffled|')
    if old.startswith('prepare'):
        text=text.replace("==(tr['language'],'natural',rate)","==(tr['language'],'shuffled',rate)").replace("kind='natural',replicate=tr['replicate']","kind='shuffled',replicate=tr['replicate']")
    if old.startswith('verify'):
        text=text.replace("==(tr['language'],'natural',rate)","==(tr['language'],'shuffled',rate)").replace("kind='natural',replicate=tr['replicate']","kind='shuffled',replicate=tr['replicate']")
        text=text.replace('truth_score=None;known_exact=None','truth_score=None;known_exact=None;known_errors=None')
        text=text.replace("known_exact=[rr['selected_plaintext'] for rr in truthrecs]==tr['truth_streams']","known_exact=[rr['selected_plaintext'] for rr in truthrecs]==tr['truth_streams'];known_errors=sum(distance(a,b) for a,b in zip(tr['truth_streams'],[rr['selected_plaintext'] for rr in truthrecs]))")
        text=text.replace('known_key_bestpath_exact=known_exact','known_key_bestpath_exact=known_exact,known_key_edit_errors=known_errors')
        text=text.replace('known_key_edit_errors=0,exact_request=',"known_key_edit_errors=next(mr['known_key_edit_errors'] for mr in modelrows if mr['request_index']==i and mr['matching']),exact_request=")
        start=text.index('gates=dict(all_eight_zero_requests_exact=');end=text.index('\nprior=prior_checks()',start)
        text=text[:start]+"gates=dict(all128_conditional_stops=all(r['all_conditional_converged'] for r in rows),all_selected_supplied_lengths_respected=all(len(t)==120 for r in rows for t in r['selected_plaintexts']))"+text[end:]
        text=text.replace('joint_broader_supplied_length_key_gate=all(gates.values())','joint_control_integrity_gate=all(gates.values())')
    path=Path('tools')/new;assert not path.exists();ast.parse(text);path.write_text(text,encoding='utf-8');targets[path.as_posix()]=dict(source=src.as_posix(),source_sha256=sha(src),output_sha256=sha(path))
p=Path('data/metadata/E259_wrapper_provenance.json');assert not p.exists();dump(p,dict(before_new_control_outputs=True,new_wrappers=targets,preserved_sealed_E249_inputs=True))
print(dict(status='new_control_wrappers_prepared',wrappers=len(targets)))
