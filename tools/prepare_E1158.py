"""Freeze then apply the existing standing grant; no protected body/hash/pilot."""
import sys,time,unittest,subprocess
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1158_io import *
from src.statistics.invariant_shape_transport import PROJECTION

def main():
    assert not (R/APPLICATION).exists() and not (R/'results/E1158/v1').exists(),'Never rerun readiness/application/native scope'
    assert load('results/E1155/audit.json')['audit']=='PASS' and load('data/metadata/E1155_qualification.json')['feasible'];suite=unittest.TestSuite()
    for pat in ('test_invariant_wordshape.py','test_invariant_shape_transport.py','test_shared_rank_calibration.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pat))
    test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful();grant=load(GRANT);protocol='experiments/E1158_SHARED_RANK_VAL_PROTOCOL.md'
    from src.statistics import shared_rank_calibration as rank
    from tools import E1158_oracle as oracle
    invented=[dict(group=f'invented_{i:02}',observed_words=20+i,fold_class_log_probabilities=[dict(A=-float(10+i+j),B=-float(14+2*i-j)) for j in range(5)]) for i in range(17)];priors=['1/5','2/5','1/2','3/5','4/5'];timings={}
    for name,engine in [('producer',rank),('auditor',oracle)]:
        t=time.monotonic();engine.bootstrap(invented,priors,1158999);timings[name]=2*(time.monotonic()-t);assert timings[name]<120,'New scalar budget failed; park before protected data'
    write('results/E1158_preparation/scalar_cost.json',dict(invented_only=True,two_view_forecasts_seconds=timings,additional_seconds_gate=120,native_pilot=False))
    bindings=dict(load('data/metadata/E1151_model_freeze.json')['bindings']);bindings.update({x:sha(x) for x in ['data/metadata/E1151_model_freeze.json','results/E1155/audit.json','results/E1155/manifest.json','data/metadata/E1155_qualification.json']});write(MODEL,dict(bindings=bindings,newfit=False,previously_audited_firstword_and_shape_kernels=True))
    ps=['src/statistics/shared_rank_calibration.py','src/statistics/cohort_shape_calibration.py','tests/test_shared_rank_calibration.py','src/statistics/invariant_shape_transport.py','tools/E1158_io.py','tools/E1158_oracle.py','tools/E1158_work.py','tools/prepare_E1158.py','tests/test_invariant_shape_transport.py','src/statistics/invariant_wordshape.py','tools/E1155_oracle.py','tools/E1155_work.py','tests/test_invariant_wordshape.py','src/statistics/noninitial_transport.py','tools/E1151_oracle.py','tools/E1135_oracle.py','src/statistics/shared_count_transport.py','src/statistics/word_budget_sampling.py','tools/E1128_count_oracle.py','src/statistics/eligible_line.py','tools/E1124_line_oracle.py','src/statistics/persistent_profiles.py','tools/E1142_profile_oracle.py','src/statistics/profile_joint_generation.py','tools/E1144_oracle.py','tools/audit_E1141.py','tools/E1151_io.py']
    write(CODE,dict(bindings={x:sha(x) for x in ps},before_protected_source_read=True,tests=test.testsRun))
    meta=['results/E1158_preparation/scalar_cost.json','data/metadata/folio_split.json',GRANT,protocol,'logs/research_run_20261026/E1158_ZL_history.json','logs/research_run_20261026/E1158_IT_history.json','reports/E1151_NONINITIAL_PROFILE_VAL_TRANSPORT_REPORT.md','reports/E1117_UNSEEN_BASE_TRANSPORT_PARTIAL_REPORT.md','reports/E1135_SHARED_COUNT_VAL_TRANSPORT_REPORT.md','reports/E1155_INVARIANT_WORDSHAPE_REPORT.md','reports/E1156_INVARIANT_SHAPE_VAL_TRANSPORT_REPORT.md','reports/E1157_LEAF_COHORT_CALIBRATION_REPORT.md','results/E1156/manifest.json','results/E1157/manifest.json']
    prep=dict(protocol_sha256=sha(protocol),sources=grant['sources'],groups=grant['groups'],pages=grant['pages'],projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,phase_seconds=900,output_cap_bytes=128*1024**2,propagation_step_cap=500000,bindings={x:sha(x) for x in meta},source_history='UNKNOWN_INDEX_manual_exposure_and_scope_review',status='FROZEN_BEFORE_STANDING_AUTHORITY_APPLICATION',protected_reads_or_checksums=0)
    write(PREP,prep)
    # Actual main entries must refuse absent THIS frozen application despite existing grant.
    for args,name in [([], 'producer'),(['--audit'],'auditor')]:
        result=subprocess.run([sys.executable,'-B','-X','utf8','tools/E1158_work.py',*args],cwd=R,capture_output=True,text=True);write(f'logs/research_run_20261026/E1158_missing_application_{name}.json',dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr));assert result.returncode and 'PermissionError' in result.stderr and not (R/'results/E1158/v1').exists() and not (R/'data/metadata/E1158_preregistration.json').exists()
    app=dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',utc=datetime.now(timezone.utc).isoformat(),standing_grant_sha256=sha(GRANT),original_human_instruction=grant['human_instruction'],original_question_item_id=grant['question_item_id'],not_a_new_human_reply=True,protocol_sha256=prep['protocol_sha256'],code_freeze_sha256=sha(CODE),model_freeze_sha256=sha(MODEL),projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,**{k:prep[k] for k in ('sources','groups','pages')})
    write(APPLICATION,app);assert authorize()[1]==app
    q=load('data/metadata/E1155_qualification.json');write('results/E1158_preparation/complete.json',dict(status='READY_AUTHORIZED_BY_EXISTING_STANDING_GRANT',tests=test.testsRun,protected_reads_or_checksums=0,new_human_reply_or_question=False,missing_application_entry_refusals=True,reused_qualification_sha256=sha('data/metadata/E1155_qualification.json'),core_forecasts_seconds={k:v['forecast_seconds'] for k,v in q['timings'].items()},known_prior_metadata_step_forecast=385330,hard_step_cap=500000))
    print('E1158READY standing grant applied; no protected read/checksum; no new approval question',flush=True)
if __name__=='__main__':main()
