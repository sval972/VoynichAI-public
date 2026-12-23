from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E617_preregistration.json')['bindings'])
for e in ['E605','E616']:verify_bindings(load('data/metadata/'+e+'_output_freeze.json')['bindings'])
out=Path('results/E617/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_conditional_option_table'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==8
with gzip.open('results/E616/v1/cases.jsonl.gz','rt',encoding='utf8') as f:inputs=[json.loads(x) for x in f]
cases=[];branches=0;negatives=0
for c in inputs:
    qid=c['question_id'];native=c['kind']=='NATIVE_FIXED_MAP';prior=load('results/E605/v1/decisions/'+c['old_question_id']+'.json') if native else None;negative=native and prior['result']['status']=='IMPOSSIBLE';enum=load('results/E616/v1/decisions/'+qid+'.json')['query_result'];assert enum['enumeration_complete'];seeds=[] if negative else enum['bindings'];assert seeds or negative;cases.append(dict(question_id=qid,model_id=c['model_id'],old_question_id=c['old_question_id'],kind=c['kind'],prefix_negative=negative,prefix_source='results/E605/v1/decisions/'+c['old_question_id']+'.json' if negative else None,mandatory_query_keys=seeds));branches+=len(seeds);negatives+=negative
assert len(cases)==240 and branches==26 and negatives==216;savegz(out/'cases.jsonl.gz',cases);paths=[x.as_posix() for x in out.iterdir() if x.is_file()];p=Path('data/metadata/E617_input_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_native_support_tables=True,bindings={x:sha(x) for x in paths},cases=240,branches=26,prefix_negatives=216,fixtures=8));print(dict(cases=240,branches=26,prefix_negatives=216,fixtures=8))
