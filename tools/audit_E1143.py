"""Original-row independent replay, Gamma integral and rational endpoint audit."""
import sys,time,math
from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1143_io import load,gz,verify,inputs,spec,seeds,VIEWS,save,pinned_observed
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1126_collision_oracle import independent_cohort,independent_comparison
from tools.audit_E1141 import stat,aggregate,comparison,near_tree
from tools.E1142_profile_oracle import integrated
MODELS=('GROUP_STYLE','IID_STYLE')

def statistics(groups):return dict(C=independent_cohort(groups),D=aggregate({g:[stat(x) for x in xs] for g,xs in groups.items()}))

def group_density(rs,prior,mu,model):
    beta=2/F(mu);xs=[r['sample']['k']-3 for r in rs];s=sum(xs);n=len(xs);count=math.lgamma(2+s)-math.lgamma(2)+2*math.log(float(beta))-(2+s)*math.log(float(beta+n))-math.fsum(math.lgamma(x+1) for x in xs);style=integrated([r['component_log_probabilities'] for r in rs],prior)[model]
    prior=F(prior);cl=lambda c:math.log(float(prior if c=='A' else 1-prior));path=count+math.fsum(r['component_log_probabilities'][r['class']] for r in rs)+(cl(rs[0]['class']) if model=='GROUP_STYLE' else math.fsum(cl(r['class']) for r in rs))
    assert path<=count+style+1e-8
    return dict(count_log_probability=count,integrated_style_log_probability=style,full_group_log_probability=count+style,selected_classpath_log_probability=path)

def decide(configs):
    ok=True;contrast=True
    for c in configs:
        for key,margin in (('C',.001),('D',.10)):
            z=c['GROUP_STYLE'][key];e=z['reference']['C'] if key=='C' else z['D'];ok=ok and e['observed']>=e['low'] and e['observed']<=e['high'] and abs(e['observed']-e['median'])<=margin
        contrast=contrast and c['GROUP_STYLE']['C']['flag']=='NOT_FLAGGED_BY_THIS_CHECK' and c['IID_STYLE']['C']['flag']=='UNDER' and c['GROUP_STYLE']['C']['reference']['C']['median']>c['IID_STYLE']['C']['reference']['C']['median']
    return dict(outcome='GROUP_JOINT_CALIBRATION_CRITERION_'+('MET' if ok else 'NOT_MET'),recurrence_contrast='RECURRENCE_PROFILE_CONTRAST_'+('SUPPORTED' if contrast else 'NOT_MET'))

def main():
    start=time.monotonic();reg=load('data/metadata/E1143_preregistration.json')
    for p in ('data/metadata/E1143_preregistration.json','data/metadata/E1143_code_freeze.json','results/E1143/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;checkpoints=0;groupstats=0;groupdensities=0;maxdensity=0.;maxdirect=0.;maxgroup=0.;maxtail=0.;maxiterations=0;configs=[];pairchecks=0
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1143/v1/{view}';rows=inputs(view);actual=defaultdict(list)
        for r in rows:actual[r['group']].append(r['original_line'])
        observed=statistics(actual);near_tree(observed,pinned_observed(view));near_tree(observed,load(f'{folder}/observed.json'));generated={m:[defaultdict(list) for _ in range(39)] for m in MODELS}
        for f in range(5):
            sp=spec(view,f,rows);engines={c:SamplingOracle(sp['profiles'][c],deadline) for c in ('A','B')};prior=float(F(sp['prior']))
            for rep in range(39):
                packet=gz(f'{folder}/fold{f}/cohort_{rep}.json.gz');ss=seeds(vi,f,rep);assert packet['seeds']==list(ss) and packet['mu']==sp['mu_exact'] and packet['prior_A']==sp['prior'] and packet['bindings']==sp['bindings'];crng=np.random.Generator(np.random.PCG64(ss[0]));cs={}
                for group,identities in sp['groups'].items():
                    before=crng.bit_generator.state;lam=float(crng.gamma(2.,sp['mu']/2));ks=[3+int(crng.poisson(lam)) for r in identities];cs[group]=dict(lambda_draw=lam,K=ks,rng_before=before,rng_after=crng.bit_generator.state)
                assert cs==packet['counts'] and crng.bit_generator.state==packet['count_rng_after']
                for mi,model in enumerate(MODELS):
                    rng=np.random.Generator(np.random.PCG64(ss[mi+1]));groups=packet['models'][model]['groups'];assert list(groups)==list(sp['groups'])
                    for group,identities in sp['groups'].items():
                        entry=groups[group];assert rng.bit_generator.state==entry['rng_before'];gclass=('A' if rng.random()<prior else 'B') if model=='GROUP_STYLE' else None;assert gclass==entry['group_class'];assert len(entry['records'])==len(identities)
                        for source,K,r in zip(identities,cs[group]['K'],entry['records']):
                            assert all(r[k]==v for k,v in source.items()) and r['source_bindings']==sp['source_bindings'][source['source_index']] and rng.bit_generator.state==r['rng_before'];cls=gclass if gclass else ('A' if rng.random()<prior else 'B');assert cls==r['class'] and rng.bit_generator.state==r['rng_before_spelling'] and K==r['sample']['k'] and K<=256;x=engines[cls].sample(rng,K);assert x['line']==r['sample']['line'] and rng.bit_generator.state==r['rng_after'];d=abs(x['conditional_log_probability']-r['sample']['conditional_log_probability']);maxdensity=max(maxdensity,d);assert d<=1e-8
                            for c in ('A','B'):
                                dd=abs(engines[c].direct(x['line'],K)-r['component_log_probabilities'][c]);maxdirect=max(maxdirect,dd);assert dd<=1e-8
                            assert abs(r['sample']['conditional_log_probability']-r['component_log_probabilities'][cls])<=1e-8;generated[model][rep][group].append(x['line']);completed+=1
                            if completed%100==0:assert time.monotonic()<deadline
                        expected=group_density(entry['records'],sp['prior'],sp['mu_exact'],model);maxgroup=max(maxgroup,*[abs(expected[k]-entry['density'][k]) for k in expected]);assert all(abs(expected[k]-entry['density'][k])<=1e-8 for k in expected);assert rng.bit_generator.state==entry['rng_after'];groupdensities+=1
                    assert rng.bit_generator.state==packet['models'][model]['rng_after']
                checkpoints+=1
            maxtail=max(maxtail,*[e.max_tail for e in engines.values()]);maxiterations=max(maxiterations,*[e.max_iterations for e in engines.values()]);print('audit',view,f,'all39profilepairs',round(time.monotonic()-start,2),flush=True)
        models={};allstats={}
        for model in MODELS:
            cs=[]
            for rep,groups in enumerate(generated[model]):
                assert {g:len(rs) for g,rs in groups.items()}=={g:len(rs) for g,rs in actual.items()};s=statistics(groups);near_tree(s,load(f'{folder}/{model}_cohort_{rep}_statistics.json'));groupstats+=2*len(s['C']['groups']);cs.append(s)
            allstats[model]=cs;models[model]=dict(C=independent_comparison(observed['C'],[c['C'] for c in cs]),D=comparison(observed['D'],[c['D'] for c in cs]))
        for rep in range(39):
            a,b=[allstats[m][rep]['C']['groups'] for m in MODELS]
            for x,y in zip(a,b):
                assert all(x[k]==y[k] for k in ('group','lines','words','all_pairs'));pairchecks+=1
        near_tree(models,load(f'{folder}/summary.json')['models']);configs.append(models)
    outcome=decide(configs);summary=load('results/E1143/v1/summary.json');assert all(summary[k]==v for k,v in outcome.items());near_tree(configs,summary['configurations']);result=dict(audit='PASS',**outcome,seconds=time.monotonic()-start,model_lines=completed,paired_lines=completed//2,checkpoints=checkpoints,group_statistics=groupstats,group_count_pair_checks=pairchecks,group_densities=groupdensities,max_conditional_density_residual=maxdensity,max_direct_original_row_residual=maxdirect,max_group_density_residual=maxgroup,max_neumann_tail=maxtail,max_neumann_iterations=maxiterations,metadata_reads=0,old_generated_body_reads=0,complete_free_generation=True,not_likelihood_comparison=True);save('results/E1143/audit.json',result);print(result,flush=True)
if __name__=='__main__':main()
