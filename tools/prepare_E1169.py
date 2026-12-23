"""Actual frozen TRAINparameters/invented opportunities, never query text or scores."""
import sys,time,math,json,unittest,ast
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction as F
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1169_io import *
from src.statistics.word_budget_sampling import ConditionalWordSampler,draw_k,BudgetCensor
from tools.E1131_sampling_oracle import SamplingOracle
from src.statistics.budgeted_local_reinforcement import Writer
from tools.budgeted_reinforcement_oracle import Writer as OtherWriter
from src.statistics.reinforcement_evaluation import near

def main():
    assert not (R/REG).exists() and not (R/'results/E1169/v1').exists()
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_budgeted_local_reinforcement.py'));assert test.wasSuccessful();ast.parse((R/'tools/E1169_work.py').read_text())
    check(load('data/metadata/E1151_model_freeze.json')['bindings']);bundle=models();specs=[]
    for view in ('ZL_EVA','IT_EVA'):
        for f in bundle[view]:
            for c in ('A','B'):specs.append(dict(view=view,fold=f['fold'],cls=c,snapshot=f['profiles'][c],mu=f['mu'],count64=f['kernels']['models']['FULL_PROFILE'][c]['word_count_log_probabilities'][64]))
    assert len(specs)==20;plans=[]
    for i,sp in enumerate(specs):
        rng=np.random.Generator(np.random.PCG64(116999900+i));ks=[];lam=[]
        for g in range(10):
            value=float(rng.gamma(2.,float(F(sp['mu']))/2));lam.append(value)
            for _ in range(10):ks.append(draw_k(rng,float(F(sp['mu'])),value)[1])
        plans.append(dict(profile_index=i,view=sp['view'],fold=sp['fold'],cls=sp['cls'],lambda_draws=lam,K=ks,count_rng_after=rng.bit_generator.state))
    timings={};benchmarks={};max_replay=0.
    try:
        for name,audit in [('producer',False),('auditor',True)]:
            start=time.monotonic();engines=[]
            for i,sp in enumerate(specs):
                e=SamplingOracle(sp['snapshot'],start+750) if audit else ConditionalWordSampler(sp['snapshot']);e.ensure(max(64,max(plans[i]['K'])));assert abs(e.word_log(64)-sp['count64'])<=1e-8;engines.append(e)
                if i%4==3:print(name,'qualified harmonic engines',i+1,round(time.monotonic()-start,2),flush=True)
            build=time.monotonic()-start;pathstart=time.monotonic();records=[]
            for i,e in enumerate(engines):
                result=dict(profile_index=i,models={})
                for mode,base in [('LINE',117999900),('WORD',118999900)]:
                    rng=np.random.Generator(np.random.PCG64(base+i));writer=(OtherWriter if audit else Writer)(e,mode);rs=[]
                    for k in plans[i]['K']:
                        x=writer.sample(rng,k);score=writer.score(x['line'],k);assert abs(x['conditional_log_probability']-score['conditional_log_probability'])<=1e-8
                        rs.append(dict(sample=x,rescored_conditional_log_probability=score['conditional_log_probability']))
                    result['models'][mode]=dict(records=rs,rng_after=rng.bit_generator.state)
                records.append(result)
                if i%4==3:print(name,'invented-profile pairs',i+1,round(time.monotonic()-pathstart,2),flush=True)
            paths=time.monotonic()-pathstart;forecast=1.5*(build+paths*(176046+9028)/4000+10);timings[name]=dict(engine_build_and_64_harmonics_seconds=build,sample_and_rescore_4000_seconds=paths,forecast_seconds=forecast)
            benchmarks[name]=records;write(f'results/E1169_preparation/{name}_invented_records.json.gz',dict(actual_TRAIN_parameters_invented_opportunities=True,native_query_reads_or_hashes=0,plans=plans,records=records),True)
            print(name,'full projected phase seconds',round(forecast,3),flush=True)
        near(benchmarks['producer'],benchmarks['auditor'])
        for a,b in zip(benchmarks['producer'],benchmarks['auditor']):
            for mode in ('LINE','WORD'):
                assert a['models'][mode]['rng_after']==b['models'][mode]['rng_after']
                for x,y in zip(a['models'][mode]['records'],b['models'][mode]['records']):assert x['sample']['line']==y['sample']['line'];max_replay=max(max_replay,abs(x['sample']['conditional_log_probability']-y['sample']['conditional_log_probability']))
    except BaseException as e:
        write('data/metadata/E1169_qualification_original_partial.json',dict(type=type(e).__name__,message=str(e),censor=e.record() if isinstance(e,BudgetCensor) else None,original_partial=True,native_query_reads_or_hashes=0,completed_forecasts=timings));raise
    # Prior analogous176046line study used39.88MB; fixed conservative per-record forecast.
    size=176046*600+2257*2048+4*1024**2;feasible=all(t['forecast_seconds']<=750 for t in timings.values()) and size<=128*1024**2
    write('data/metadata/E1169_qualification.json',dict(tests=test.testsRun,feasible=feasible,actual_frozen_TRAIN_parameters_invented_opportunities=True,profiles=20,model_strings=4000,timings=timings,forecast_output_bytes=size,max_independent_log_residual=max_replay,native_query_reads_or_hashes=0,admission_seconds=750,hard_seconds=900))
    if not feasible:print('E1169PARKED_COST nativeabsent/no query frames hashed or read',flush=True);return
    protocol='experiments/E1169_BUDGETED_LOCAL_REINFORCEMENT_PROTOCOL.md';code=['src/statistics/budgeted_local_reinforcement.py','tools/budgeted_reinforcement_oracle.py','src/statistics/reinforcement_evaluation.py','tools/E1169_io.py','tools/E1169_work.py','tools/prepare_E1169.py','tests/test_budgeted_local_reinforcement.py','src/statistics/word_budget_sampling.py','tools/E1131_sampling_oracle.py','tools/E1128_count_oracle.py','src/statistics/eligible_line.py','src/statistics/productive_q_words.py','src/statistics/cross_line_collision.py','tools/E1126_collision_oracle.py','src/statistics/free_positional_adequacy.py','src/statistics/persistent_profiles.py','tools/E1142_profile_oracle.py','src/statistics/profile_joint_generation.py','tools/E1144_oracle.py','tools/E1151_io.py','tools/audit_E1141.py']
    write('data/metadata/E1169_code_freeze.json',dict(bindings={p:sha(p) for p in code},tests=test.testsRun,before_query_frame_hash_read=True))
    meta=[protocol,'data/metadata/E1169_code_freeze.json','data/metadata/E1169_qualification.json','data/metadata/E1169_prefreeze_B_fixture_correction.json','logs/research_run_20261026/E1169_initial_B_fixture_test.py','data/metadata/folio_split.json','data/metadata/E1151_model_freeze.json','data/metadata/E1153_preregistration.json','data/metadata/E1165_exposure_log.json','data/metadata/E1166_exposure_log.json','results/E1165/production_output_freeze.json','results/E1168/manifest.json','reports/E1138_PREFIX_GLYPH_TRANSFER_REPORT.md','reports/E1168_UNCERTAIN_LOCAL_POSITION_REPORT.md','logs/research_run_20261026/E1169_ZL_frame_history.json','logs/research_run_20261026/E1169_IT_frame_history.json','results/E1169_preparation/producer_invented_records.json.gz','results/E1169_preparation/auditor_invented_records.json.gz']
    bindings={p:sha(p) for p in meta+code};bindings.update(load('data/metadata/E1151_model_freeze.json')['bindings'])
    write(REG,dict(utc=datetime.now(timezone.utc).isoformat(),before_query_frame_body_or_hash=True,sources=SOURCES,producer_passes_per_file=1,auditor_passes_per_file=1,bindings=bindings,fit_groups=load('data/metadata/E1153_preregistration.json')['fit_groups'],phase_seconds=900,output_cap_bytes=128*1024**2,no_supplied_prefix_or_old_E1138_input=True,old_scopes_and_results_unchanged=True))
    authorize();print('E1169READY complete joint study/new query frames unopened-unhashed',flush=True)
if __name__=='__main__':main()
