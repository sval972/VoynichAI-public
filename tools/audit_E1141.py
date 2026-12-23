"""Original-row free-generation replay and exact rational positional accounting."""
import sys,time,math,json,random
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as F
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1141_io import load,gz,verify,inputs,identity,spec,seeds,VIEWS,save
from tools.E1131_sampling_oracle import SamplingOracle

def stat(line):
    ws=line.split(' ');assert len(ws)>=3 and all(ws);ls=list(map(len,ws));inside=sum(ls[1:-1]);n=len(ws)-2;top=ls[0]*n-inside
    return dict(words=len(ws),glyphs=sum(ls),first_length=ls[0],interior_total=inside,interior_count=n,numerator=top,denominator=n,D=float(F(top,n)))

def aggregate(gs):
    groups=[];ds=[];firsts=[];insides=[]
    for g,rs in sorted(gs.items()):
        d=sum((F(r['numerator'],r['denominator']) for r in rs),F(0))/len(rs);first=F(sum(r['first_length'] for r in rs),len(rs));inside=sum((F(r['interior_total'],r['interior_count']) for r in rs),F(0))/len(rs);groups.append(dict(group=g,lines=len(rs),words=sum(r['words'] for r in rs),glyphs=sum(r['glyphs'] for r in rs),D=float(d),mean_first=float(first),mean_interior=float(inside)));ds.append(d);firsts.append(first);insides.append(inside)
    return dict(groups=groups,D=float(sum(ds,F(0))/len(ds)),mean_first=float(sum(firsts,F(0))/len(firsts)),mean_interior=float(sum(insides,F(0))/len(insides)))

def near_tree(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:near_tree(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):near_tree(x,y)
    elif isinstance(a,float):assert abs(a-b)<=1e-10,(a,b)
    else:assert a==b,(a,b)

def quantile(values,p):
    xs=sorted(values);x=(len(xs)-1)*p;i=int(x);return xs[i]+(xs[min(i+1,len(xs)-1)]-xs[i])*(x-i)

def comparison(actual,cohorts):
    values=[c['D'] for c in cohorts];low=quantile(values,.025);high=quantile(values,.975);median=quantile(values,.5);obs=actual['D'];flag='UNDER' if obs>high and obs-median>.10 else ('OVER' if obs<low and median-obs>.10 else 'NOT_FLAGGED_BY_THIS_CHECK');return dict(flag=flag,D=dict(observed=obs,low=low,high=high,median=median,values=values))

def main():
    start=time.monotonic();reg=load('data/metadata/E1141_preregistration.json')
    for p in ('data/metadata/E1141_preregistration.json','data/metadata/E1141_code_freeze.json','results/E1141/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;checkpoints=0;groupstats=0;inventorychecks=0;maxdensity=0.;maxdirect=0.;maxtail=0.;maxiterations=0;configs=[]
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1141/v1/{view}';rows=inputs(view);observedrecords=gz(f'{folder}/observed_records.json.gz');assert len(observedrecords)==len(rows);actual=defaultdict(list)
        for r,stored in zip(rows,observedrecords):
            assert identity(r)=={k:stored[k] for k in identity(r)} and r['bindings']==stored['bindings'];z=stat(r['original_line']);near_tree(z,stored['position']);actual[r['group']].append(z)
        observed=aggregate(actual);near_tree(observed,load(f'{folder}/observed.json'));generated={m:[defaultdict(list) for _ in range(39)] for m in ('BASE','SYM')}
        for f in range(5):
            sp=spec(view,f,rows);oracle=SamplingOracle(sp['snapshot'],deadline)
            for rep in range(39):
                packet=gz(f'{folder}/fold{f}/cohort_{rep}.json.gz');bs,ss=seeds(vi,f,rep);assert packet['BASE_seed']==bs and packet['SYM_seed']==ss and packet['mu']==sp['mu_exact'] and packet['bindings']==sp['bindings'];rng=np.random.Generator(np.random.PCG64(bs));srng=random.Random(ss);i=0;expectedlambdas={}
                for group,identities in sp['groups'].items():
                    shared=float(rng.gamma(2.,sp['mu']/2));expectedlambdas[group]=shared
                    for source in identities:
                        r=packet['records'][i];i+=1;assert all(r[k]==v for k,v in source.items()) and r['source_bindings']==sp['source_bindings'][source['source_index']];K=3+int(rng.poisson(shared));assert K<=256 and K==r['BASE']['k'] and shared==r['lambda_draw'];x=oracle.sample(rng,K);assert x['line']==r['BASE']['line'];d=abs(x['conditional_log_probability']-r['BASE']['conditional_log_probability']);dd=abs(oracle.direct(x['line'],K)-r['BASE']['conditional_log_probability']);maxdensity=max(maxdensity,d);maxdirect=max(maxdirect,dd);assert max(d,dd)<=1e-8
                        ws=x['line'].split(' ');order=list(range(K))
                        for n in range(K,1,-1):j=srng.randrange(n);order[j],order[n-1]=order[n-1],order[j]
                        shuffled=' '.join(ws[j] for j in order);assert order==r['permutation'] and shuffled==r['SYM_line'] and Counter(shuffled.split(' '))==Counter(ws);inventorychecks+=1;a=stat(x['line']);b=stat(shuffled);near_tree(a,r['BASE_position']);near_tree(b,r['SYM_position']);assert (a['words'],a['glyphs'])==(b['words'],b['glyphs']);generated['BASE'][rep][group].append(a);generated['SYM'][rep][group].append(b);completed+=1
                        if completed%100==0:assert time.monotonic()<deadline
                assert i==len(packet['records']) and expectedlambdas==packet['group_lambdas'] and packet['BASE_rng_state_after']==rng.bit_generator.state and packet['SYM_rng_state_after']==json.loads(json.dumps(srng.getstate()));checkpoints+=1
            maxtail=max(maxtail,oracle.max_tail);maxiterations=max(maxiterations,oracle.max_iterations);print('audit',view,f,'all39pairs',round(time.monotonic()-start,2),flush=True)
        models={}
        for model in ('BASE','SYM'):
            cs=[]
            for rep,groups in enumerate(generated[model]):
                assert {g:len(rs) for g,rs in groups.items()}=={g:len(rs) for g,rs in actual.items()};z=aggregate(groups);near_tree(z,load(f'{folder}/{model}_cohort_{rep}_statistics.json'));groupstats+=len(z['groups']);cs.append(z)
            models[model]=comparison(observed,cs)
        summary=load(f'{folder}/summary.json');near_tree(models,summary['models']);near_tree(models['BASE']['D']['median']-models['SYM']['D']['median'],summary['median_difference']);configs.append(models)
    good=all(x['BASE']['flag']=='NOT_FLAGGED_BY_THIS_CHECK' and x['SYM']['flag']=='UNDER' and x['BASE']['D']['median']-x['SYM']['D']['median']>.10 for x in configs);outcome='LOCAL_CONTEXT_ONSET_CHECK_SUPPORTED' if good else 'POSITIONAL_CRITERION_NOT_MET';assert outcome==load('results/E1141/v1/summary.json')['outcome'];result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,paired_lines=completed,checkpoints=checkpoints,group_statistics=groupstats,wordbag_inventory_checks=inventorychecks,max_conditional_density_residual=maxdensity,max_direct_original_row_residual=maxdirect,max_neumann_tail=maxtail,max_neumann_iterations=maxiterations,original_generated_cohort_body_reads=0,no_production_position_module_import=True,complete_free_BASE_generation=True,not_likelihood_comparison=True);save('results/E1141/audit.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
