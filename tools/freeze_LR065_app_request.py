from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urljoin
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
text=Path('literature/raw/LR064/viewer_module.body').read_text(encoding='utf8');matches=list(re.finditer(r'''import\((["'`])(\./app\.js)\1\)''',text));assert len(matches)==1;literal=matches[0].group(2);base=load('results/LR064/v1/receipt.json')['final_url'];url=urljoin(base,literal);assert url=='https://digital.bodleian.ox.ac.uk/static/object-viewer/app.js';paths=['experiments/LR065_DOCUMENTATION_NAVIGATION_AMENDMENT_V2.md','tools/freeze_LR065_app_request.py','tools/LR065_bounded_get.py','tools/run_LR065_application_source.py','literature/raw/LR064/viewer_module.body','results/LR065/v1/unused_targeted_windows_v1.json'];target=Path('data/metadata/LR065_app_request_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_app_GET_and_additional_source_trace=True,url=url,literal_import=literal,import_span=list(matches[0].span()),source_base=base,bindings={s:sha(s) for s in paths}))
