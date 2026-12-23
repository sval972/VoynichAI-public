from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.LR065_bounded_get import get
p=load('data/metadata/LR065_app_request_freeze.json');verify_bindings(p['bindings']);r=get(p['url'],'application/javascript,text/javascript;q=0.9,*/*;q=0.1','application_source');print(dict(status=r['status'],bytes=r['bytes']))
