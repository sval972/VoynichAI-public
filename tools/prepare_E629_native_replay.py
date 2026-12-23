from pathlib import Path
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E626_independent_literals import read
p=load('data/metadata/E629_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E629/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(p['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==19
models={m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json') if m['kind']=='NATIVE_ROUTE_UNION'};records=[]
for path in load('results/E626/v1/summary.json')['case_paths']:
    source,=read(path);t=source['tables'];assert t['status']=='COMPLETE' and all(g['status']=='COMPLETE' for g in t['tables']);mid=source['model_id'];records.append(dict(model_id=mid,kind='NATIVE_ROUTE_UNION',spec=models[mid]['spec'],groups=[[r['bindings'] for r in g['rows']] for g in t['tables']],source_table_path=path))
assert len(records)==16;savegz(out/'table_only_inputs.jsonl.gz',records);dump(out/'preparation.json',dict(status='READY',models=16,fixtures=19,no_baseline_results_or_teacher_in_search_pack=True))
