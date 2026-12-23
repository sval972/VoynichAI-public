from pathlib import Path
from datetime import datetime,timezone
import unittest,sys,json,hashlib
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
assert not (root/'results/E757/v1/measurements').exists()
suite=unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_spatial_component_gates.py')
r=unittest.TextTestRunner(verbosity=2).run(suite)
record=dict(utc=datetime.now(timezone.utc).isoformat(),success=r.wasSuccessful(),tests=r.testsRun,errors=len(r.errors),failures=len(r.failures),
            source_control_pixels_read=False,
            bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ['tests/test_spatial_component_gates.py','tools/qualify_E757_gates.py','src/corpus/spatial_components.py']})
with (root/'results/E757/v1/gate_fixture_result.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps(record));assert r.wasSuccessful()
