from pathlib import Path
from datetime import datetime,timezone
import sys,json,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E594_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E594/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_lazy_inverse_reading_decision_timed'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==20;originals=load('results/E570/v1/matrix_inputs.json');demo=load('results/E583/v1/demo_model.json');models=[];rename=str.maketrans({'0':'\ue200','1':'\ue201'})
for identity,spec in list(enumerate(originals))+[('DEMO',demo)]:
    bare={k:spec[k] for k in ['plaintext_words','observed_occurrences','unit_inventory','atom_alphabet','max_codeword_length']};bare=dict(bare,atom_alphabet=['\ue200','\ue201'],observed_occurrences=[s.translate(rename) for s in bare['observed_occurrences']]);models.append(dict(model_id=identity,spec=bare))
queries=[]
for line in Path('results/E583/v1/queries.jsonl').read_text(encoding='utf8').splitlines():
    q=json.loads(line);queries.append(dict(q,constraints=[[w,raw.translate(rename)] for w,raw in q['constraints']]))
assert len(queries)==44805;dump(out/'models.json',models);dump(out/'queries.json',queries);target=Path('data/metadata/E594_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_timed_custom_decisions=True,bindings={s:sha(s) for s in paths},no_prior_answers_in_input=True));print(dict(models=1537,queries=44805))
