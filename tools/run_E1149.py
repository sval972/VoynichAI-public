"""Fit one fixed emission-main-effect rival; full profiles stay immutable."""
import sys,time,math,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1149_io import load,sha,verify,inputs,fold,VIEWS,save
from src.statistics.emission_main_effect import table,fit,TiltRows,sampler,bootstrap,decision
from src.statistics.persistent_profiles import raw_score,mixtures
from src.statistics.profile_joint_generation import count_log

def main():
    start=time.monotonic();reg=load('data/metadata/E1149_preregistration.json');verify(reg);assert load('data/metadata/E1149_qualification.json')['feasible'];suite=unittest.TestSuite()
    for p in ('test_word_budget_sampling.py','test_emission_main_effect.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=p))
    tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();ps=['src/statistics/emission_main_effect.py','tools/E1149_io.py','tools/E1149_oracle.py','tools/run_E1149.py','tools/audit_E1149.py','tools/qualify_E1149.py','tests/test_emission_main_effect.py','data/metadata/E1149_qualification.json','src/statistics/profile_joint_generation.py','tools/E1143_io.py','tools/E1144_oracle.py','tools/E1142_profile_oracle.py','tools/audit_E1141.py'];save('data/metadata/E1149_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_biasfit_scores=True,tests=tests.testsRun,bindings={p:sha(p) for p in ps}));out=R/'results/E1149/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;done=0;fitted=0;factors=0;groupsdone=0;active=None;maxbaseline=0.;maxfit=0.;configs=[];maxipf=0
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1149/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),newfit='20emissionbiasvectorsONLY',fullprofiles_frozen=True,original_metadata_or_protected_or_image_or_source_rule_reads=0,common_countlaw='exact E1129SHAREDWORD',target_labels_hidden=True))
    try:
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1149/v1/{view}';(R/folder).mkdir();rows=inputs(view);by={r['source_index']:r for r in rows};gs=[]
            for f in range(5):
                active=dict(configuration=view,fold=f,stage='frozen derived likelihood projection');sp=fold(view,f,rows);snapshot=sp['global_snapshot'];fits={};laws={};engines={};ff=f'{folder}/fold{f}';(R/ff).mkdir()
                for cls in ('A','B'):
                    active=dict(configuration=view,fold=f,stage='emissionbiasfit',current_class=cls,completed_fits=fits,bindings=sp['bindings']);fits[cls]=fit(table(snapshot,sp['profiles'][cls]),start+reg['phase_seconds']);laws[cls]=TiltRows(snapshot,fits[cls]);engines[cls]=sampler(laws[cls]);fitted+=1;maxfit=max(maxfit,fits[cls]['max_margin_residual']);maxipf=max(maxipf,fits[cls]['iterations']);budget()
                write(f'{ff}/fit.json.gz',dict(classes=fits,prior_A=sp['prior'],mu=sp['mu'],bindings=sp['bindings'],newfit='emissionbiasONLY',fullprofiles_frozen=True),True)
                for group,old in sp['groups'].items():
                    results=[]
                    for r in old['records']:
                        active=dict(configuration=view,fold=f,group=group,source_index=r['source_index'],stage='newfulltextline');line=by[r['source_index']]['original_line'];K=r['K'];assert K<=64;components={};ells={}
                        for cls in ('A','B'):
                            raw=raw_score(laws[cls],line);count=engines[cls].word_log(K);lp=raw['raw_log_probability']-count;assert lp<=1e-8;components[cls]=dict(**raw,initial_probability=str(laws[cls].first[line[0]]),word_count_log_probability=count,conditional_spelling_log_probability=lp);ells[cls]=lp;factors+=len(raw['events'])+1
                        item=dict(**r,components=components,EMISSION_component_logs=ells,fullprofile_unchanged=True);write(f'{ff}/prediction_{r["source_index"]}.json.gz',item,True);results.append(item);done+=1;active=None
                        if done%25==0:budget()
                    counts=[r['K'] for r in results];common=count_log(counts,sp['mu']);oldcond=mixtures([r['component_logs'] for r in results],sp['prior'])['GROUP_STYLE'];newcond=mixtures([r['EMISSION_component_logs'] for r in results],sp['prior'])['GROUP_STYLE'];baseline=old['baseline'];full=baseline['full_group_log_probabilities']['GROUP_STYLE'];d=max(abs(common-baseline['COMMON_count_log_probability']),abs(oldcond-baseline['mixture']['GROUP_STYLE']),abs(full-common-oldcond));maxbaseline=max(maxbaseline,d);assert d<=1e-8;emission=common+newcond;gain=(full-emission)/math.log(2);egain=(emission-baseline['full_group_log_probabilities']['GLOBAL'])/math.log(2);assert max(emission,full)<=1e-8
                    z=dict(group=group,fold=f,lines=len(results),glyphs=sum(r['glyphs'] for r in results),source_indices=[r['source_index'] for r in results],prior_A=sp['prior'],mu=sp['mu'],common_count_log_probability=common,FULL_conditional_log_probability=oldcond,EMISSION_conditional_log_probability=newcond,full_group_log_probabilities=dict(FULL_PROFILE=full,EMISSION_MAIN_EFFECT=emission,GLOBAL=baseline['full_group_log_probabilities']['GLOBAL']),gain_bits=gain,emission_over_global_bits=egain,baseline_path=old['baseline_path'],baseline_sha256=sha(old['baseline_path']));write(f'{folder}/group_{group}.json',z);gs.append(z);groupsdone+=1;budget()
                print(view,f,'biasfits/scoredlines',fitted,done,round(time.monotonic()-start,2),flush=True)
            gs.sort(key=lambda g:g['group']);b=bootstrap(gs,1149000+vi);write(f'{folder}/bootstrap.json',b);write(f'{folder}/summary.json',dict(configuration=view,groups=len(gs),lines=len(rows),summary=b['summary']));configs.append(b['summary'])
        outcome=decision(configs);write('results/E1149/v1/summary.json',dict(outcome=outcome,configurations=configs));write('results/E1149/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,bias_vectors=fitted,lines=done,groups=groupsdone,event_factors_including_initials=factors,max_old_baseline_residual=maxbaseline,max_fit_margin_residual=maxfit,max_IPF_iterations=maxipf,output_bytes=nbytes));budget();save('results/E1149/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1149complete',outcome,done,fitted,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:write('results/E1149/v1/original_active_partial.json.gz',dict(**active,error=dict(type=type(e).__name__,message=str(e))),True)
        write('results/E1149/v1/FAILED.json',dict(outcome='UNASSESSABLE',type=type(e).__name__,message=str(e),lines=done,bias_vectors=fitted,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
