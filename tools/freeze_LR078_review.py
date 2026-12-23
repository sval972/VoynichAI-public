from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1]
if stage=='method':
    for n in ['preregistration','version_page_request_freeze','parent_environment_repair','raw_metadata_request_freeze']:verify_bindings(load('data/metadata/LR078_'+n+'.json')['bindings'])
    check_guard('LR078_EXACT_RAW_VERSION_METADATA');r=load('results/LR078_raw_metadata_fetch.json');assert r['status']=='COMPLETE_METADATA_BODY'
    paths=['src/corpus/openiti_version_metadata_blocks.py','tests/test_openiti_version_metadata_blocks.py','tools/run_LR078_review.py','tools/verify_LR078_review.py','tools/freeze_LR078_review.py','results/LR078_raw_metadata_fetch.json']+[h['body'] for h in r['hops']]
elif stage=='output':
    verify_bindings(load('data/metadata/LR078_method_freeze.json')['bindings']);check_guard('LR078_LITERAL_METADATA_REVIEW');paths=[p.as_posix() for p in Path('results/LR078/v1').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/LR078_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
