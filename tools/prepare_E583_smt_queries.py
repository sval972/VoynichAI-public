from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,json,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E583_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));out=Path('results/E583/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_smt_inverse_strings'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==16;count=0;target=out/'queries.jsonl'
with target.open('w',encoding='utf8',newline='\n') as writer:
    def add(model,kind,constraints,indices=None):
        global count
        row=dict(query_id=count,model=model,kind=kind,constraints=[[list(w),raw] for w,raw in constraints],indices=indices);writer.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');count+=1
    for spec in load('results/E570/v1/matrix_inputs.json'):
        words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));add(spec['case_id'],'BASE',[])
        for ri,raw in enumerate(raws):
            for wi,w in enumerate(words):add(spec['case_id'],'MARGINAL',[(w,raw)],[ri,wi])
        for indices in itertools.product(range(len(words)),repeat=len(spec['observed_occurrences'])):add(spec['case_id'],'JOINT',[(words[wi],raw) for wi,raw in zip(indices,spec['observed_occurrences'])],list(indices))
    demo=dict(plaintext_words=[[0],[1],[2],[0,2]],observed_occurrences=['0','01','1','01'],unit_inventory=[0,1,2],atom_alphabet=['0','1'],max_codeword_length=2);dump(out/'demo_model.json',demo)
    for a,b in itertools.product([[1],[0,2]],repeat=2):add('DEMO','DEMO',[([0],'0'),(a,'01'),([2],'1'),(b,'01')])
    add('DEMO','DEMO',[([0],'0'),([2],'1'),([1],'01')])
assert count==44805;freeze=Path('data/metadata/E583_input_freeze.json');assert not freeze.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_smt_matrix=True,bindings={s:sha(s) for s in paths},queries=count,no_prior_answers_in_query_manifest=True));print(dict(prepared=count))
