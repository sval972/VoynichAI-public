from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import prior_checks,load,sha,dump
r=load('data/metadata/E162_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
prior=prior_checks();dump(Path('results/E162/v1/post_failure_prior_integrity.json'),dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),all_E162_frozen_inputs_and_code_match=True));print('Priorsealed and E162registered hashes pass:',len(prior))
