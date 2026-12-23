from pathlib import Path
import sys,gzip,json,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E372_source_contexts import project
reg=load('data/metadata/E372_scope_registration.json');verify_bindings(reg['bindings'])
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_E372_source_contexts');res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==8
def gz(p):
    with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(l) for l in f]
rows=gz(reg['TRAIN_ledger']);node=next(n for n in gz('results/E371/v1/PAIR_all_surface_nodes.jsonl.gz') if n['token']==reg['selected_surface'])
R=Path('results/E372/v1');assert not R.exists();R.mkdir(parents=True)
p=project(rows,node);dump(R/'all_fixed_okaiin_source_contexts.json',p);dump(R/'fixtures.json',dict(tests=res.testsRun,failures=0,errors=0))
ill=[a for a in p if a['incidence']['role']=='ILLUSTRATION'];dump(R/'source_planning_summary.json',dict(fixed_surface=node['token'],incidences=len(p),illustration_incidences=len(ill),prose_incidences=sum(a['incidence']['role']=='PROSE' for a in p),illustration_source_pages=sorted({a['incidence']['page'] for a in ill}),exact_original_contexts_preserved=True,source_roles_not_objects_or_meanings=True,not_a_statistical_prediction=True))
print(load(R/'source_planning_summary.json'))
