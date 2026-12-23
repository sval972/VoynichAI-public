"""Independent complete provided-K/source identity/spelling/denominator replay."""
import sys,time,json
from pathlib import Path
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1132_inputs import load,gz,verify,records,inputs,VIEWS,seed
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1126_collision_oracle import independent_cohort,independent_comparison
from src.statistics.continuous_line import render
def main():
    start=time.monotonic();reg=load('data/metadata/E1132_preregistration.json')
    for p in ('data/metadata/E1132_preregistration.json','data/metadata/E1132_code_freeze.json','results/E1132/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;checkpoints=0;groupstats=0;maxdensity=0.;maxdirect=0.;flags=[];denominator_checks=0
    for vi,view in enumerate(VIEWS):
        rows=records(view,load('results/E1122/manifest.json'));by={r['source_index']:r for r in rows};observed_lines=defaultdict(list)
        for r in rows:observed_lines[r['group']].append(''.join(render(r['stream'],r['cuts'])))
        observed=independent_cohort(observed_lines);folder=f'results/E1132/v1/{view}';assert observed==load(f'{folder}/observed.json');generated=[defaultdict(list) for _ in range(39)]
        for fold in range(5):
            spec=inputs(view,fold,rows);oracle=SamplingOracle(spec['snapshot'],deadline)
            for rep in range(39):
                packet=gz(f'{folder}/fold{fold}/cohort_{rep}.json.gz');assert packet['provided_word_counts'] and not packet['complete_free_generation'];assert packet['seed']==seed(vi,fold,rep) and packet['bindings']==spec['bindings']
                rng=np.random.Generator(np.random.PCG64(packet['seed']));i=0
                for group,rs in spec['groups'].items():
                    for identity in rs:
                        r=packet['records'][i];i+=1;assert all(r[k]==v for k,v in identity.items());original=by[r['source_index']];k=1+len(original['cuts']);assert r['provided_word_count']==k and 'k' not in r
                        x=oracle.sample(rng,k);assert x['line']==r['line'] and len(x['line'].split(' '))==k
                        d=abs(x['conditional_log_probability']-r['conditional_log_probability']);dd=abs(oracle.direct(x['line'],k)-r['conditional_log_probability']);assert max(d,dd)<=1e-8;maxdensity=max(maxdensity,d);maxdirect=max(maxdirect,dd)
                        generated[rep][group].append(x['line']);completed+=1
                        if completed%100==0:assert time.monotonic()<deadline,'900secondauditcap'
                assert i==len(packet['records']) and rng.bit_generator.state==packet['rng_state_after'];checkpoints+=1
            print('audit',view,fold,round(time.monotonic()-start,2),flush=True)
        cs=[]
        for rep,lines in enumerate(generated):
            c=independent_cohort(lines);assert c==load(f'{folder}/cohort_{rep}_statistics.json');cs.append(c);groupstats+=len(c['groups']);a={r['group']:r for r in observed['groups']};b={r['group']:r for r in c['groups']};assert a.keys()==b.keys()
            for g in a:
                assert all(a[g][k]==b[g][k] for k in ('lines','words','all_pairs'));denominator_checks+=1
        comparison=independent_comparison(observed,cs);assert comparison==load(f'{folder}/summary.json')['comparison'];flags.append(comparison['flag'])
    expected='SAME_DIRECTION_MISMATCH_'+flags[0] if flags[0]==flags[1] and flags[0] in ('UNDER','OVER') else 'NO_SAME_DIRECTION_MISMATCH';assert expected==load('results/E1132/v1/summary.json')['outcome']
    result=dict(audit='PASS',outcome=expected,provided_word_counts=True,complete_free_generation=False,seconds=time.monotonic()-start,completed_lines=completed,checkpoints=checkpoints,group_statistics=groupstats,exact_original_denominator_checks=denominator_checks,max_density_residual=maxdensity,max_direct_residual=maxdirect,no_production_sampler_import=True)
    with (R/'results/E1132/audit.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
