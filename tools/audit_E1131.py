"""Independent count/spelling RNG replay, Neumann harmonics and collision audit."""
import sys,time,json,gzip
from pathlib import Path
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1131_inputs import load,gz,sha,verify,records,inputs,seed,MODELS,VIEWS
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1126_collision_oracle import independent_cohort,independent_comparison
from src.statistics.continuous_line import render
def main():
    start=time.monotonic();reg=load('data/metadata/E1131_preregistration.json')
    for p in ('data/metadata/E1131_preregistration.json','data/metadata/E1131_code_freeze.json','results/E1131/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;checkpoints=0;maxdensity=0.;maxdirect=0.;outcomes={m:[] for m in MODELS};allgroupstats=0;maxtail=0.;maxiter=0
    for vi,view in enumerate(VIEWS):
        rows=records(view,load('results/E1122/manifest.json'));observed_lines=defaultdict(list)
        for r in rows:observed_lines[r['group']].append(''.join(render(r['stream'],r['cuts'])))
        observed=independent_cohort(observed_lines);folder=f'results/E1131/v1/{view}';assert observed==load(f'{folder}/observed.json');generated={m:[defaultdict(list) for _ in range(39)] for m in MODELS}
        for fold in range(5):
            spec=inputs(view,fold,rows);oracle=SamplingOracle(spec['snapshot'],deadline)
            for mi,model in enumerate(MODELS):
                for rep in range(39):
                    packet=gz(f'{folder}/{model}/fold{fold}/cohort_{rep}.json.gz');assert packet['seed']==seed(vi,mi,fold,rep) and packet['mu']==spec['mu_exact'] and packet['bindings']==spec['bindings']
                    rng=np.random.Generator(np.random.PCG64(packet['seed']));i=0
                    for group,rs in spec['groups'].items():
                        shared=float(rng.gamma(2.,spec['mu']/2)) if model=='SHARED_WORD' else None
                        for identity in rs:
                            r=packet['records'][i];i+=1;assert all(r[k]==v for k,v in identity.items());lam=shared if shared is not None else float(rng.gamma(2.,spec['mu']/2));k=3+int(rng.poisson(lam));assert k==r['k'] and lam==r['lambda_draw'] and k<=256
                            x=oracle.sample(rng,k);assert x['line']==r['line'],'Exact independent spelling/seed replay'
                            d=abs(x['conditional_log_probability']-r['conditional_log_probability']);dd=abs(oracle.direct(x['line'],k)-r['conditional_log_probability']);assert max(d,dd)<=1e-8
                            maxdensity=max(maxdensity,d);maxdirect=max(maxdirect,dd);generated[model][rep][group].append(x['line']);completed+=1
                            if completed%100==0:assert time.monotonic()<deadline,'900secondauditcap'
                    assert i==len(packet['records']) and rng.bit_generator.state==packet['rng_state_after'];checkpoints+=1
                print('audit',view,model,fold,round(time.monotonic()-start,2),flush=True)
            maxtail=max(maxtail,oracle.max_tail);maxiter=max(maxiter,oracle.max_iterations)
        summary=load(f'{folder}/summary.json')
        for m in MODELS:
            cs=[]
            for rep,lines in enumerate(generated[m]):
                assert {g:len(v) for g,v in lines.items()}=={g:len(v) for g,v in observed_lines.items()};c=independent_cohort(lines);assert c==load(f'{folder}/{m}/cohort_{rep}_statistics.json');cs.append(c);allgroupstats+=len(c['groups'])
            comparison=independent_comparison(observed,cs);assert comparison==summary['models'][m];outcomes[m].append(comparison['flag'])
    expected={m:'SAME_DIRECTION_MISMATCH_'+v[0] if v[0]==v[1] and v[0] in ('UNDER','OVER') else 'NO_SAME_DIRECTION_MISMATCH' for m,v in outcomes.items()};assert expected==load('results/E1131/v1/summary.json')['model_results']
    result=dict(audit='PASS',seconds=time.monotonic()-start,completed_lines=completed,checkpoints=checkpoints,group_statistics=allgroupstats,max_density_residual=maxdensity,max_direct_residual=maxdirect,max_neumann_tail=maxtail,max_neumann_iterations=maxiter,outcomes=expected,independent_original_rows=True,no_production_sampler_import=True)
    with (R/'results/E1131/audit.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
