from pathlib import Path
from datetime import datetime,timezone
import sys,zipfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('logs/E169_IO_integrity_audit_v1.json');assert not O.exists();prior=prior_checks();sources=[]
for name in ('data/metadata/E169_preregistration.json','data/metadata/E169_preregistration_v2.json'):
 r=load(name)
 for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
 sources.append(dict(registration=name,input_and_code_hashes_checked=len({**r['inputs'],**r['code']})))
checkpoints=[]
for folder in ('results/E169/v1','results/E169/v2'):
 for c in load(folder+'/checkpoint_manifest.json'):
  assert sha(c['path'])==c['sha256']
  with zipfile.ZipFile(c['path']) as z:assert z.testzip() is None
  checkpoints.append(dict(path=c['path'],sha256=c['sha256'],round=c['round']))
dump(O,dict(created_utc=datetime.now(timezone.utc).isoformat(),status='pass',prior_unique_hash_checks=len(prior),registrations=sources,saved_checkpoints_verified=checkpoints,read_only_artifact_checks=True,filesystem_health_certified=False,cause_of_observed_errors='unknown'));print(dict(prior_hashes=len(prior),saved_checkpoints=len(checkpoints),status='pass'))
