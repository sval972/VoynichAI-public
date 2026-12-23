"""Independent rolecount/backoff/countmass and full joint probability replay."""
import sys,time,math,json
from pathlib import Path
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1140_io import load,gz,verify,inputs,identity,fold_spec,group_baselines,VIEWS,save
from tools.E1140_onset_oracle import OnsetOracle,OnsetNeumann
from tools.E1112_word_oracle import S,END

def near(a,b,tol=1e-9):assert abs(a-b)<=tol,(a,b)
def quantile(xs,p):
    xs=sorted(xs);x=(len(xs)-1)*p;i=int(x);return xs[i]+(xs[min(i+1,len(xs)-1)]-xs[i])*(x-i)

def main():
    start=time.monotonic();reg=load('data/metadata/E1140_preregistration.json')
    for p in ('data/metadata/E1140_preregistration.json','data/metadata/E1140_code_freeze.json','results/E1140/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;events=0;groupcount=0;fits=0;maxevent=0.;maxcount=0.;maxgroup=0.;maxtail=0.;maxiterations=0;configs=[]
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1140/v1/{view}';rows=inputs(view);baselines=group_baselines(view,rows);bygroup=defaultdict(list)
        for f in range(5):
            spec=fold_spec(view,f,rows);law=OnsetOracle(spec['snapshot'],[r['original_line'] for r in spec['fit']]);harm=OnsetNeumann(law,deadline);fit=gz(f'{folder}/fold{f}/fit.json.gz');assert fit['snapshot']==law.snapshot() and fit['original_model_bindings']==spec['bindings'];assert fit['fit_source_indices']==[r['source_index'] for r in spec['fit']] and fit['evaluation_source_indices']==[r['source_index'] for r,b in spec['target']];assert fit['fit_groups']==sorted({r['group'] for r in spec['fit']}) and fit['evaluation_groups']==sorted({r['group'] for r,b in spec['target']}) and set(fit['fit_groups']).isdisjoint(fit['evaluation_groups'])
            for role in ('FIRST','BODY'):assert fit['capacity'][role]==dict(nonempty_order2_rows=len(law.split[role]),events=sum(sum(c.values()) for c in law.split[role].values()))
            initial=law.row('FIRST',(S,S));mass=sum(initial[u] for u in law.glyphs);assert {u:initial[u]/mass for u in law.glyphs}==law.first;fits+=1
            for r,b in spec['target']:
                stored=gz(f'{folder}/fold{f}/prediction_{r["source_index"]}.json.gz');assert identity(r)=={k:stored[k] for k in identity(r)} and stored['bindings']==b['bindings'];line=r['original_line'];K=len(r['cuts'])+1;assert stored['word_count_charged_by_common_group_law']==K and stored['glyphs']==len(r['stream']);first_separator=line.index(' ');context=(S,line[0]);initial_lp=math.log(float(law.first[line[0]]));near(initial_lp,stored['initial_log_probability']);base=[];new=[];components={'FIRST':[],'BODY':[]};assert len(stored['events'])==len(line)
                for index,(u,e) in enumerate(zip([*line[1:],END],stored['events'])):
                    role='FIRST' if index+1<=first_separator else 'BODY';p=law.global_row(context)[u];q=law.row(role,context)[u];lp=math.log(float(p));lq=math.log(float(q));expected=dict(index=index,role=role,context=list(context),unit=u,GLOBAL_probability=str(p),ONSET_probability=str(q));assert all(e[k]==v for k,v in expected.items());d=max(abs(lp-e['GLOBAL_log_probability']),abs(lq-e['ONSET_log_probability']));maxevent=max(maxevent,d);assert d<=1e-9;base.append(lp);new.append(lq);components[role].append(lq-lp);context=(context[-1],u);events+=1
                rawglobal=initial_lp+math.fsum(base);rawonset=initial_lp+math.fsum(new);near(rawglobal,b['GLOBAL_raw_log_probability']);near(rawglobal,stored['GLOBAL_raw_log_probability']);near(rawonset,stored['ONSET_raw_log_probability']);countlog=harm.word_log(K);maxcount=max(maxcount,abs(countlog-stored['ONSET_count_log_probability']));near(countlog,stored['ONSET_count_log_probability']);near(b['GLOBAL_count_log_probability'],stored['GLOBAL_count_log_probability']);oldcond=rawglobal-b['GLOBAL_count_log_probability'];newcond=rawonset-countlog;gain=newcond-oldcond;delta=countlog-b['GLOBAL_count_log_probability'];comp={role:math.fsum(xs) for role,xs in components.items()}
                near(oldcond,stored['GLOBAL_conditional_spelling_log_probability']);near(newcond,stored['ONSET_conditional_spelling_log_probability']);near(gain,stored['gain_nats']);near(delta,stored['count_normalizer_difference_nats']);near(comp['FIRST'],stored['FIRST_raw_gain_nats']);near(comp['BODY'],stored['BODY_raw_gain_nats']);near(comp['FIRST']+comp['BODY']-delta,gain);bygroup[r['group']].append(dict(source_index=r['source_index'],oldcond=oldcond,newcond=newcond,gain=gain,FIRST=comp['FIRST'],BODY=comp['BODY'],countdelta=delta));completed+=1;assert time.monotonic()<deadline
            oldlogs=load(f'{folder}/fold{f}/word_count_logs.json');assert set(oldlogs)==set(map(str,harm.logs))
            for k,v in harm.logs.items():near(v,oldlogs[str(k)])
            maxtail=max(maxtail,harm.max_tail);maxiterations=max(maxiterations,harm.max_iterations);print('audit',view,f,'fits/lines',fits,completed,round(time.monotonic()-start,2),flush=True)
        gs=[]
        for g,b in baselines.items():
            rs=bygroup[g];old=b['original'];stored=load(f'{folder}/group_{g}.json');assert stored['group']==g and stored['fold']==old['fold'] and stored['glyphs']==old['glyphs'] and stored['lines']==old['lines'] and stored['source_indices']==[r['source_index'] for r in rs] and stored['old_group_path']==b['path'] and stored['old_group_sha256']==b['sha256'];oldcond=math.fsum(r['oldcond'] for r in rs);newcond=math.fsum(r['newcond'] for r in rs);near(oldcond,old['score']['conditional_character_log_probability'],1e-8);oldfull=old['score']['full_group_log_probabilities']['SHARED'];newfull=oldfull+newcond-oldcond;gain=math.fsum(r['gain'] for r in rs);maxgroup=max(maxgroup,abs((newfull-oldfull)-gain));near(newfull-oldfull,gain,1e-8)
            for x,y in ((oldcond,stored['GLOBAL_conditional_spelling_log_probability']),(newcond,stored['ONSET_conditional_spelling_log_probability']),(oldfull-oldcond,stored['COMMON_count_log_probability']),(oldfull,stored['GLOBAL_full_group_log_probability']),(newfull,stored['ONSET_full_group_log_probability']),(gain/math.log(2),stored['gain_bits'])):near(x,y,1e-8)
            components=dict(FIRST_raw_gain_nats=math.fsum(r['FIRST'] for r in rs),BODY_raw_gain_nats=math.fsum(r['BODY'] for r in rs),count_normalizer_difference_nats=math.fsum(r['countdelta'] for r in rs))
            for key,v in components.items():near(v,stored['components_nats'][key],1e-8)
            gs.append(dict(glyphs=old['glyphs'],gain_bits=gain/math.log(2)));groupcount+=1
        rng=np.random.Generator(np.random.PCG64(1140000+vi));indices=rng.integers(0,len(gs),size=(2000,len(gs))).tolist();boot=load(f'{folder}/bootstrap.json');assert indices==boot['indices'];values=[g['gain_bits']/g['glyphs'] for g in gs];draws=[math.fsum(values[i] for i in ix)/len(gs) for ix in indices]
        for a,b in zip(draws,boot['draws']):near(a,b,1e-10)
        s=dict(mean=math.fsum(values)/len(values),pooled=math.fsum(g['gain_bits'] for g in gs)/sum(g['glyphs'] for g in gs),negative_groups=sum(v<0 for v in values),low=quantile(draws,.025),high=quantile(draws,.975))
        for key,v in s.items():near(v,boot['summary'][key],1e-10);near(v,load(f'{folder}/summary.json')['summary'][key],1e-10)
        configs.append(s)
    outcome='CAUSAL_ONSET_PREDICTIVE_ADVANTAGE' if all(s['mean']>.01 and s['low']>0 for s in configs) else 'ONSET_CRITERION_NOT_MET';assert outcome==load('results/E1140/v1/summary.json')['outcome'];result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,otherfold_rolefits=fits,lines=completed,event_factors=events,proper_complete_groups=groupcount,common_count_density_unchanged=True,paired_resamples=4000,max_event_residual=maxevent,max_count_log_residual=maxcount,max_group_accounting_residual=maxgroup,max_neumann_tail=maxtail,max_neumann_iterations=maxiterations,no_production_onset_module_import=True);save('results/E1140/audit.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
