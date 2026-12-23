from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
cfg=load('data/metadata/LR092_preregistration.json');verify_bindings(cfg['bindings']);check_guard('LR092_PUBLIC_HEAD_METADATA');r=load('data/raw/external_methods/LR092/git_head_receipt.json');commit=r['commit'];assert r['returncode']==0 and re.fullmatch('[a-f0-9]{40}',commit)
listing='literature/raw/LR092/01_repository_listing.json';text=load(listing)['result'];names=['README.md','signatures_v27.py','verifier.py','grille.py'];assert all(name in text for name in names)
paths=[listing,'data/raw/external_methods/LR092/git_head_receipt.json','data/raw/external_methods/LR092/git_stdout.bin','data/raw/external_methods/LR092/git_stderr.bin','tools/resolve_LR092_repository_head.py','tools/freeze_LR092_source_selection.py','tools/acquire_LR092_pinned_source.py'];p=Path('data/metadata/LR092_file_selection_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths},commit=commit,files=[dict(path=n,url='https://raw.githubusercontent.com/labyrinthinesecurity/currier-signatures/'+commit+'/'+n) for n in names],selection='Only three Python files declared at root and README; primary documented signature/verifier/grille roles, chosen before source bodies',before_file_requests=True,unused_metadata_page_closed=1,no_native_data_files_selected=True,license_grant_not_established=True));print(dict(commit=commit,files=names))
