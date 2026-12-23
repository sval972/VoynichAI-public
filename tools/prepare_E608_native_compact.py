from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.pinned_encoder_runtime_provenance import inspect_pinned_runtime
p=load('data/metadata/E608_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E605_input_freeze.json')['bindings']);out=Path('results/E608/v1');out.mkdir(parents=True,exist_ok=False);generated=out/'generated';generated.mkdir();stream=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ['tests.test_compact_dictionary_dag_decision','tests.test_unique_dictionary_dag_decision','tests.test_dictionary_dag_code_decision','tests.test_original_model_questions']);r=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==37;dump(out/'runtime_provenance.json',inspect_pinned_runtime())
for phase in ['BASE','UD']:
    dest=out/phase;dest.mkdir()
    for name in ['models.json','questions.jsonl.gz','prior_answers_AUDIT_ONLY.json','dictionary_graphs.json']:shutil.copyfile('results/E605/v1/'+name,dest/name)
    for name in ['fixtures.stderr.txt','runtime_provenance.json']:shutil.copyfile(out/name,dest/name)
receipts=[]
for action in ['run','verify']:
    source=Path('tools')/(action+'_E605_native_dictionary_crosscheck'+('_v2' if action=='verify' else '')+'.py');text=source.read_text(encoding='utf8');changes=[]
    for suffix in ['preregistration','input_freeze','output_freeze']:
        a='data/metadata/E605_'+suffix+'.json';b='data/metadata/E608_'+suffix+'.json'
        if a in text:text=text.replace(a,b);changes.append((a,b))
    for a,b in [('results/E605/v1','results/E608/v1/BASE'),('E605_ORIGINAL_NATIVE_PREPARATION','E608_COMPACT_NATIVE_PREPARATION'),('E605_ORIGINAL_ALPHABET_NATIVE_DECISIONS','E608_COMPACT_NATIVE_DUAL'),('NOT_RUN_E605','NOT_RUN_E608_BASE')]:
        if a in text:text=text.replace(a,b);changes.append((a,b))
    if action=='run':
        a='from src.statistics.dictionary_dag_code_decision import DictionaryDAGModel';b='from src.statistics.compact_dictionary_dag_decision import CompactDictionaryDAGModel as DictionaryDAGModel';assert a in text;text=text.replace(a,b);changes.append((a,b));a="if remaining<=0:break";b="if remaining<=0 or Path(p['stop_marker']).exists():break";assert a in text;text=text.replace(a,b);changes.append((a,b))
    else:
        a='Ran 19 tests';b='Ran 37 tests';assert a in text;text=text.replace(a,b);changes.append((a,b));a="load(out/'compilations.json')";b="(load(out/'compilations.json') if (out/'compilations.json').exists() else [])";assert a in text;text=text.replace(a,b);changes.append((a,b))
    target=generated/(action+'_BASE.py');target.write_text(text,encoding='utf8');receipts.append(dict(source=source.as_posix(),source_sha256=sha(source),generated=target.as_posix(),generated_sha256=sha(target),literal_replacements=changes))
dump(out/'source_derivation_receipts.json',receipts);paths=[s.as_posix() for s in out.rglob('*') if s.is_file()];target=Path('data/metadata/E608_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_compact_native_decisions=True,bindings={s:sha(s) for s in paths},questions=1024,models=272,fixtures=37,source_cases_unchanged=True));print(dict(questions=1024,models=272,fixtures=37))
