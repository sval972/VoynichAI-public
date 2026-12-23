from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','request_freeze','delivery_v2_freeze']:verify_bindings(load('data/metadata/LR080_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='framing':
    check_guard('LR080_PERMISSION_AWARE_SOURCE_DELIVERY');r=load('results/LR080/v1/source_fetches_delivery_v2.json');assert all(x['status']=='COMPLETE_BODY' for x in r['requests']);paths=['tools/frame_LR080_sources.py','tools/freeze_LR080_framing.py','results/LR080/v1/source_fetches_delivery_v2.json']+[h['body'] for x in r['requests'] for h in x['hops']]
elif stage=='framing_output':
    verify_bindings(load('data/metadata/LR080_framing_freeze.json')['bindings']);check_guard('LR080_CONTROL_SOURCE_FRAMING');paths=[p.as_posix() for p in Path('results/LR080/v1/FRAMING').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/LR080_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},selected_documentary_paper_pages=[2,7],paper_page_renders_not_external_manuscript_image_acquisition=True))
