"""Small finite dependence controls and source-free arithmetic cost only."""
import sys,time,json,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics.page_leaf_profiles import evaluate
from tools.E1147_oracle import evaluate as independent
assert not (R/'results/E1147/v1').exists();tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_page_leaf_profiles.py'));assert tests.wasSuccessful();base=max(json.loads((R/p).read_text())['seconds'] for p in ('results/E1144/v1/complete.json','results/E1144/audit.json'));rs=[dict(page=f'p{i//2}',source_index=i,component_logs={'A':-4.-i,'B':-6.+i/2}) for i in range(4)];phases={}
for name,fn in (('producer',evaluate),('auditor',independent)):
    start=time.monotonic()
    for _ in range(2000):fn(rs,'2/3')
    seconds=time.monotonic()-start;phases[name]=dict(invented_groups=2000,lines_per_group=4,pages_per_group=2,seconds=seconds,forecast_seconds=base+3*seconds*88/2000)
x=dict(sourcefree=True,tests=tests.testsRun,old_IO_baseline_seconds=base,phases=phases,forecast_output_bytes=88*25000+4000*88*16,native_directory_absent=True,newfit=False,original_metadata_or_protected_reads=0,feasible=all(x['forecast_seconds']<=120 for x in phases.values()) and 88*25000+4000*88*16<=16777216)
with (R/'data/metadata/E1147_qualification.json').open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(x),flush=True)
