"""Source-closed preparation: named TRAIN parameters, no protected file hash/open."""
import sys,time,unittest,subprocess,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import *
from src.statistics.noninitial_transport import PROJECTION,MODELS
from src.statistics.noninitial_projection import score
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from tools.E1150_oracle import score as independent_score
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle

def main():
    suite=unittest.TestSuite()
    for pattern in ('test_noninitial_projection.py','test_noninitial_transport.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=pattern))
    result=unittest.TextTestRunner(verbosity=2).run(suite);assert result.wasSuccessful()
    models={};bindings={};manifests={i:load(f'results/E{i}/manifest.json')['bindings'] for i in (1124,1142,1149,1150)}
    for view in ('ZL_EVA','IT_EVA'):
        models[view]=[]
        for j in range(5):
            paths={1124:f'results/E1124/v1/{view}/model_fold{j}.json.gz',1142:f'results/E1142/v1/{view}/fold{j}/fit.json.gz',1149:f'results/E1149/v1/{view}/fold{j}/fit.json.gz',1150:f'results/E1150/v1/{view}/fold{j}/kernels.json'}
            named={}
            for i,path in paths.items():
                assert sha(path)==manifests[i][path],path;bindings[path]=sha(path);named[i]=gz(path) if path.endswith('.gz') else load(path)
            k=named[1150];full=named[1142];tilt=named[1149];assert full['target_labels_supplied'] is False and k['prior_A']==tilt['prior_A']==full['fit']['prior_A_exact'] and k['mu']==tilt['mu'];assert named[1124]['fit_groups'] and set(named[1124]['fit_groups']).isdisjoint(load('data/metadata/shared_count_transport_preparation.json')['groups'])
            models[view].append(dict(fold=j,profiles=full['fit']['models'],global_snapshot=named[1124]['model']['lm'],bias_fits=tilt['classes'],prior_A=k['prior_A'],mu=k['mu'],kernels=k,original_parameter_bindings={path:bindings[path] for path in paths.values()},newfit=False))
    for i in manifests:bindings[f'results/E{i}/manifest.json']=sha(f'results/E{i}/manifest.json')
    target='results/E1151_preparation/TRAIN_models.json.gz';write(target,dict(models=models,bindings=bindings,parameter_only=True,protected_source_reads=0),True);write(MODEL,dict(bindings={**bindings,target:sha(target)},no_original_corpus_or_teacher_reads=True))
    timings={};maxres=0.
    for phase in ('producer','auditor'):
        t=time.monotonic();calls=0
        for view in models:
            for f in models[view]:
                for m in MODELS:
                    for c in ('A','B'):
                        law=(FrozenRows(f['profiles'][c]) if m=='FULL_PROFILE' else TiltRows(f['global_snapshot'],f['bias_fits'][c])) if phase=='producer' else (LineOracle(f['profiles'][c]) if m=='FULL_PROFILE' else TiltOracle(f['global_snapshot'],f['bias_fits'][c]));alphabet=f['global_snapshot']['alphabet'];tail=' '.join(''.join(alphabet[(i+j)%len(alphabet)] for j in range(6)) for i in range(5));kernel=f['kernels']['models'][m][c]
                        for repeat in range(5):
                            value=(score if phase=='producer' else independent_score)(law,kernel,tail,6)['conditional_tail_log_probability'];assert math.isfinite(value);calls+=1
        elapsed=time.monotonic()-t
        # 1009 lines *20 components, conservatively100tail units vs34fixture.
        forecast=elapsed/calls*(1009*20)*(100/len(tail))*1.5+30
        timings[phase]=dict(seconds=elapsed,calls=calls,fixture_tail_units=len(tail),forecast_seconds=forecast,passed=forecast<750)
    write('data/metadata/E1151_qualification.json',dict(timings=timings,feasible=all(v['passed'] for v in timings.values()),source_free_invented_tails=True,tests=result.testsRun,protected_source_reads=0));assert all(v['passed'] for v in timings.values()),'Cost qualification failed; park without rescue'
    ps=['src/statistics/noninitial_transport.py','tools/E1151_io.py','tools/E1151_oracle.py','tools/run_E1151.py','tools/audit_E1151.py','tools/prepare_E1151.py','tests/test_noninitial_transport.py','data/metadata/E1151_qualification.json','src/statistics/noninitial_projection.py','src/statistics/eligible_line.py','src/statistics/emission_main_effect.py','src/statistics/persistent_profiles.py','src/statistics/shared_count_transport.py','src/statistics/profile_joint_generation.py','src/statistics/shared_word_extent.py','tools/E1150_oracle.py','tools/E1124_line_oracle.py','tools/E1149_oracle.py','tools/E1142_profile_oracle.py','tools/E1144_oracle.py','tools/E1135_oracle.py','tools/audit_E1141.py']
    write(CODE,dict(bindings={x:sha(x) for x in ps},source_free_tests=result.testsRun))
    previous=load('data/metadata/shared_count_transport_preparation.json');protocol='experiments/PROPOSED_NONINITIAL_PROFILE_VAL_TRANSPORT.md';p=dict(protocol_sha256=sha(protocol),groups=previous['groups'],pages=previous['pages'],sources=previous['sources'],projection=PROJECTION,producer_passes_per_file=1,auditor_passes_per_file=1,phase_seconds=900,audit_seconds=900,output_cap_bytes=128*1024**2,bindings={x:sha(x) for x in [protocol,'data/metadata/folio_split.json','data/metadata/shared_count_transport_preparation.json','logs/research_run_20261026/E1151_ZL_history.json','logs/research_run_20261026/E1151_IT_history.json']},status='READY_PENDING_PROTECTED_SCOPE_AUTHORITY',protected_source_reads=0)
    write(PREP,p)
    for script in ('run_E1151.py','audit_E1151.py'):
        proc=subprocess.run([sys.executable,'-B','-X','utf8',f'tools/{script}'],cwd=R,capture_output=True,text=True);write(f'logs/research_run_20261026/E1151_missing_authority_{script}.json',dict(returncode=proc.returncode,stdout=proc.stdout,stderr=proc.stderr));assert proc.returncode and 'PermissionError' in proc.stderr and not (R/'results/E1151/v1').exists() and not (R/'data/metadata/E1151_preregistration.json').exists()
    write('results/E1151_preparation/complete.json',dict(status='READY_PENDING_PROTECTED_SCOPE_AUTHORITY',protected_source_reads=0,missing_authority_entries_refused=True,tests=result.testsRun,timings=timings));print('E1151 preparation complete',timings,flush=True)
if __name__=='__main__':main()
