from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E236/v1');reg=load('data/metadata/E236_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
for name in ('requests.json','audit_only_truth.json','common_random_starts.json'):
    p=O/name;assert not p.exists();src=Path('results/E233/v1')/name;shutil.copyfile(src,p);assert sha(p)==sha(src)
dump(O/'interface_freeze.json',dict(before_normalized_search=True,requests_sha256=sha(O/'requests.json'),truth_sha256=sha(O/'audit_only_truth.json'),random_sha256=sha(O/'common_random_starts.json'),same_E233_requests_starts=True,only_context_factor_changed=[1,23],source_truth_not_solver_fields=True,algorithmic_not_human_OS_secrecy=True));print(dict(status='prepared',requests=32))
