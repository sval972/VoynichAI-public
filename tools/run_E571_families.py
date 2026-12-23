from pathlib import Path
import sys,time,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_inverse_code_families import infer_families
p=load('data/metadata/E571_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E571/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_partial_inverse_code_families','tests.test_unit_expansion_crib']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==22;(out/'case_batches').mkdir();started=time.monotonic();batch=[];paths=[];cases=0;censored=0;families=0;max_states=0;max_families=0;equation_nodes=0
def save():
    global batch
    if not batch:return
    target=out/'case_batches'/('batch_'+str(len(paths)).zfill(3)+'.json');dump(target,batch);paths.append(target.as_posix());batch=[]
for spec in load(p['input_path']):
    if time.monotonic()-started>=p['max_seconds']:break
    result=infer_families(spec['plaintext_words'],spec['observed_occurrences'],spec['unit_inventory'],spec['atom_alphabet'],max_codeword_length=2,**p['bounds']);batch.append(dict(case_id=spec['case_id'],mask=spec['mask'],template=spec['template'],result=result));cases+=1;censored+=int(result['status']!='COMPLETE');families+=result['family_count'];max_states=max(max_states,result['discovered_states']);max_families=max(max_families,result['family_count']);equation_nodes+=result['local_equation_nodes']
    if len(batch)==100:save();dump(out/'progress.json',dict(cases=cases,expected=1536,seconds=time.monotonic()-started));print(dict(cases=cases,families=families,seconds=time.monotonic()-started),flush=True)
save();summary=dict(status='COMPLETE' if cases==1536 and censored==0 else 'CENSORED',cases=cases,censored=censored,case_batches=paths,total_retained_family_records=families,maximum_discovered_states=max_states,maximum_retained_families=max_families,total_nested_equation_nodes=equation_nodes,P1='PASS_22_FIXTURES',seconds=time.monotonic()-started,witnesses_not_reading_domains=True,no_native_or_natural_corpus=True);dump(out/'summary.json',summary);dump(out/'progress.json',dict(stage=summary['status'],cases=cases,expected=1536,seconds=time.monotonic()-started));print(summary)
