"""Actual TRAIN parameters, invented counts, then legitimate standing application."""
import sys,time,unittest,subprocess
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1161_io import *
from src.statistics.count_cohort_authority import PROJECTION
from src.statistics import count_mixture_cohort as prod
from tools import E1161_oracle as other
from tools.audit_E1141 import near_tree

def main():
    assert not (R/APPLICATION).exists() and not (R/'results/E1161/v1').exists();suite=unittest.TestSuite()
    for pat in ('test_shared_count_transport.py','test_count_cohort_calibration.py','test_count_mixture_cohort.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pat))
    test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful();bundle=models();mus={v:[f['mu'] for f in fs] for v,fs in bundle.items()};grant=load(GRANT);protocol='experiments/E1161_COUNT_COHORT_VAL_PROTOCOL.md'
    invented=[dict(group=f'invented_{i:02}',n=20+20*(i%5),S=6*(20+20*(i%5))+20*(i%3),factorial_log_probability=1000.) for i in range(17)];timings={};outputs={}
    for name,module in [('producer',prod),('auditor',other)]:
        module.term.cache_clear();t=time.monotonic();outputs[name]={}
        def gate():
            if time.monotonic()-t>750:raise TimeoutError('Invented-only cost gate; park before protected scope')
        try:
            for view in ('ZL_EVA','IT_EVA'):outputs[name][view]=module.bootstrap(invented,mus[view],1161999,gate)
        except BaseException as e:
            write('data/metadata/E1161_qualification_original_partial.json',dict(type=type(e).__name__,message=str(e),original_partial=True,phase=name,view=view,seconds=time.monotonic()-t,completed_phase_forecasts=timings,protected_reads_or_hashes=0,native_absent=True));raise
        timings[name]=time.monotonic()-t;gate();print(name,'actual TRAIN mu / invented count forecast',round(timings[name],3),flush=True)
    near_tree(outputs['producer'],outputs['auditor']);write('data/metadata/E1161_qualification.json',dict(tests=test.testsRun,feasible=True,actual_frozen_TRAIN_parameters_with_invented_counts=True,protected_reads_or_hashes=0,two_view_forecasts_seconds=timings,admission_seconds=750,hard_seconds=900))
    bindings=dict(load('data/metadata/E1151_model_freeze.json')['bindings']);bindings['data/metadata/E1151_model_freeze.json']=sha('data/metadata/E1151_model_freeze.json');write(MODEL,dict(bindings=bindings,mu_by_view=mus,newfit=False,unused_profile_parameters_only_decoded_in_preparation=True))
    code=['src/statistics/count_mixture_cohort.py','src/statistics/count_cohort_authority.py','src/statistics/count_cohort_calibration.py','tools/E1160_oracle.py','tools/E1161_io.py','tools/E1161_oracle.py','tools/E1161_work.py','tools/prepare_E1161.py','tests/test_count_mixture_cohort.py','tests/test_count_cohort_calibration.py','tests/test_shared_count_transport.py','src/statistics/shared_count_transport.py','src/statistics/shared_word_extent.py','tools/E1135_oracle.py','tools/audit_E1141.py','tools/E1151_io.py'];write(CODE,dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_protected_read=True))
    meta=[protocol,GRANT,'data/metadata/folio_split.json','data/metadata/E1161_qualification.json','results/E1160/manifest.json','reports/E1160_COUNT_COHORT_CALIBRATION_REPORT.md','reports/E1135_SHARED_COUNT_VAL_TRANSPORT_REPORT.md','reports/E1117_UNSEEN_BASE_TRANSPORT_PARTIAL_REPORT.md','reports/E1158_SHARED_RANK_VAL_REPORT.md','logs/research_run_20261026/E1161_ZL_history.json','logs/research_run_20261026/E1161_IT_history.json'];p=dict(protocol_sha256=sha(protocol),sources=grant['sources'],groups=grant['groups'],pages=grant['pages'],projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,phase_seconds=900,output_cap_bytes=32*1024**2,bindings={x:sha(x) for x in meta},protected_reads_or_hashes=0,source_history='UNKNOWN_INDEX_manual_completed_exposures_closures_reviewed');write(PREP,p)
    for args,name in [([], 'producer'),(['--audit'],'auditor')]:
        result=subprocess.run([sys.executable,'-B','-X','utf8','tools/E1161_work.py',*args],cwd=R,capture_output=True,text=True);write(f'logs/research_run_20261026/E1161_missing_application_{name}.json',dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr));assert result.returncode and 'PermissionError'in result.stderr and not (R/'results/E1161/v1').exists() and not (R/'data/metadata/E1161_preregistration.json').exists()
    app=dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',utc=datetime.now(timezone.utc).isoformat(),standing_grant_sha256=sha(GRANT),original_human_instruction=grant['human_instruction'],original_question_item_id=grant['question_item_id'],not_a_new_human_reply=True,protocol_sha256=p['protocol_sha256'],code_freeze_sha256=sha(CODE),model_freeze_sha256=sha(MODEL),projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,**{k:p[k] for k in ('sources','groups','pages')});write(APPLICATION,app);assert authorize()[1]==app
    write('results/E1161_preparation/complete.json',dict(status='READY_STANDING_AUTHORITY_APPLIED',tests=test.testsRun,protected_reads_or_hashes=0,missing_application_real_entries_refused=True,new_human_reply_or_question=False,forecasts_seconds=timings));print('E1161READY no protected read/hash; existing grant applied',flush=True)
if __name__=='__main__':main()
