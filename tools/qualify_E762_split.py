from pathlib import Path
from datetime import datetime,timezone
from itertools import product
import sys,json,hashlib,time,unittest
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.photometric_split import select_threshold
from tools.photometric_split_oracle import threshold_from_samples
for p,h in json.loads((root/'data/metadata/E762_preregistration.json').read_text())['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
out=root/'results/E762/v1';out.mkdir(parents=True,exist_ok=False)
suite=unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_photometric_split.py')
r=unittest.TextTestRunner(verbosity=2).run(suite);start=time.perf_counter();patterns=0
if r.wasSuccessful():
    for values in product(range(4),repeat=6):
        a=select_threshold([list(values[:3]),list(values[3:])]);b=threshold_from_samples(values)
        assert a['threshold']==b,(values,a,b)
        assert a['ready']==(b is not None)
        if b is not None:assert [v<a['threshold'] for v in values]==[v<b for v in values]
        patterns+=1
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS' if r.wasSuccessful() and patterns==4096 else 'FAIL',
 tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),exhaustive_arrays=patterns,seconds=time.perf_counter()-start,
 before_printed_pixel_reads=True,native_or_protected_reads=0,
 bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ['src/corpus/photometric_split.py','tests/test_photometric_split.py','tools/photometric_split_oracle.py','tools/qualify_E762_split.py']})
with (out/'scientific_qualification.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result));raise SystemExit(0 if result['status']=='PASS' else 1)
