"""Independent firstword forward integration and coarsened-record density audit."""
import sys,time,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1150_io import load,gz,verify,inputs,fold,full_tilt,VIEWS,save
from tools.E1150_oracle import kernel,score,END
from tools.E1124_line_oracle import LineOracle
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1149_oracle import TiltOracle,engine
from tools.E1142_profile_oracle import integrated
from tools.E1144_oracle import count_log
from tools.audit_E1141 import near_tree,quantile
MODELS=('FULL_PROFILE','EMISSION_MAIN_EFFECT')

def main():
    start=time.monotonic();reg=load('data/metadata/E1150_preregistration.json')
    for p in ('data/metadata/E1150_preregistration.json','data/metadata/E1150_code_freeze.json','results/E1150/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];done=0;groupsdone=0;kernelsdone=0;factors=0;pathchecks=0;wordlogs=0;maxkernel=0.;maxdensity=0.;maxgroup=0.;maxforward=0;maxneumann=0;minpath=float('inf');configs=[]
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1150/v1/{view}';rows=inputs(view);by={r['source_index']:r for r in rows};gs=[]
        for f in range(5):
            sp=fold(view,f,rows);ff=f'{folder}/fold{f}';storedkernels=load(f'{ff}/kernels.json');assert storedkernels['bindings']==sp['bindings'] and storedkernels['prior_A']==sp['prior'] and storedkernels['mu']==sp['mu'];laws={m:{} for m in MODELS};kernels={m:{} for m in MODELS}
            for cls in ('A','B'):
                laws['FULL_PROFILE'][cls]=LineOracle(sp['profiles'][cls]);laws['EMISSION_MAIN_EFFECT'][cls]=TiltOracle(sp['global_snapshot'],sp['bias_fits'][cls]);engines={'FULL_PROFILE':SamplingOracle(sp['profiles'][cls],deadline),'EMISSION_MAIN_EFFECT':engine(sp['global_snapshot'],sp['bias_fits'][cls],deadline)}
                for model,e in engines.items():
                    p=kernel(e,deadline);stored=storedkernels['models'][model][cls];assert p['glyphs']==stored['glyphs'] and p['arrival_is_NOT_normalized'] is stored['arrival_is_NOT_normalized'] is True and p['maximum_word_count']==stored['maximum_word_count']==64;massdiffs=[abs(x-y) for x,y in zip(p['arrival_mass'],stored['arrival_mass'])]+[abs(p['first_word_end_probability']-stored['first_word_end_probability'])];assert max(massdiffs)<=1e-10;ds=massdiffs+[abs(p['word_count_log_probabilities'][k]-stored['word_count_log_probabilities'][k]) for k in range(1,65)];maxkernel=max(maxkernel,*ds);assert max(ds)<=1e-8;assert abs(sum(p['arrival_mass'])+p['first_word_end_probability']-1)<=1e-10;kernels[model][cls]=p;kernelsdone+=1;wordlogs+=64;maxforward=max(maxforward,e.rows.absorption['steps']);maxneumann=max(maxneumann,e.max_iterations)
            for group,old in sp['groups'].items():
                collection={m:[] for m in MODELS};counts=[];ids=[];glyphs=0
                for source in old['records']:
                    i=source['source_index'];r=gz(f'{ff}/prediction_{i}.json.gz');ws=by[i]['original_line'].split(' ');tail=' '.join(ws[1:]);K=len(ws);observed=sum(len(w) for w in ws[1:]);assert r['tail']==tail and r['K']==K==source['K'] and r['observed_glyphs']==observed and all(r[k]==source[k] for k in ('source_index','locus','page','group','fold'));assert r['original_bindings']==source['bindings'] and r['firstword_spelling_or_length_input'] is False;oldtilt=full_tilt(view,f,i);assert all(oldtilt[k]==v for k,v in source.items())
                    for model in MODELS:
                        ells={}
                        for cls in ('A','B'):
                            expected=score(laws[model][cls],kernels[model][cls],tail,K);p=r['components'][model][cls];ds=[abs(v-p[k]) for k,v in expected.items()];maxdensity=max(maxdensity,*ds);assert max(ds)<=1e-8;assert abs(expected['conditional_tail_log_probability']-r['component_log_probabilities'][model][cls])<=1e-8;h=(' ',tail[0]);assert len(p['events'])==len(tail)
                            for j,(u,event) in enumerate(zip([*tail[1:],END],p['events'])):
                                prob=laws[model][cls].row(h)[u];assert event['index']==j and event['context']==list(h) and event['unit']==u and event['probability']==str(prob);assert abs(math.log(float(prob))-event['log_probability'])<=1e-10;h=(h[-1],u);factors+=1
                            oldlp=source['component_logs'][cls] if model=='FULL_PROFILE' else oldtilt['components'][cls]['conditional_spelling_log_probability'];gap=expected['conditional_tail_log_probability']-oldlp;b=r['path_bounds_sanity_ONLY'][model][cls];assert b['original_full_path_conditional_log_probability']==oldlp and abs(gap-b['marginal_minus_fullpath_log_probability'])<=1e-8 and gap>=-1e-8;minpath=min(minpath,gap);pathchecks+=1;factors+=1;ells[cls]=expected['conditional_tail_log_probability']
                        collection[model].append(ells)
                    counts.append(K);ids.append(i);glyphs+=observed;done+=1
                    if done%25==0:assert time.monotonic()<deadline
                common=count_log(counts,sp['mu']);conditional={m:integrated(collection[m],sp['prior'])['GROUP_STYLE'] for m in MODELS};full={m:common+v for m,v in conditional.items()};gain=(full['FULL_PROFILE']-full['EMISSION_MAIN_EFFECT'])/math.log(2);z=load(f'{folder}/group_{group}.json');assert z['source_indices']==ids and z['lines']==len(ids) and z['observed_glyphs']==glyphs;ds=[abs(common-z['common_count_log_probability']),abs(gain-z['gain_bits'])]+[abs(full[m]-z['full_observed_record_log_probabilities'][m]) for m in MODELS]+[abs(conditional[m]-z['conditional_group_log_probabilities'][m]) for m in MODELS];maxgroup=max(maxgroup,*ds);assert max(ds)<=1e-8;gs.append(dict(group=group,gain_bits=gain,observed_glyphs=glyphs));groupsdone+=1
            print('audit',view,f,'marginalkernels/lines',kernelsdone,done,round(time.monotonic()-start,2),flush=True)
        gs.sort(key=lambda g:g['group']);b=load(f'{folder}/bootstrap.json');rng=np.random.Generator(np.random.PCG64(1150000+vi));ix=rng.integers(0,len(gs),size=(2000,len(gs)));assert ix.tolist()==b['indices'];vs=[g['gain_bits']/g['observed_glyphs'] for g in gs];ds=[math.fsum(vs[i] for i in draw)/len(gs) for draw in ix];assert all(abs(x-y)<=1e-10 for x,y in zip(ds,b['draws']));summary=dict(mean=math.fsum(vs)/len(gs),low=quantile(ds,.025),high=quantile(ds,.975),negative_groups=sum(v<0 for v in vs),pooled_bits_per_observed_glyph=math.fsum(g['gain_bits'] for g in gs)/sum(g['observed_glyphs'] for g in gs));near_tree(summary,b['summary']);near_tree(summary,load(f'{folder}/summary.json')['summary']);configs.append(summary)
    if all(s['mean']>.005 and s['low']>0 for s in configs):outcome='CONTEXT_ADVANTAGE_IN_NONINITIAL_RECORDS'
    elif all(s['mean']<-.005 and s['high']<0 for s in configs):outcome='EMISSION_ADVANTAGE_IN_NONINITIAL_RECORDS'
    else:outcome='UNRESOLVED_IN_NONINITIAL_RECORDS'
    s=load('results/E1150/v1/summary.json');assert outcome==s['outcome'];near_tree(configs,s['configurations']);save('results/E1150/audit.json',dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,lines=done,groups=groupsdone,frozen_model_kernels=kernelsdone,word_count_log_coefficients_checked=wordlogs,event_factors_including_arrivals=factors,path_bound_checks=pathchecks,min_marginal_minus_fullpath_log_probability=minpath,max_kernel_residual=maxkernel,max_line_density_residual=maxdensity,max_group_gain_density_residual=maxgroup,max_forward_absorption_steps=maxforward,max_neumann_iterations=maxneumann,newfit=False,protected_or_image_or_source_rule_reads=0));print('E1150auditPASS',outcome,done,kernelsdone,flush=True)
if __name__=='__main__':main()
