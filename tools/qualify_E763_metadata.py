from pathlib import Path
from datetime import datetime,timezone
import unittest,sys,json,hashlib
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
for p,h in json.loads((root/'data/metadata/E763_preregistration.json').read_text())['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
suite=unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_rose_literal_metadata.py')
r=unittest.TextTestRunner(verbosity=2).run(suite)
out=root/'results/E763/v1';out.mkdir(parents=True,exist_ok=False)
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),before_GET=True,
 bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ['src/corpus/rose_literal_metadata.py','tests/test_rose_literal_metadata.py','tools/qualify_E763_metadata.py']})
with (out/'scientific_qualification.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result));raise SystemExit(0 if r.wasSuccessful() else 1)
