"""Single-use fresh complete profile cohorts, paired solely by generated counts."""
import sys,time,math,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1143_io import load,sha,verify,inputs,identity,spec,seeds,VIEWS,save,pinned_observed
from src.statistics.word_budget_sampling import ConditionalWordSampler,BudgetCensor
from src.statistics.profile_joint_generation import MODELS,counts,densities,statistics,compare,decision
from tools.audit_E1141 import near_tree

def main():
    start=time.monotonic();reg=load('data/metadata/E1143_preregistration.json');verify(reg);assert load('data/metadata/E1143_qualification.json')['feasible'];suite=unittest.TestSuite()
    for p in ('test_word_budget_sampling.py','test_profile_joint_generation.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=p))
    tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful()
    ps=['src/statistics/profile_joint_generation.py','tools/E1143_io.py','tools/run_E1143.py','tools/audit_E1143.py','tools/qualify_E1143.py','tests/test_profile_joint_generation.py','data/metadata/E1143_qualification.json','tools/E1137_io.py','tools/E1136_inputs.py','tools/E1142_profile_oracle.py','tools/audit_E1141.py']
    save('data/metadata/E1143_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_fresh_native=True,tests=tests.testsRun,bindings={p:sha(p) for p in ps}));out=R/'results/E1143/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;completed=0;checkpoints=0;active=None;maxdensity=0.;maxmass=0.;groupdensities=0
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1143/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),complete_free_generation=True,actual_counts_letters_not_given=True,newfit=False,metadata_reads=0,old_generated_body_reads=0))
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1143/v1/{view}';(R/folder).mkdir();rows=inputs(view);actual=defaultdict(list)
            for r in rows:actual[r['group']].append(r['original_line'])
            observed=statistics(actual);near_tree(observed,pinned_observed(view));write(f'{folder}/observed.json',observed);generated={m:[defaultdict(list) for _ in range(39)] for m in MODELS}
            for f in range(5):
                sp=spec(view,f,rows);engines={c:ConditionalWordSampler(sp['profiles'][c]) for c in ('A','B')};ff=f'{folder}/fold{f}';(R/ff).mkdir();prior=float(__import__('fractions').Fraction(sp['prior']))
                for rep in range(39):
                    ss=seeds(vi,f,rep);crng=np.random.Generator(np.random.PCG64(ss[0]));cs=counts(crng,sp['groups'],sp['mu_exact']);packet=dict(configuration=view,fold=f,rep=rep,seeds=ss,mu=sp['mu_exact'],prior_A=sp['prior'],bindings=sp['bindings'],counts=cs,count_rng_after=crng.bit_generator.state,models={});active=packet
                    for mi,model in enumerate(MODELS):
                        rng=np.random.Generator(np.random.PCG64(ss[mi+1]));groups={};packet['models'][model]=dict(groups=groups)
                        for group,identities in sp['groups'].items():
                            gbefore=rng.bit_generator.state;gclass=('A' if rng.random()<prior else 'B') if model=='GROUP_STYLE' else None;rs=[];entry=dict(rng_before=gbefore,group_class=gclass,records=rs);groups[group]=entry
                            for r,K in zip(identities,cs[group]['K']):
                                active['current']=dict(model=model,identity=r,K=K,rng_before=rng.bit_generator.state);before=rng.bit_generator.state;cls=gclass if gclass else ('A' if rng.random()<prior else 'B');spelling_before=rng.bit_generator.state;x=engines[cls].sample(rng,K);ells={c:engines[c].log_probability(x['line'],K) for c in ('A','B')};d=abs(x['conditional_log_probability']-ells[cls]);maxdensity=max(maxdensity,d);assert d<=1e-8
                                rs.append(dict(**r,source_bindings=sp['source_bindings'][r['source_index']],**{'class':cls},rng_before=before,rng_before_spelling=spelling_before,rng_after=rng.bit_generator.state,sample=x,component_log_probabilities=ells));generated[model][rep][group].append(x['line']);completed+=1
                                if completed%100==0:budget()
                            entry['density']=densities(rs,sp['prior'],sp['mu_exact'],model);entry['rng_after']=rng.bit_generator.state;groupdensities+=1
                        packet['models'][model]['rng_after']=rng.bit_generator.state
                    packet.pop('current',None);write(f'{ff}/cohort_{rep}.json.gz',packet,True);checkpoints+=1;active=None;budget()
                maxmass=max(maxmass,*[e.max_transition_residual for e in engines.values()]);print(view,f,'all39fresh profilepairs saved',round(time.monotonic()-start,2),flush=True)
            models={};allstats={}
            for model in MODELS:
                cs=[]
                for rep,groups in enumerate(generated[model]):
                    assert {g:len(rs) for g,rs in groups.items()}=={g:len(rs) for g,rs in actual.items()};s=statistics(groups);write(f'{folder}/{model}_cohort_{rep}_statistics.json',s);cs.append(s)
                allstats[model]=cs;models[model]=compare(observed,cs)
            for rep in range(39):
                a,b=[allstats[m][rep]['C']['groups'] for m in MODELS]
                assert all(all(x[k]==y[k] for k in ('group','lines','words','all_pairs')) for x,y in zip(a,b))
            write(f'{folder}/summary.json',dict(configuration=view,models=models));configs.append(models)
        outcome=decision(configs);write('results/E1143/v1/summary.json',dict(**outcome,configurations=configs,complete_free_generation=True,not_likelihood_comparison=True));write('results/E1143/v1/complete.json',dict(complete=True,**outcome,seconds=time.monotonic()-start,model_lines=completed,paired_lines=completed//2,checkpoints=checkpoints,group_densities=groupdensities,max_conditional_density_residual=maxdensity,max_transition_residual=maxmass,output_bytes=nbytes));budget();save('results/E1143/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1143complete',outcome,completed,checkpoints,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:
            active['error']=e.record() if isinstance(e,BudgetCensor) else dict(type=type(e).__name__,message=str(e));write('results/E1143/v1/original_active_partial.json.gz',active,True)
        write('results/E1143/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),model_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
