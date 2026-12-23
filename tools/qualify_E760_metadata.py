from pathlib import Path
from datetime import datetime,timezone
import json,unittest,sys,hashlib
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
for p,h in json.loads((root/'data/metadata/E760_preregistration.json').read_text())['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
(root/'results/E760/v1').mkdir(parents=True,exist_ok=False)
suite=unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_catalogue_metadata.py')
r=unittest.TextTestRunner(verbosity=2).run(suite)
record=dict(utc=datetime.now(timezone.utc).isoformat(),tests=r.testsRun,success=r.wasSuccessful(),errors=len(r.errors),failures=len(r.failures),before_GET=True,
            bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ['src/corpus/catalogue_metadata.py','tests/test_catalogue_metadata.py','tools/qualify_E760_metadata.py']})
with (root/'results/E760/v1/metadata_fixture_result.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps(record));assert r.wasSuccessful()
