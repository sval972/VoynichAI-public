from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
r=load('data/metadata/LR078_preregistration.json');verify_bindings(r['bindings'])
oldpath='tools/fetch_LR077_directory.py';old=Path(oldpath).read_text(encoding='utf8');verify_bindings({oldpath:load('results/LR077/report_artifact_manifest.json')['hashes'][oldpath]})
replacements=[('LR077_directory_delivery_amendment','LR078_version_page_request_freeze'),('literature/raw/LR077/directory_fetch','literature/raw/LR078/version_page_fetch'),('results/LR077_directory_fetch.json','results/LR078_version_page_fetch.json')]
new=old
for a,b in replacements:assert new.count(a)==1;new=new.replace(a,b)
dest=Path('tools/fetch_LR078_version_page.py');assert not dest.exists();dest.write_text(new,encoding='utf8')
paths=['tools/prepare_LR078_version_page.py',dest.as_posix(),oldpath,'data/metadata/LR078_preregistration.json'];p=Path('data/metadata/LR078_version_page_request_freeze.json');assert not p.exists()
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),url=r['advertised_version_page'],max_GETs=1,max_bytes=5242880,max_seconds=30,derivation_replacements=replacements,bindings={x:sha(x) for x in paths}))
