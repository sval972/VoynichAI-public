from pathlib import Path
from datetime import datetime,timezone
import sys,json,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E588_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));out=Path('results/E588/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_partial_support_code_decision'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==33;originals=load('results/E570/v1/matrix_inputs.json');demo=load('results/E583/v1/demo_model.json');queries=[json.loads(line) for line in Path('results/E583/v1/queries.jsonl').read_text(encoding='utf8').splitlines()];models=[];count=0;rename=str.maketrans({'0':'\ue000','1':'\ue001'})
def bare(spec):return {key:spec[key] for key in ['plaintext_words','observed_occurrences','unit_inventory','atom_alphabet','max_codeword_length']}
with (out/'queries.jsonl').open('w',encoding='utf8',newline='\n') as writer:
    for variant in ['BINARY','PUA']:
        for identity in list(range(1536))+['DEMO']:
            spec=bare(demo if identity=='DEMO' else originals[identity]);spec=dict(spec)
            if variant=='PUA':spec['observed_occurrences']=[s.translate(rename) for s in spec['observed_occurrences']];spec['atom_alphabet']=['\ue000','\ue001']
            models.append(dict(model_name=variant+'_'+str(identity),variant=variant,original_model=identity,spec=spec))
        for original in queries:
            constraints=original['constraints'] if variant=='BINARY' else [[word,raw.translate(rename)] for word,raw in original['constraints']];row=dict(query_id=count,variant=variant,model_name=variant+'_'+str(original['model']),original_query_id=original['query_id'],kind=original['kind'],constraints=constraints,indices=original['indices']);writer.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');count+=1
    for identity,spec in enumerate(originals):
        spec=bare(spec);spec=dict(spec);spec['atom_alphabet']=['0','1','2'];name='EXTRA_ATOM_'+str(identity);models.append(dict(model_name=name,variant='EXTRA_ATOM',original_model=identity,spec=spec));writer.write(json.dumps(dict(query_id=count,variant='EXTRA_ATOM',model_name=name,original_query_id=None,kind='BASE',constraints=[],indices=None),separators=(',',':'))+'\n');count+=1
assert count==91146 and len(models)==4610;dump(out/'models.json',models);target=Path('data/metadata/E588_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_partial_support_matrix=True,bindings={s:sha(s) for s in paths},queries=count,models=4610,no_prior_answers_in_inputs=True));print(dict(prepared=count,models=4610))
