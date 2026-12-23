"""Bounded source-free cohort qualification; never opens scalar query frames."""
import sys,time,math,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1160_io import *
from src.statistics import count_cohort_calibration as prod
from tools import E1160_oracle as other
from tools.audit_E1141 import near_tree

def main():
    assert not (R/REG).exists() and not (R/'results/E1160/v1').exists();test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_count_cohort_calibration.py'));assert test.wasSuccessful()
    gs=[dict(group=f'invented_{i:02}',fold=i%5,n=20+(i%5)*10,S=5*(20+(i%5)*10)+10*(i%7),old_count_log_probability=-1000.) for i in range(45)];mus={str(f):str(5+f/10) for f in range(5)};timings={};outputs={}
    for name,mod in [('producer',prod),('auditor',other)]:
        mod.term.cache_clear();start=time.monotonic();outputs[name]=mod.bootstrap(gs,mus,1160999);timings[name]=2*(time.monotonic()-start);print(name,'invented two-view forecast',round(timings[name],3),flush=True)
    near_tree(outputs['producer'],outputs['auditor']);feasible=all(t<240 for t in timings.values());write('data/metadata/E1160_qualification.json',dict(tests=test.testsRun,invented_only=True,new_query_reads_or_hashes=0,two_view_forecasts_seconds=timings,feasible=feasible,gate_seconds=240,hard_seconds=300))
    if not feasible:print('E1160PARKED_COST native absent',flush=True);return
    protocol='experiments/E1160_COUNT_COHORT_CALIBRATION_PROTOCOL.md';code=['src/statistics/count_cohort_calibration.py','tools/E1160_oracle.py','tools/E1160_io.py','tools/E1160_work.py','tools/prepare_E1160.py','tests/test_count_cohort_calibration.py','tools/E1151_io.py','tools/audit_E1141.py'];write('data/metadata/E1160_code_freeze.json',dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_scalar_frame_reads=True))
    meta=[protocol,'data/metadata/E1160_code_freeze.json','data/metadata/E1160_qualification.json','data/metadata/folio_split.json','data/metadata/E1153_preregistration.json','data/metadata/E1151_model_freeze.json','results/E1157/manifest.json','results/E1157/audit.json','results/E1129/manifest.json','reports/E1129_SHARED_WORD_EXTENT_REPORT.md','reports/E1157_LEAF_COHORT_CALIBRATION_REPORT.md','logs/research_run_20261026/E1160_ZL_history.json','logs/research_run_20261026/E1160_IT_history.json'];bindings={p:sha(p) for p in meta};bindings.update({p:sha(p) for p in code});bindings.update(load('data/metadata/E1151_model_freeze.json')['bindings']);bundle=models();mus={v:{str(f['fold']):f['mu'] for f in fs} for v,fs in bundle.items()}
    write(REG,dict(utc=datetime.now(timezone.utc).isoformat(),before_scalar_query_reads_or_checksums=True,sources=SOURCES,bindings=bindings,fit_groups=load('data/metadata/E1153_preregistration.json')['fit_groups'],mu_by_view_fold=mus,newfit=False,phase_seconds=300,output_cap_bytes=32*1024**2,producer_passes_per_file=1,auditor_passes_per_file=1,old_closed_scopes_unchanged=True));check(bindings);print('E1160READY no native query reads/hashes',flush=True)
if __name__=='__main__':main()
