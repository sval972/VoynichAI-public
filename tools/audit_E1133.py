"""Independent rational word products, prior-list caches, group and bootstrap audit."""
import sys,time,math,json
from pathlib import Path
from collections import Counter
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1133_inputs import load,gz,sha,verify,records,inputs,words,group_baselines,VIEWS
from tools.E1133_word_oracle import WordOracle,mixture_log
def near(a,b,tol=1e-9):assert abs(a-b)<=tol,(a,b,abs(a-b))
def quantile(values,p):
    vs=sorted(values);x=(len(vs)-1)*p;i=int(x);return vs[i] if i==len(vs)-1 else vs[i]+(x-i)*(vs[i+1]-vs[i])
def main():
    start=time.monotonic();reg=load('data/metadata/E1133_preregistration.json')
    for p in ('data/metadata/E1133_preregistration.json','data/metadata/E1133_code_freeze.json','results/E1133/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;nwords=0;maxword=0.;maxgroup=0.;single=0;configs=[]
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1133/v1/{view}';rows=records(view,load('results/E1122/manifest.json'));baselines=group_baselines(view,rows);groups=[]
        for fold in range(5):
            spec=inputs(view,fold,rows);oracle=WordOracle(spec['snapshot'],deadline)
            for group in (g for g,b in baselines.items() if b['original']['fold']==fold):
                original=baselines[group]['original'];r=gz(f'{folder}/group_{group}.json.gz');assert r['original_group_path']==baselines[group]['path'] and r['original_group_sha256']==baselines[group]['sha256'] and r['model_bindings']==spec['bindings'];history=[];pages={};i=0;terms=[];page_terms=[];group_terms=[]
                for source in baselines[group]['rows']:
                    ws=words(source);previous=None;line_terms=[];ph=pages.setdefault(source['page'],[])
                    for index,w in enumerate(ws):
                        z=r['word_records'][i];i+=1
                        expected=dict(**{k:source[k] for k in ('source_index','locus','page','group','fold')},index=index,word=w,remaining_words=len(ws)-index,previous_last=previous,source_prediction_path=source['original_prediction_path'],source_evaluation_path=source['original_evaluation_path'])
                        assert all(z[k]==v for k,v in expected.items());base=oracle.word_log(w,len(ws)-index,previous);maxword=max(maxword,abs(base-z['base_log_probability']));near(base,z['base_log_probability'])
                        p=mixture_log(ph.count(w),len(ph),base);g=mixture_log(history.count(w),len(history),base)
                        for label,h,lp in [('PAGE_CACHE',ph,p),('GROUP_CACHE',history,g)]:
                            v=z[label];assert v['prior_count']==h.count(w) and v['prior_total']==len(h) and v['alpha']==20;near(v['base_log_probability'],base);near(v['cache_log_probability'],lp)
                        terms.append(base);line_terms.append(base);page_terms.append(p);group_terms.append(g);ph.append(w);history.append(w);previous=w[-1];nwords+=1
                    near(math.fsum(line_terms),oracle.h.direct(' '.join(ws),len(ws)),1e-8)
                assert i==len(r['word_records']);base=math.fsum(terms);residual=abs(base-original['score']['conditional_character_log_probability']);maxgroup=max(maxgroup,residual);assert residual<=1e-8
                old=original['score']['full_group_log_probabilities']['SHARED'];lp=dict(CONT=old,PAGE_CACHE=old+math.fsum(page_terms)-base,GROUP_CACHE=old+math.fsum(group_terms)-base)
                for m in lp:near(lp[m],r['full_group_log_probabilities'][m],1e-8)
                def snapshot(h):return dict(alpha=20,total=len(h),counts=[[w,n] for w,n in sorted(Counter(h).items())])
                assert snapshot(history)==r['group_final_state'] and {p:snapshot(h) for p,h in sorted(pages.items())}==r['page_final_states']
                if len(pages)==1:assert page_terms==group_terms;single+=1
                gains=dict(PAGE_over_CONT=(lp['PAGE_CACHE']-old)/math.log(2),PAGE_over_GROUP=(lp['PAGE_CACHE']-lp['GROUP_CACHE'])/math.log(2),GROUP_over_CONT=(lp['GROUP_CACHE']-old)/math.log(2))
                for c in gains:near(gains[c],r['gains_bits'][c],1e-8);near(gains[c]/r['glyphs'],r['gains_bits_per_glyph'][c],1e-10)
                groups.append(dict(group=group,glyphs=r['glyphs'],gains=gains));completed+=1;assert time.monotonic()<deadline
            print('audit',view,fold,'groups',completed,round(time.monotonic()-start,2),flush=True)
        groups.sort(key=lambda g:g['group']);rng=np.random.Generator(np.random.PCG64(1133000+vi));indices=rng.integers(0,len(groups),size=(2000,len(groups))).tolist();oldboot=load(f'{folder}/bootstrap.json');summary=load(f'{folder}/summary.json');assert indices==oldboot['indices'];newsummary={}
        for c in ('PAGE_over_CONT','PAGE_over_GROUP','GROUP_over_CONT'):
            values=[g['gains'][c]/g['glyphs'] for g in groups];draws=[math.fsum(values[i] for i in draw)/len(groups) for draw in indices]
            for a,b in zip(draws,oldboot['draws'][c]):near(a,b,1e-10)
            s=dict(mean=math.fsum(values)/len(groups),pooled=math.fsum(g['gains'][c] for g in groups)/sum(g['glyphs'] for g in groups),negative_groups=sum(v<0 for v in values),low=quantile(draws,.025),high=quantile(draws,.975));newsummary[c]=s
            for k,v in s.items():near(v,oldboot['summary'][c][k],1e-10);near(v,summary['summary'][c][k],1e-10)
        configs.append(newsummary)
    passed=all(s[c]['mean']>margin and s[c]['low']>0 for s in configs for c,margin in (('PAGE_over_CONT',.01),('PAGE_over_GROUP',.005)));outcome='PAGE_LOCAL_PREDICTIVE_ADVANTAGE' if passed else 'LOCAL_CACHE_CRITERION_NOT_MET';assert outcome==load('results/E1133/v1/summary.json')['outcome']
    result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,groups=completed,words=nwords,singlepage_identity_groups=single,bootstrap_draws=4000,contrasted_bootstrap_values=12000,max_word_log_residual=maxword,max_group_conditional_residual=maxgroup,no_production_wordkernel_cache_import=True)
    with (R/'results/E1133/audit.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
