from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.positive_option_capacity_adapter import option_signature,reduce_options
p=load('data/metadata/E623_preregistration.json');verify_bindings(p['bindings']);assert load('results/E622/retention_validation.json')['all_complete'];out=Path('results/E623/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in p['test_modules']);r=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==40
models={m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json')}
with gzip.open('results/E622/v1/NATIVE/questions.jsonl.gz','rt',encoding='utf8') as f:questions=[json.loads(x) for x in f]
cases=[];classes={}
for q in questions:
    m=models[q['model_id']];s=m['spec'];assert q['positive_queries']==[];sig=option_signature(s,[]);reduced=reduce_options(s,[]);assert reduced['status']=='EQUIVALENT_POSITIVE_OPTION_EXISTENCE';classes.setdefault(sig['sha256'],dict(representative_question_id=q['question_id'],members=[],payload=sig['payload']))['members'].append(q['question_id']);cases.append(dict(question_id=q['question_id'],model_id=q['model_id'],kind=q['kind'],signature=sig['sha256'],original_domain=reduced['original_domain'],auxiliary_domain=reduced['auxiliary_domain'],auxiliary_alphabet=reduced['auxiliary_model']['atom_alphabet'],custom_scope_supported=reduced['auxiliary_domain']<=4096))
assert len(cases)==32;savegz(out/'prepared_cases.jsonl.gz',cases);dump(out/'ordinary_classes.json',classes);dump(out/'preparation_summary.json',dict(questions=32,native=16,known_blind=16,ordinary_classes=len(classes),custom_scope_supported=sum(c['custom_scope_supported'] for c in cases),fixtures=40));paths=[x.as_posix() for x in out.iterdir() if x.is_file()];target=Path('data/metadata/E623_input_freeze.json');assert not target.exists();dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_fresh_blind_union_search=True,bindings={x:sha(x) for x in paths},no_teacher_or_old_answer_parsed_for_search=True));print(load(out/'preparation_summary.json'))
