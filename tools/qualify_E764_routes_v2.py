from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,unittest
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
for p,h in json.loads((root/'data/metadata/E764_preregistration.json').read_text())['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
out=root/'results/E764/v1';assert out.is_dir()
r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_wattenbach_literal_routes_v2.py'))
q=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun,errors=len(r.errors),failures=len(r.failures),before_GET=True,
 bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ['src/corpus/wattenbach_literal_routes_v2.py','tests/test_wattenbach_literal_routes_v2.py','tools/qualify_E764_routes_v2.py']})
with (out/'scientific_qualification_v2.json').open('x',encoding='utf-8') as f:json.dump(q,f,indent=2);f.write('\n')
print(json.dumps(q));raise SystemExit(0 if r.wasSuccessful() else 1)
