"""Source-free uniformity/conservation checks and fixed same-size cost gate."""
import sys,json,time,random,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.local_typeclass import LocalTypeclass
from tools.E1136_inputs import load,verify
reg=load('data/metadata/E1137_preregistration.json');verify(reg);assert not (R/'results/E1137/v1').exists()
tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_local_typeclass.py'));assert tests.wasSuccessful()
line=('aabaacaa '*5).strip();t=time.monotonic()
for _ in range(2257):p=LocalTypeclass(line);p.mobility()
build=time.monotonic()-t;t=time.monotonic();rng=random.Random(1137)
for _ in range(4000):p.sample(rng)
draw=time.monotonic()-t;forecast=1.5*(build+draw*88023/4000);bytes_forecast=88023*(len(line)*10+180)
x=dict(sourcefree=True,tests=tests.testsRun,synthetic_line=line,plan_builds=2257,draws=4000,build_seconds=build,draw_seconds=draw,forecast_seconds=forecast,forecast_output_bytes=bytes_forecast,native_directory_absent=True,feasible=forecast<=750 and bytes_forecast<=reg['output_cap_bytes'])
with (R/'data/metadata/E1137_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
