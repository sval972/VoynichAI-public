from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E581_known_query_manifest import package_queries
p=load('data/metadata/E581_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E581/v1');out.mkdir(parents=True,exist_ok=False);(out/'query_inputs').mkdir();(out/'audit_references').mkdir();stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_known_query_manifest'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==8;models=[];total=0
for experiment in ['E574','E578','E579']:
    for spec in load('results/'+experiment+'/v1/solver_inputs.json'):
        i=spec['case_id'];family=load('results/'+experiment+'/v1/case_'+str(i)+'_families.json');readings=load('results/'+experiment+'/v1/case_'+str(i)+'_readings.json');base='POSSIBLE' if family['families'] else ('IMPOSSIBLE' if family['status']=='COMPLETE' else 'UNKNOWN_CENSORED');old_sequence=None
        if readings.get('old_sequence_rechecks'):old_id=1 if spec['encoder']=='UNIQUE_SUFFIX' else 3;old_sequence=load('results/E578/v1/solver_inputs.json')[old_id]['observed_occurrences']
        pack=package_queries(spec,readings,base,old_sequence);name=experiment+'_case_'+str(i);target=out/'query_inputs'/(name+'.json');dump(target,dict(model=spec,queries=pack['queries']));dump(out/'audit_references'/(name+'.json'),pack['audit_references']);models.append(dict(model_name=name,source_experiment=experiment,source_case=i,input_path=target.as_posix(),queries=len(pack['queries'])));total+=len(pack['queries'])
assert total==12780 and len(models)==14;dump(out/'models.json',models);target=Path('data/metadata/E581_input_freeze.json');assert not target.exists();paths=[s.as_posix() for s in out.rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_lazy_known_transfer=True,bindings={s:sha(s) for s in paths},queries=total,models=14,prior_answers_separate_from_solver_inputs=True));print(dict(models=14,queries=total))
