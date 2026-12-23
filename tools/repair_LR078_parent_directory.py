from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR078_version_page_request_freeze.json');verify_bindings(p['bindings'])
tag='logs/storage_resume_2026_10_03/LR078_EXACT_VERSION_METADATA_PAGE_guard.json';log='logs/storage_resume_2026_10_03/LR078_EXACT_VERSION_METADATA_PAGE.log';g=load(tag)
assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason'] and 'out.mkdir(exist_ok=False)' in Path(log).read_text() and 'FileNotFoundError' in Path(log).read_text()
assert not Path('results/LR078_version_page_fetch.json').exists() and not Path('literature/raw/LR078').exists()
dest=Path('data/metadata/LR078_parent_environment_repair.json');assert not dest.exists();paths=[tag,log,'tools/repair_LR078_parent_directory.py','tools/fetch_LR078_version_page.py']
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),before_first_HTTP_request=True,reason='Missing output-parent directory halted unchanged frozen worker before request. Create only the dedicated project-local parent, retain failed guard, rerun identical worker under separate tag. HTTP request budget remains unspent.',bindings={x:sha(x) for x in paths},network_requests_before_failure=0))
Path('literature/raw/LR078').mkdir()
