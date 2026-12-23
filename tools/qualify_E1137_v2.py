"""Conforming 45-character source-free cost gate; original44 receipt retained."""
import sys,json,time,random,unittest,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.local_typeclass import LocalTypeclass
assert not (R/'results/E1137/v1').exists()
tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_local_typeclass.py'));assert tests.wasSuccessful()
line=('aabaacaa '*5).strip()+'a';assert len(line)==45;t=time.monotonic()
for _ in range(2257):p=LocalTypeclass(line);p.mobility()
build=time.monotonic()-t;t=time.monotonic();rng=random.Random(1137)
for _ in range(4000):p.sample(rng)
draw=time.monotonic()-t;forecast=1.5*(build+draw*88023/4000);bytes_forecast=88023*(len(line)*10+180)
paths=['experiments/E1137_PRENATIVE_QUALIFICATION_CORRECTION.md','tools/qualify_E1137.py','data/metadata/E1137_qualification.json','tools/qualify_E1137_v2.py']
x=dict(sourcefree=True,tests=tests.testsRun,synthetic_line=line,synthetic_symbols=len(line),plan_builds=2257,draws=4000,build_seconds=build,draw_seconds=draw,forecast_seconds=forecast,forecast_output_bytes=bytes_forecast,native_directory_absent=True,original44_receipt_noncompliant_preserved=True,feasible=forecast<=750 and bytes_forecast<=134217728,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E1137_qualification_v2.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
