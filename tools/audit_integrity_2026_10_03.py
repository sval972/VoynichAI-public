from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('logs/integrity_audit_2026_10_03');O.mkdir(exist_ok=False);expected={};conflicts=[]
for p in sorted(Path('results').glob('E*/report_artifact_manifest.json'))+[Path('results/LR001/report_artifact_manifest.json')]:
 for f,h in load(p)['hashes'].items():
  if f in expected and expected[f]!=h:conflicts.append(dict(path=f,first=expected[f],other=h,manifest=p.as_posix()))
  expected.setdefault(f,h)
for f,h in load('results/E008/v1/results.json')['artifacts'].items():expected['results/E008/v1/'+f]=h
for f,h in load('results/LR001/report_artifact_manifest.json')['local_cache_hashes'].items():expected.setdefault(f,h)
failures=[];checked=0
for f,h in expected.items():
 p=Path(f)
 if not p.exists():failures.append(dict(path=f,expected_sha256=h,missing=True));continue
 got=sha(p);checked+=1
 if got!=h:
  b=p.read_bytes();copy=O/(str(len(failures)+1).zfill(3)+'_'+p.name+'.corrupt');copy.write_bytes(b);failures.append(dict(path=f,expected_sha256=h,actual_sha256=got,bytes=len(b),zero_bytes=b.count(0),preserved_copy=copy.as_posix(),missing=False));print(dict(mismatch=f,bytes=len(b),zero_bytes=b.count(0)),flush=True)
dump(O/'audit.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),unique_expected_paths=len(expected),checked=checked,conflicting_manifest_hashes=conflicts,failures=failures));print(dict(checked=checked,failures=len(failures),conflicts=len(conflicts)),flush=True)
