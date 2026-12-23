import sys,time,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import load,sha,write,gz,models
from src.statistics.continuous_line import ContinuousLine
from src.statistics.word_budget_sampling import ConditionalWordSampler
from tools.E1131_sampling_oracle import SamplingOracle
from src.statistics.full_line_carry import count_table
from tools.E1153_oracle import count_table as other_table

def main():
    test=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_full_line_carry.py'));assert test.wasSuccessful()
    gs=tuple('abcdefghijklmnopqrstuvxyz');snap=ContinuousLine([' '.join(gs[i:]+gs[:i]) for i in (0,7,13)],gs).lm.snapshot();timings={}
    for phase in ('producer','auditor'):
        t=time.monotonic();engine=ConditionalWordSampler(snap) if phase=='producer' else SamplingOracle(snap,time.monotonic()+750);table=(count_table if phase=='producer' else other_table)(engine);elapsed=time.monotonic()-t;forecast=elapsed*30+30;timings[phase]=dict(seconds=elapsed,forecast_seconds=forecast,passed=forecast<750,dimension_glyphs=25,maximum_K=64,count_coefficients=1664)
    write('data/metadata/E1153_qualification.json',dict(timings=timings,feasible=all(x['passed'] for x in timings.values()),invented_source_free=True,tests=test.testsRun));assert all(x['passed'] for x in timings.values()),'Cost failure; no native/repair'
    fit={};bindings={};manifest=load('results/E1134/manifest.json')['bindings']
    for view in ('ZL_EVA','IT_EVA'):
        fit[view]={}
        for j in range(5):
            p=f'results/E1124/v1/{view}/model_fold{j}.json.gz';assert sha(p)==load('data/metadata/E1151_model_freeze.json')['bindings'][p];fit[view][str(j)]=gz(p)['fit_groups'];bindings[p]=sha(p)
        p=f'results/E1134/v1/{view}/frame.json.gz';bindings[p]=manifest[p] # metadata SHA only; body first opened in native
    ps=['experiments/E1153_FULL_LINE_CARRY_PROTOCOL.md','src/statistics/full_line_carry.py','tools/E1153_oracle.py','tools/E1153_work.py','tools/prepare_E1153.py','tests/test_full_line_carry.py','data/metadata/E1153_qualification.json','data/metadata/folio_split.json','data/metadata/E1151_model_freeze.json','results/E1151_preparation/TRAIN_models.json.gz','results/E1134/manifest.json','logs/research_run_20261026/E1153_ZL_EVA_history.json','logs/research_run_20261026/E1153_IT_EVA_history.json','src/statistics/word_budget_sampling.py','tools/E1131_sampling_oracle.py','src/statistics/eligible_line.py','tools/E1124_line_oracle.py','src/statistics/persistent_profiles.py','tools/E1142_profile_oracle.py','src/statistics/profile_joint_generation.py','tools/E1144_oracle.py','tools/audit_E1141.py','src/statistics/noninitial_projection.py']
    bindings.update({p:sha(p) for p in ps});write('data/metadata/E1153_preregistration.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_frame_and_effects=True,bindings=bindings,fit_groups=fit,phase_seconds=900,output_cap_bytes=128*1024**2,primary_margin_bits_per_glyph=.005));print('E1153registered',timings,flush=True)
if __name__=='__main__':main()
