"""Firstword-integrated TRAIN forecasts; no source reconstruction or new fits."""
import sys,time,math,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1150_io import load,sha,verify,inputs,fold,full_tilt,VIEWS,save
from src.statistics.noninitial_projection import project,kernel,score,bootstrap,decision
from src.statistics.eligible_line import FrozenRows
from src.statistics.word_budget_sampling import ConditionalWordSampler
from src.statistics.emission_main_effect import TiltRows,sampler
from src.statistics.persistent_profiles import mixtures
from src.statistics.profile_joint_generation import count_log
MODELS=('FULL_PROFILE','EMISSION_MAIN_EFFECT')

def main():
    start=time.monotonic();reg=load('data/metadata/E1150_preregistration.json');verify(reg);assert load('data/metadata/E1150_qualification.json')['feasible'];suite=unittest.TestSuite()
    for p in ('test_word_budget_sampling.py','test_noninitial_projection.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=p))
    tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();ps=['src/statistics/noninitial_projection.py','tools/E1150_io.py','tools/E1150_oracle.py','tools/run_E1150.py','tools/audit_E1150.py','tools/qualify_E1150.py','tests/test_noninitial_projection.py','data/metadata/E1150_qualification.json','src/statistics/profile_joint_generation.py','tools/E1144_oracle.py','tools/E1142_profile_oracle.py','tools/audit_E1141.py'];save('data/metadata/E1150_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_projection=True,tests=tests.testsRun,bindings={p:sha(p) for p in ps}));out=R/'results/E1150/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;done=0;groupsdone=0;factors=0;pathchecks=0;active=None;minpath=float('inf');configs=[];kernelsdone=0
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1150/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),newfit=False,firstword='integratedallpossibilities',actual_firstword_or_ybit_or_length_given=False,original_K_charged=True,protected_or_image_or_source_rule_reads=0))
    try:
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1150/v1/{view}';(R/folder).mkdir();rows=inputs(view);by={r['source_index']:r for r in rows};gs=[]
            for f in range(5):
                active=dict(configuration=view,fold=f,stage='frozenfits/kernels');sp=fold(view,f,rows);laws={m:{} for m in MODELS};kernels={m:{} for m in MODELS};ff=f'{folder}/fold{f}';(R/ff).mkdir()
                for cls in ('A','B'):
                    laws['FULL_PROFILE'][cls]=FrozenRows(sp['profiles'][cls]);laws['EMISSION_MAIN_EFFECT'][cls]=TiltRows(sp['global_snapshot'],sp['bias_fits'][cls]);engines={'FULL_PROFILE':ConditionalWordSampler(sp['profiles'][cls]),'EMISSION_MAIN_EFFECT':sampler(laws['EMISSION_MAIN_EFFECT'][cls])}
                    for model,e in engines.items():kernels[model][cls]=kernel(e);kernelsdone+=1;budget()
                write(f'{ff}/kernels.json',dict(models=kernels,prior_A=sp['prior'],mu=sp['mu'],bindings=sp['bindings'],newfit=False))
                for group,old in sp['groups'].items():
                    results=[]
                    for source in old['records']:
                        i=source['source_index'];active=dict(configuration=view,fold=f,group=group,source_index=i,stage='tailmarginal');observed=project(by[i]['original_line']);assert observed['K']==source['K'];oldtilt=full_tilt(view,f,i);assert all(oldtilt[k]==v for k,v in source.items());components={m:{} for m in MODELS};ells={m:{} for m in MODELS};bounds={m:{} for m in MODELS}
                        for model in MODELS:
                            for cls in ('A','B'):
                                p=score(laws[model][cls],kernels[model][cls],observed['tail'],observed['K']);components[model][cls]=p;ells[model][cls]=p['conditional_tail_log_probability'];oldlp=source['component_logs'][cls] if model=='FULL_PROFILE' else oldtilt['components'][cls]['conditional_spelling_log_probability'];gap=p['conditional_tail_log_probability']-oldlp;assert gap>=-1e-8;bounds[model][cls]=dict(original_full_path_conditional_log_probability=oldlp,marginal_minus_fullpath_log_probability=gap);minpath=min(minpath,gap);pathchecks+=1;factors+=len(p['events'])+1
                        identity={k:source[k] for k in ('source_index','locus','page','group','fold')};z=dict(**identity,**observed,components=components,component_log_probabilities=ells,path_bounds_sanity_ONLY=bounds,original_bindings=source['bindings'],firstword_spelling_or_length_input=False);write(f'{ff}/prediction_{i}.json.gz',z,True);results.append(z);done+=1;active=None
                        if done%25==0:budget()
                    common=count_log([r['K'] for r in results],sp['mu']);conditional={m:mixtures([r['component_log_probabilities'][m] for r in results],sp['prior'])['GROUP_STYLE'] for m in MODELS};full={m:common+lp for m,lp in conditional.items()};gain=(full['FULL_PROFILE']-full['EMISSION_MAIN_EFFECT'])/math.log(2);z=dict(group=group,fold=f,lines=len(results),observed_glyphs=sum(r['observed_glyphs'] for r in results),source_indices=[r['source_index'] for r in results],prior_A=sp['prior'],mu=sp['mu'],common_count_log_probability=common,conditional_group_log_probabilities=conditional,full_observed_record_log_probabilities=full,gain_bits=gain);write(f'{folder}/group_{group}.json',z);gs.append(z);groupsdone+=1;budget()
                print(view,f,'marginalkernels/lines',kernelsdone,done,round(time.monotonic()-start,2),flush=True)
            gs.sort(key=lambda g:g['group']);b=bootstrap(gs,1150000+vi);write(f'{folder}/bootstrap.json',b);write(f'{folder}/summary.json',dict(configuration=view,groups=len(gs),lines=len(rows),observed_glyphs=sum(g['observed_glyphs'] for g in gs),summary=b['summary']));configs.append(b['summary'])
        outcome=decision(configs);write('results/E1150/v1/summary.json',dict(outcome=outcome,configurations=configs));write('results/E1150/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,lines=done,groups=groupsdone,frozen_model_kernels=kernelsdone,event_factors_including_arrivals=factors,path_bound_checks=pathchecks,min_marginal_minus_fullpath_log_probability=minpath,newfit=False,output_bytes=nbytes));budget();save('results/E1150/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1150complete',outcome,done,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:write('results/E1150/v1/original_active_partial.json.gz',dict(**active,error=dict(type=type(e).__name__,message=str(e))),True)
        write('results/E1150/v1/FAILED.json',dict(outcome='UNASSESSABLE',type=type(e).__name__,message=str(e),lines=done,kernels=kernelsdone,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
