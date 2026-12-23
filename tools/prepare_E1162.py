"""Actual outside-fold means/invented counts; no new query-frame checksum/read."""
import sys,time,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1162_io import *
from src.statistics import uncertain_line_counts as u
from src.statistics import count_cohort_calibration as prod
from tools import E1160_oracle as other
from tools.audit_E1141 import near_tree

def main():
    assert not (R/REG).exists() and not (R/'results/E1162/v1').exists();suite=unittest.TestSuite()
    for pattern in ('test_count_cohort_calibration.py','test_uncertain_line_counts.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
    test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful();mu=load('data/metadata/E1160_preregistration.json')['mu_by_view_fold']['ZL_EVA'];scope=load('data/metadata/E1152_preregistration.json')['scope'];base=[dict(group=f'invented_{i:02}',fold=i%5,n=8+(i*7)%19,S=(8+(i*7)%19)*(4+2*(i%4))+(i*i)%13,old_count_log_probability=-1000.) for i in range(41)];timings={};outputs={}
    for name,audit,engine in [('producer',False,prod),('auditor',True,other)]:
        engine.term.cache_clear();t=time.monotonic();outputs[name]=[]
        def gate():
            if time.monotonic()-t>240:raise TimeoutError('Invented-only240s admission gate')
        try:
            for j in range(2):
                gs=[dict(g,S=g['S']+(g['n']//2 if j else 0)) for g in base];outputs[name].append(u.bootstrap(gs,mu,1162999,audit,gate))
        except BaseException as e:
            write('data/metadata/E1162_qualification_original_partial.json',dict(type=type(e).__name__,message=str(e),phase=name,seconds=time.monotonic()-t,query_reads_or_hashes=0,original_partial=True,native_absent=True));raise
        timings[name]=time.monotonic()-t;gate();print(name,'actualmu/inventedcounts paired forecast',round(timings[name],3),flush=True)
    near_tree(outputs['producer'],outputs['auditor']);write('data/metadata/E1162_qualification.json',dict(tests=test.testsRun,feasible=True,actual_frozen_TRAIN_mu_invented_counts=True,query_reads_or_hashes=0,phase_forecasts_seconds=timings,admission_seconds=240,hard_seconds=300))
    protocol='experiments/E1162_UNCERTAIN_LINE_COUNT_PROTOCOL.md';code=['src/statistics/uncertain_line_counts.py','tools/E1162_io.py','tools/E1162_work.py','tools/prepare_E1162.py','tests/test_uncertain_line_counts.py','tests/test_count_cohort_calibration.py','src/statistics/count_cohort_calibration.py','tools/E1160_oracle.py','tools/E1151_io.py','tools/audit_E1141.py'];write('data/metadata/E1162_code_freeze.json',dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_new_query_read=True))
    meta=[protocol,'data/metadata/E1162_code_freeze.json','data/metadata/E1162_qualification.json','data/metadata/folio_split.json','data/metadata/E1152_preregistration.json','data/metadata/E1160_preregistration.json','results/E1152/manifest.json','results/E1152/production_output_freeze.json','results/E1152/audit.json','results/E1160/manifest.json','reports/E1152_SPACING_ROBUSTNESS_REPORT.md','logs/research_run_20261026/E1162_frame_history.json'];bindings={p:sha(p) for p in meta};bindings.update({p:sha(p) for p in code});write(REG,dict(utc=datetime.now(timezone.utc).isoformat(),before_query_frame_read_or_checksum=True,sources={SOURCE:HASH},producer_passes_per_file=1,auditor_passes_per_file=1,bindings=bindings,mu_by_fold=mu,scope=scope,phase_seconds=300,output_cap_bytes=32*1024**2,newfit=False,no_old_E1152_verify_or_E030_access=True));authorize();print('E1162READY new query frame unopened/unhashed',flush=True)
if __name__=='__main__':main()
