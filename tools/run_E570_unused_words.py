from pathlib import Path
import sys,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unused_word_inverse_codes import infer
from src.statistics.inverse_closed_wordtype_adapter import infer_wordtype_image
p=load('data/metadata/E570_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E570_solver_input_freeze.json')['bindings']);out=Path('results/E570/v1');assert not (out/'summary.json').exists();stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_unused_word_inverse_codes','tests.test_partial_dictionary_relaxation']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==27;(out/'case_batches').mkdir();started=time.monotonic();batch=[];paths=[];sets={};zero=unique=ambiguous=censored=0;maximum_nodes=maximum_gates=0
def save():
    global batch
    if not batch:return
    target=out/'case_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(target,batch);paths.append(target.as_posix());batch=[]
for spec in load(out/'matrix_inputs.json'):
    if time.monotonic()-started>=p['max_seconds']:break
    result=infer(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],max_codeword_length=2,max_nodes=p['max_nodes_per_case'],max_keys=p['max_keys_per_case'],max_gate_calls=p['max_gate_calls_per_case']);batch.append(dict(case_id=spec['case_id'],mask=spec['mask'],template=spec['template'],result=result));sets[(spec['mask'],spec['template'])]={tuple(map(tuple,k)) for k in result['keys']} if result['status']=='COMPLETE' else None;censored+=int(result['status']!='COMPLETE');zero+=int(result['status']=='COMPLETE' and not result['keys']);unique+=int(result['model_unique_key']);ambiguous+=int(result['status']=='COMPLETE' and len(result['keys'])>1);maximum_nodes=max(maximum_nodes,result['nodes']);maximum_gates=max(maximum_gates,result['gate_calls'])
    if len(batch)==p['checkpoint_every']:save();dump(out/'progress.json',dict(processed=len(sets),expected=1536,seconds=time.monotonic()-started));print(dict(cases=len(sets),seconds=time.monotonic()-started),flush=True)
save();edges=[]
if len(sets)==1536 and censored==0:
    for mask in range(256):
        for bit in range(8):
            if mask>>bit&1:continue
            for ti in range(6):edges.append(dict(mask=mask,added_bit=bit,template=ti,old_count=len(sets[(mask,ti)]),new_count=len(sets[(mask|(1<<bit),ti)]),inclusion=sets[(mask,ti)]<=sets[(mask|(1<<bit),ti)]))
dump(out/'dictionary_cover_edges.json',edges);base=[[0],[1],[2],[0,2]];expanded=base+[[0,0,0]];raw=['0','01','1','01'];old_a=infer_wordtype_image(base,sorted(set(raw)),closed_plain_wordtypes=True);old_b=infer_wordtype_image(expanded,sorted(set(raw)),closed_plain_wordtypes=True);new_a=infer(base,raw,[0,1,2],['0','1']);new_b=infer(expanded,raw,[0,1,2],['0','1']);actual=[[0,'0'],[1,'01'],[2,'1']];index=new_b['keys'].index(actual) if actual in new_b['keys'] else None;dump(out/'dictionary_growth_counterexample.json',dict(base_dictionary=base,expanded_dictionary=expanded,observed_occurrences=raw,actual_constructed_key=actual,closed_base=old_a,closed_expanded=old_b,unused_model_base=new_a,unused_model_expanded=new_b,actual_expanded_profile=None if index is None else new_b['key_profiles'][index],closed_assumption_false_for_expanded_dictionary=True,no_bug_in_closed_adapter_claimed=True));complete=len(sets)==1536 and censored==0;summary=dict(status='COMPLETE' if complete else 'CENSORED',cases=len(sets),case_batches=paths,P1='PASS_27_FIXTURES',P3_edges=len(edges)==6144 and all(e['inclusion'] for e in edges),complete_zero=zero,complete_unique=unique,complete_multiple=ambiguous,censored=censored,maximum_nodes=maximum_nodes,maximum_gate_calls=maximum_gates,seconds=time.monotonic()-started,source_free_only=True);dump(out/'summary.json',summary);dump(out/'progress.json',dict(stage=summary['status'],processed=len(sets),expected=1536,seconds=time.monotonic()-started));print(summary)
