"""One fixed wrap versus count-cut generation; every word/short line retained."""
import sys,time,math,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1145_io import load,sha,verify,inputs,identity,spec,observed,VIEWS,save
from src.statistics.word_wrap_position import MODELS,width,seeds,generate,aggregate,compare,decision
from src.statistics.word_budget_sampling import ConditionalWordSampler,BudgetCensor
from tools.audit_E1141 import near_tree

def main():
    start=time.monotonic();reg=load('data/metadata/E1145_preregistration.json');verify(reg);assert load('data/metadata/E1145_qualification.json')['feasible'];suite=unittest.TestSuite()
    for p in ('test_word_budget_sampling.py','test_word_wrap_position.py'):suite.addTests(unittest.defaultTestLoader.discover('tests',pattern=p))
    tests=unittest.TextTestRunner(verbosity=2).run(suite);assert tests.wasSuccessful();ps=['src/statistics/word_wrap_position.py','tools/E1145_io.py','tools/E1145_oracle.py','tools/run_E1145.py','tools/audit_E1145.py','tools/qualify_E1145.py','tests/test_word_wrap_position.py','data/metadata/E1145_qualification.json','tools/E1136_inputs.py'];save('data/metadata/E1145_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_fit_widths_cohorts=True,tests=tests.testsRun,bindings={p:sha(p) for p in ps}));out=R/'results/E1145/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;completed=0;checkpoints=0;active=None;proposals=0;short=0;oversized=0;prefixchecks=0;prefixwords=0;maxdensity=0.;maxmass=0.;configs=[]
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1145/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),new_spelling_fit=False,word_law='immutable GLOBAL conditionalK1 IID at allpositions',width_fit='ceil otherfold mean typed line+spaces',observed_counts_lengths_firstwords_not_given=True,selected_line_cohorts=True,all_shortlines_saved=True,wrap_marginal_likelihood_not_computed=True))
    try:
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1145/v1/{view}';(R/folder).mkdir();rows=inputs(view);actual=defaultdict(list)
            for r in rows:actual[r['group']].append(r['original_line'])
            obs=aggregate(actual);near_tree(obs,observed(view));write(f'{folder}/observed.json',obs);generated={m:[defaultdict(list) for _ in range(39)] for m in MODELS}
            for f in range(5):
                sp=spec(view,f,rows);w=width(sp['fit']);W=w['W'];engine=ConditionalWordSampler(sp['snapshot']);ff=f'{folder}/fold{f}';(R/ff).mkdir();write(f'{ff}/width.json',dict(**w,bindings=sp['bindings']));budget()
                for rep in range(39):
                    groups={};packet=dict(configuration=view,fold=f,rep=rep,W=W,mu=sp['mu_exact'],bindings=sp['bindings'],groups=groups);active=packet
                    for rank,(group,identities) in enumerate(sp['groups'].items()):
                        cs,qs=seeds(vi,f,rep,rank);crng=np.random.Generator(np.random.PCG64(cs));before=crng.bit_generator.state;lam=float(crng.gamma(2.,sp['mu']/2));ks=[3+int(crng.poisson(lam)) for r in identities];entry=dict(count_seed=cs,word_seed=qs,count_rng_before=before,count_rng_after=crng.bit_generator.state,lambda_draw=lam,AMOUNT_K=ks,source_bindings={str(r['source_index']):sp['source_bindings'][r['source_index']] for r in identities},models={});groups[group]=entry
                        for model in MODELS:
                            trace={};entry['models'][model]=trace;rng=np.random.Generator(np.random.PCG64(qs));generate(engine,rng,identities,W,model,ks if model=='AMOUNT_CUT' else None,trace,budget)
                            for p in trace['proposals']:
                                d=abs(engine.log_probability(p['line'],1)-p['conditional_log_probability']);maxdensity=max(maxdensity,d);assert d<=1e-8;assert p['k']==1 and ' ' not in p['line'];proposals+=1
                            short+=len(trace['short']);oversized+=sum(len(p['line'])>W for p in trace['proposals']);assert len(trace['kept'])==len(identities)
                            for source,row in zip(identities,trace['kept']):
                                assert source==row['identity'] and len(row['line'].split(' '))>=3;generated[model][rep][group].append(row['line']);completed+=1
                        a,b=[entry['models'][m]['proposals'] for m in MODELS];n=min(len(a),len(b));assert a[:n]==b[:n];prefixchecks+=1;prefixwords+=n;budget()
                    write(f'{ff}/cohort_{rep}.json.gz',packet,True);checkpoints+=1;active=None;budget()
                maxmass=max(maxmass,engine.max_transition_residual);print(view,f,'W',W,'all39cutpairs',round(time.monotonic()-start,2),flush=True)
            models={}
            for model in MODELS:
                cs=[]
                for rep,groups in enumerate(generated[model]):
                    assert {g:len(rs) for g,rs in groups.items()}=={g:len(rs) for g,rs in actual.items()};c=aggregate(groups);write(f'{folder}/{model}_cohort_{rep}_statistics.json',c);cs.append(c)
                models[model]=compare(obs,cs)
            write(f'{folder}/summary.json',dict(configuration=view,models=models));configs.append(models)
        outcome=decision(configs);write('results/E1145/v1/summary.json',dict(outcome=outcome,configurations=configs,selected_line_cohorts=True,wrap_marginal_likelihood_not_computed=True));write('results/E1145/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,model_lines=completed,paired_line_opportunities=completed//2,checkpoints=checkpoints,word_proposals=proposals,short_lines=short,oversized_word_proposals=oversized,group_prefix_checks=prefixchecks,shared_prefix_word_checks=prefixwords,max_word_density_residual=maxdensity,max_transition_residual=maxmass,output_bytes=nbytes));budget();save('results/E1145/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1145complete',outcome,completed,checkpoints,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:active['error']=e.record() if isinstance(e,BudgetCensor) else dict(type=type(e).__name__,message=str(e));write('results/E1145/v1/original_active_partial.json.gz',active,True)
        write('results/E1145/v1/FAILED.json',dict(outcome='UNASSESSABLE',type=type(e).__name__,message=str(e),model_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
