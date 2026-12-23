from pathlib import Path
from datetime import datetime,timezone
import unittest,json,sys,hashlib
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
for p,h in json.loads((root/'data/metadata/E758_preregistration.json').read_text())['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
(root/'results/E758/v1').mkdir(parents=True,exist_ok=False)
suite=unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_retained_point_probe.py')
r=unittest.TextTestRunner(verbosity=2).run(suite)
record=dict(utc=datetime.now(timezone.utc).isoformat(),success=r.wasSuccessful(),tests=r.testsRun,errors=len(r.errors),failures=len(r.failures),native_pixels_read=False,
            bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ['src/corpus/retained_point_probe.py','tests/test_retained_point_probe.py','tools/qualify_E758_gate.py']})
with (root/'results/E758/v1/gate_qualification.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps(record));assert r.wasSuccessful()
