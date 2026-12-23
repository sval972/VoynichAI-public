from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','directory_delivery_amendment','text_request_freeze']:verify_bindings(load('data/metadata/LR077_'+n+'.json')['bindings'])
check_guard('LR077_SELECTED_MEDICAL_TEXT_ACQUISITION');r=load('results/LR077_text_fetch.json');assert r['status']=='COMPLETE_TEXT_BODY'
paths=['src/corpus/openiti_source_frame.py','tests/test_openiti_source_frame.py','tools/run_LR077_frame.py','tools/verify_LR077_frame.py','tools/freeze_LR077_frame.py','results/LR077_text_fetch.json']+[h['body'] for h in r['hops']]
dest=Path('data/metadata/LR077_frame_method_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),source_aware_format_check_not_linguistic_prediction=True,bindings={p:sha(p) for p in paths}))
