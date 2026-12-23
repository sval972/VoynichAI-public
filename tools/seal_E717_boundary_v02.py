from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,check_guard,verify_bindings
for tag,success in [('E717_build_v1',False),('E717_build_v2',True),('E717_audit_v1',True)]:
    g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert not g['storage_events'] and g['stop_reason'] is None
    assert (g['worker_returncode']==0)==success
assert load('results/E717/v2/independent_audit.json')['all_complete']
bindings={}
for path in ['data/metadata/E717_preregistration.json','data/metadata/E717_code_freeze.json','data/metadata/E717_code_v2_freeze.json','data/metadata/E717_output_freeze.json','data/metadata/E717_audit_code_freeze.json']:
    b=verify_bindings(load(path)['bindings'])
    for p,h in b.items():assert p not in bindings or bindings[p]==h;bindings[p]=h
dump(Path('results/E717/retention_validation.json'),load('results/E717/v2/independent_audit.json'))
paths=[p.as_posix() for root in ['papers/boundary_prediction/v0.2','papers/boundary_prediction/v0.2_build_v1_failed'] for p in Path(root).rglob('*') if p.is_file()]
note='E717 retrospective boundary manuscript v0.2 complete:493 source-linked claims,11tables/73rows,32newfigurepoints and4514exactpopulationjoins independently audited. Originaldraft/failedtemplatebuild/visualrepair preserved; no newfit/holdout/semanticclaim. Currentlocalgrids remainCLOSED; distinct real-evidence question next.'
print(seal('E717','reports/E717_BOUNDARY_MANUSCRIPT_UPDATE_REPORT.md',note,paths,'Retrospective manuscript synthesis and independently checked source arithmetic, population joins and preservation; no new empirical model or heldout evaluation.',bindings))
