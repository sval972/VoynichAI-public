"""Finite source-free math and original numerical caps; no native pilot."""
import sys,time,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.count_style_coupling import gamma_logs
from tools.E1144_oracle import tails
assert not (R/'results/E1144/v1').exists();suite=unittest.defaultTestLoader.discover('tests',pattern='test_count_style_coupling.py');result=unittest.TextTestRunner(verbosity=2).run(suite);assert result.wasSuccessful();phases={}
for name,fn in (('producer',gamma_logs),('auditor',tails)):
    start=time.monotonic()
    for _ in range(2000):fn(82,65.)
    seconds=time.monotonic()-start;phases[name]=dict(invented_groups=2000,shape=82,unit_rate_argument=65,seconds=seconds,forecast_seconds=2+3*seconds*88/2000)
x=dict(sourcefree=True,tests=result.testsRun,phases=phases,forecast_output_bytes=88*25000+4000*88*16,native_directory_absent=True,original_metadata_reads=0,old_generated_body_reads=0,feasible=all(x['forecast_seconds']<=120 for x in phases.values()) and 88*25000+4000*88*16<=16777216)
with (R/'data/metadata/E1144_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
