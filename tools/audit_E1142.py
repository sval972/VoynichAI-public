"""Independent metadata pass, profile counts/wordmasses and paid latent density."""
import sys,time,math
from pathlib import Path
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1142_io import load,gz,verify,inputs,identity,fold_spec,group_baselines,VIEWS,save
from tools.E1142_metadata_oracle import read_frame
from tools.E1142_profile_oracle import fit_components,integrated
from tools.E1124_line_oracle import LineOracle
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1112_word_oracle import S,END

def near(a,b,tol=1e-9):assert abs(a-b)<=tol,(a,b)
def quantile(xs,p):
    xs=sorted(xs);x=(len(xs)-1)*p;i=int(x);return xs[i]+(xs[min(i+1,len(xs)-1)]-xs[i])*(x-i)

def main():
    start=time.monotonic();reg=load('data/metadata/E1142_preregistration.json');complete=load('results/E1142/v1/complete.json');assert complete['outcome']!='UNASSESSABLE_SOURCE_OR_SUPPORT','Unused auditor pass retired after failed gate; do not open source'
    for p in ('data/metadata/E1142_preregistration.json','data/metadata/E1142_code_freeze.json','results/E1142/production_output_freeze.json'):verify(load(p))
    (R/'results/E1142/audit_work').mkdir(exist_ok=False);deadline=start+reg['audit_seconds'];allrows={v:inputs(v) for v in VIEWS};projected,frame,receipt=read_frame(allrows);assert projected==gz('results/E1142/v1/metadata_projection.json.gz') and frame==load('results/E1142/v1/metadata_frame.json') and frame['passes'];producerreceipt=load('results/E1142/v1/producer_metadata_receipt.json')
    for k,v in receipt.items():
        if k!='auditor_file_passes_used':assert producerreceipt[k]==v
    assert producerreceipt['producer_file_passes_used']==1;save('results/E1142/audit_work/auditor_metadata_receipt.json',receipt);completed=0;events=0;fits=0;groups_checked=0;singletons=0;one_line=0;maxevent=0.;maxcount=0.;maxgroup=0.;maxtail=0.;maxiterations=0;configs=[]
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1142/v1/{view}';rows=allrows[view];base=group_baselines(view,rows);source='ZL' if view=='ZL_EVA' else 'IT';teacher=frame['teachers'][source];bygroup=defaultdict(list)
        for f in range(5):
            sp=fold_spec(view,f,rows);fit=fit_components(sp['snapshot'],sp['fit'],teacher);storedfit=gz(f'{folder}/fold{f}/fit.json.gz');assert fit==storedfit['fit'] and storedfit['bindings']==sp['bindings'] and not storedfit['target_labels_supplied'];assert storedfit['fit_source_indices']==[r['source_index'] for r in sp['fit']] and storedfit['evaluation_source_indices']==[r['source_index'] for r,b in sp['target']];laws={c:LineOracle(fit['models'][c]) for c in ('A','B')};oracles={c:SamplingOracle(fit['models'][c],deadline) for c in ('A','B')};fits+=2;wordlogs={}
            for r,b in sp['target']:
                stored=gz(f'{folder}/fold{f}/prediction_{r["source_index"]}.json.gz');assert identity(r)=={k:stored[k] for k in identity(r)} and b['bindings']==stored['bindings'] and not stored['target_label_supplied'] and stored['prior_A_exact']==fit['prior_A_exact'];line=r['original_line'];K=len(r['cuts'])+1;assert stored['glyphs']==len(r['stream']) and stored['word_count_charged_by_common_law']==K;ells={}
                for c in ('A','B'):
                    law=laws[c];item=stored['components'][c];pfirst=law.first[line[0]];near(math.log(float(pfirst)),item['initial_log_probability']);assert str(pfirst)==item['initial_probability'];h=(S,line[0]);terms=[math.log(float(pfirst))];assert len(item['events'])==len(line)
                    for i,(u,e) in enumerate(zip([*line[1:],END],item['events'])):
                        p=law.row(h)[u];lp=math.log(float(p));assert e['index']==i and e['context']==list(h) and e['unit']==u and e['probability']==str(p);d=abs(lp-e['log_probability']);maxevent=max(maxevent,d);assert d<=1e-9;terms.append(lp);h=(h[-1],u);events+=1
                    raw=math.fsum(terms);near(raw,item['raw_log_probability']);near(raw,law.full_log_probability(list(line)));count=oracles[c].word_log(K);maxcount=max(maxcount,abs(count-item['count_log_probability']));near(count,item['count_log_probability']);lp=raw-count;near(lp,item['conditional_spelling_log_probability']);near(lp,oracles[c].direct(line,K));ells[c]=lp
                wordlogs[str(K)]={c:oracles[c].word_log(K) for c in ('A','B')};one=integrated([ells],fit['prior_A_exact']);near(one['GROUP_STYLE'],one['IID_STYLE']);near(one['IID_STYLE'],stored['IID_single_line_log_probability']);one_line+=1;old=b['GLOBAL_raw_log_probability']-b['GLOBAL_count_log_probability'];near(old,stored['GLOBAL_conditional_spelling_log_probability']);near(b['GLOBAL_raw_log_probability'],stored['GLOBAL_raw_log_probability']);near(b['GLOBAL_count_log_probability'],stored['GLOBAL_count_log_probability']);bygroup[r['group']].append(dict(source_index=r['source_index'],old=old,ells=ells,prior=fit['prior_A_exact']));completed+=1;assert time.monotonic()<deadline
            oldlogs=load(f'{folder}/fold{f}/word_count_logs.json');assert wordlogs.keys()==oldlogs.keys()
            for k,row in wordlogs.items():
                for c,v in row.items():near(v,oldlogs[k][c])
            for oracle in oracles.values():maxtail=max(maxtail,oracle.max_tail);maxiterations=max(maxiterations,oracle.max_iterations)
            print('audit',view,f,'profiles/lines',fits,completed,round(time.monotonic()-start,2),flush=True)
        gs=[]
        for g,b in base.items():
            rs=bygroup[g];old=b['original'];stored=load(f'{folder}/group_{g}.json');assert stored['group']==g and stored['fold']==old['fold'] and stored['lines']==old['lines'] and stored['glyphs']==old['glyphs'] and stored['source_indices']==[r['source_index'] for r in rs] and stored['old_group_path']==b['path'] and stored['old_group_sha256']==b['sha256'] and not stored['target_label_supplied'];oldcond=math.fsum(r['old'] for r in rs);near(oldcond,old['score']['conditional_character_log_probability'],1e-8);prior=rs[0]['prior'];assert all(r['prior']==prior for r in rs) and prior==stored['prior_A_exact'];mix=integrated([r['ells'] for r in rs],prior)
            for k,v in mix.items():near(v,stored['mixture'][k],1e-8)
            oldfull=old['score']['full_group_log_probabilities']['SHARED'];count=oldfull-oldcond;near(count,stored['COMMON_count_log_probability'],1e-8);near(oldcond,stored['GLOBAL_conditional_spelling_log_probability'],1e-8);full=dict(GLOBAL=oldfull,GROUP_STYLE=count+mix['GROUP_STYLE'],IID_STYLE=count+mix['IID_STYLE'])
            for k,v in full.items():maxgroup=max(maxgroup,abs(v-stored['full_group_log_probabilities'][k]));near(v,stored['full_group_log_probabilities'][k],1e-8)
            gains=dict(GROUP_over_GLOBAL=(full['GROUP_STYLE']-oldfull)/math.log(2),GROUP_over_IID=(full['GROUP_STYLE']-full['IID_STYLE'])/math.log(2),IID_over_GLOBAL=(full['IID_STYLE']-oldfull)/math.log(2))
            for k,v in gains.items():near(v,stored['gains_bits'][k],1e-8)
            if len(rs)==1:near(mix['GROUP_STYLE'],mix['IID_STYLE']);singletons+=1
            assert stored['singleton_identity']==(len(rs)==1);gs.append(dict(glyphs=old['glyphs'],gains=gains));groups_checked+=1
        rng=np.random.Generator(np.random.PCG64(1142000+vi));indices=rng.integers(0,len(gs),size=(2000,len(gs))).tolist();boot=load(f'{folder}/bootstrap.json');assert indices==boot['indices'];summary={}
        for c in ('GROUP_over_GLOBAL','GROUP_over_IID','IID_over_GLOBAL'):
            values=[g['gains'][c]/g['glyphs'] for g in gs];draws=[math.fsum(values[i] for i in ix)/len(gs) for ix in indices]
            for a,b in zip(draws,boot['draws'][c]):near(a,b,1e-10)
            s=dict(mean=math.fsum(values)/len(values),pooled=math.fsum(g['gains'][c] for g in gs)/sum(g['glyphs'] for g in gs),negative_groups=sum(v<0 for v in values),low=quantile(draws,.025),high=quantile(draws,.975));summary[c]=s
            for k,v in s.items():near(v,boot['summary'][c][k],1e-10);near(v,load(f'{folder}/summary.json')['summary'][c][k],1e-10)
        configs.append(summary)
    good=all(s[c]['mean']>margin and s[c]['low']>0 for s in configs for c,margin in (('GROUP_over_GLOBAL',.01),('GROUP_over_IID',.005)));outcome='PERSISTENT_PROFILE_PREDICTIVE_ADVANTAGE' if good else 'PROFILE_CRITERION_NOT_MET';assert outcome==load('results/E1142/v1/summary.json')['outcome'];result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,metadata_records_checked=receipt['expected_records'],selected_metadata_records=len(projected),eligible_identity_joins=len(frame['joins']),auditor_metadata_file_passes=1,component_fits=fits,target_lines=completed,component_event_factors=events,proper_complete_groups=groups_checked,one_line_marginal_checks=one_line,singleton_identity_groups=singletons,paired_resamples=4000,contrasted_bootstrap_values=12000,max_event_residual=maxevent,max_count_log_residual=maxcount,max_group_density_residual=maxgroup,max_neumann_tail=maxtail,max_neumann_iterations=maxiterations,no_production_profile_or_projection_import=True,target_labels_supplied=False,common_count_law_unchanged=True);save('results/E1142/audit.json',result);print(result,flush=True)
if __name__=='__main__':main()
