"""Original-row word replay, independent wrapping and rational positional audit."""
import sys,time,math
from pathlib import Path
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1145_io import load,gz,verify,inputs,spec,observed,VIEWS,save
from tools.E1145_oracle import generate
from tools.E1131_sampling_oracle import SamplingOracle
from tools.audit_E1141 import stat,aggregate,comparison,near_tree
MODELS=('AMOUNT_CUT','WORD_WRAP')

def statistics(groups):return aggregate({g:[stat(x) for x in xs] for g,xs in groups.items()})

def main():
    start=time.monotonic();reg=load('data/metadata/E1145_preregistration.json')
    for p in ('data/metadata/E1145_preregistration.json','data/metadata/E1145_code_freeze.json','results/E1145/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;checkpoints=0;proposals=0;short=0;oversized=0;prefixchecks=0;prefixwords=0;maxdensity=0.;maxtrace=0.;maxtail=0.;maxiterations=0;groupstats=0;configs=[]
    def budget():assert time.monotonic()<deadline,'Audit900sphasecap'
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1145/v1/{view}';rows=inputs(view);actual=defaultdict(list)
        for r in rows:actual[r['group']].append(r['original_line'])
        obs=statistics(actual);near_tree(obs,observed(view));near_tree(obs,load(f'{folder}/observed.json'));generated={m:[defaultdict(list) for _ in range(39)] for m in MODELS}
        for f in range(5):
            sp=spec(view,f,rows);fit=[r for r in rows if r['fold']!=f];total=sum(len(r['original_line']) for r in fit);W=math.ceil(total/len(fit));assert W>=3;near_tree(dict(W=W,length_sum=total,fit_lines=len(fit),fit_source_indices=[r['source_index'] for r in fit],bindings=sp['bindings']),load(f'{folder}/fold{f}/width.json'));engine=SamplingOracle(sp['snapshot'],deadline)
            for rep in range(39):
                packet=gz(f'{folder}/fold{f}/cohort_{rep}.json.gz');assert packet['W']==W and packet['mu']==sp['mu_exact'] and packet['bindings']==sp['bindings'] and list(packet['groups'])==list(sp['groups'])
                for rank,(group,ids) in enumerate(sp['groups'].items()):
                    entry=packet['groups'][group];cs=114500000+100000000*vi+1000000*f+10000*rep+10*rank;qs=cs+1;assert entry['count_seed']==cs and entry['word_seed']==qs;crng=np.random.Generator(np.random.PCG64(cs));assert crng.bit_generator.state==entry['count_rng_before'];lam=float(crng.gamma(2.,sp['mu']/2));ks=[3+int(crng.poisson(lam)) for _ in ids];assert lam==entry['lambda_draw'] and ks==entry['AMOUNT_K'] and crng.bit_generator.state==entry['count_rng_after'];assert entry['source_bindings']=={str(r['source_index']):sp['source_bindings'][r['source_index']] for r in ids}
                    for model in MODELS:
                        expected=generate(engine,np.random.Generator(np.random.PCG64(qs)),ids,W,model,ks if model=='AMOUNT_CUT' else None,budget);stored=entry['models'][model];assert expected.keys()==stored.keys()
                        for key in expected:
                            if key!='proposals':assert expected[key]==stored[key],key
                        assert len(expected['proposals'])==len(stored['proposals'])
                        for x,p in zip(expected['proposals'],stored['proposals']):
                            assert x['line']==p['line'] and x['k']==p['k']==1;d=abs(engine.direct(x['line'],1)-p['conditional_log_probability']);t=abs(x['conditional_log_probability']-p['conditional_log_probability']);maxdensity=max(maxdensity,d);maxtrace=max(maxtrace,t);assert max(d,t)<=1e-8;proposals+=1
                        kept=stored['kept'];assert len(kept)==len(ids);short+=len(stored['short']);oversized+=sum(len(p['line'])>W for p in stored['proposals'])
                        covered=[i for r in kept+stored['short'] for i in range(r['start'],r['stop'])];pending=[] if stored['terminal_pending'] is None else [stored['terminal_pending']];assert sorted(covered+pending)==list(range(len(stored['proposals'])))
                        for source,row in zip(ids,kept):assert source==row['identity'];generated[model][rep][group].append(row['line']);completed+=1
                    a,b=[entry['models'][m]['proposals'] for m in MODELS];n=min(len(a),len(b));assert a[:n]==b[:n];prefixchecks+=1;prefixwords+=n;budget()
                checkpoints+=1
            maxtail=max(maxtail,engine.max_tail);maxiterations=max(maxiterations,engine.max_iterations);print('audit',view,f,'W',W,'all39cutpairs',round(time.monotonic()-start,2),flush=True)
        models={}
        for model in MODELS:
            cs=[]
            for rep,gs in enumerate(generated[model]):
                assert {g:len(rs) for g,rs in gs.items()}=={g:len(rs) for g,rs in actual.items()};z=statistics(gs);near_tree(z,load(f'{folder}/{model}_cohort_{rep}_statistics.json'));groupstats+=len(z['groups']);cs.append(z)
            models[model]=comparison(obs,cs)
        near_tree(models,load(f'{folder}/summary.json')['models']);configs.append(models)
    good=True
    for c in configs:
        e=c['WORD_WRAP']['D'];good=good and e['observed']>=e['low'] and e['observed']<=e['high'] and abs(e['observed']-e['median'])<=.10 and c['AMOUNT_CUT']['flag']=='UNDER' and e['median']>c['AMOUNT_CUT']['D']['median']+.10
    outcome='WORD_WRAP_POSITIONAL_CRITERION_'+('MET' if good else 'NOT_MET');s=load('results/E1145/v1/summary.json');assert outcome==s['outcome'];near_tree(configs,s['configurations']);c=load('results/E1145/v1/complete.json');assert all(c[k]==v for k,v in dict(model_lines=completed,checkpoints=checkpoints,word_proposals=proposals,short_lines=short,oversized_word_proposals=oversized,group_prefix_checks=prefixchecks,shared_prefix_word_checks=prefixwords).items());result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,model_lines=completed,checkpoints=checkpoints,word_proposals=proposals,short_lines=short,oversized_word_proposals=oversized,group_prefix_checks=prefixchecks,shared_prefix_word_checks=prefixwords,group_statistics=groupstats,max_word_direct_density_residual=maxdensity,max_word_trace_residual=maxtrace,max_neumann_tail=maxtail,max_neumann_iterations=maxiterations,original_selected_opportunities_exact=True,all_short_and_pending_words_accounted=True,old_generated_body_reads=0,wrap_marginal_likelihood_not_computed=True);save('results/E1145/audit.json',result);print(result,flush=True)
if __name__=='__main__':main()
