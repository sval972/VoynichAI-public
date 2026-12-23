"""Independent original-row tilt/count audit and fixed primary bootstrap."""
import sys,time,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1149_io import load,gz,verify,inputs,fold,VIEWS,save
from tools.E1149_oracle import verify_fit,TiltOracle,engine,S,END
from tools.E1142_profile_oracle import integrated
from tools.E1144_oracle import count_log
from tools.audit_E1141 import near_tree,quantile

def main():
    start=time.monotonic();reg=load('data/metadata/E1149_preregistration.json')
    for p in ('data/metadata/E1149_preregistration.json','data/metadata/E1149_code_freeze.json','results/E1149/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];done=0;vectors=0;factors=0;groupsdone=0;maxfit=0.;maxdensity=0.;maxgroup=0.;maxtail=0.;maxiter=0;configs=[];drawschecked=0
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1149/v1/{view}';rows=inputs(view);by={r['source_index']:r for r in rows};gs=[]
        for f in range(5):
            sp=fold(view,f,rows);snapshot=sp['global_snapshot'];ff=f'{folder}/fold{f}';packet=gz(f'{ff}/fit.json.gz');assert packet['prior_A']==sp['prior'] and packet['mu']==sp['mu'] and packet['bindings']==sp['bindings'];laws={};engines={}
            for cls in ('A','B'):
                fit=packet['classes'][cls];residual=verify_fit(snapshot,sp['profiles'][cls],fit);maxfit=max(maxfit,residual);laws[cls]=TiltOracle(snapshot,fit);engines[cls]=engine(snapshot,fit,deadline);vectors+=1
            for group,old in sp['groups'].items():
                newells=[];oldells=[];ks=[]
                for source in old['records']:
                    r=gz(f'{ff}/prediction_{source["source_index"]}.json.gz');assert all(r[k]==v for k,v in source.items());line=by[source['source_index']]['original_line'];K=source['K'];assert K<=64;ells={}
                    for cls in ('A','B'):
                        law=laws[cls];p=r['components'][cls];assert str(law.first[line[0]])==p['initial_probability'];assert abs(math.log(float(law.first[line[0]]))-p['initial_log_probability'])<=1e-10;h=(S,line[0]);assert len(p['events'])==len(line)
                        for index,(u,event) in enumerate(zip([*line[1:],END],p['events'])):
                            prob=law.row(h)[u];assert event['index']==index and event['context']==list(h) and event['unit']==u and event['probability']==str(prob);assert abs(math.log(float(prob))-event['log_probability'])<=1e-10;h=(h[-1],u);factors+=1
                        raw=law.score(line);normal=engines[cls].word_log(K);lp=raw-normal;d=max(abs(raw-p['raw_log_probability']),abs(normal-p['word_count_log_probability']),abs(lp-p['conditional_spelling_log_probability']),abs(lp-r['EMISSION_component_logs'][cls]));maxdensity=max(maxdensity,d);assert d<=1e-8;ells[cls]=lp;factors+=1
                    newells.append(ells);oldells.append(source['component_logs']);ks.append(K);done+=1
                    if done%25==0:assert time.monotonic()<deadline
                oldcond=integrated(oldells,sp['prior'])['GROUP_STYLE'];newcond=integrated(newells,sp['prior'])['GROUP_STYLE'];common=count_log(ks,sp['mu']);z=load(f'{folder}/group_{group}.json');baseline=old['baseline'];full=baseline['full_group_log_probabilities']['GROUP_STYLE'];emission=common+newcond;gain=(full-emission)/math.log(2);egain=(emission-baseline['full_group_log_probabilities']['GLOBAL'])/math.log(2);checks=[abs(common-z['common_count_log_probability']),abs(oldcond-z['FULL_conditional_log_probability']),abs(newcond-z['EMISSION_conditional_log_probability']),abs(emission-z['full_group_log_probabilities']['EMISSION_MAIN_EFFECT']),abs(full-z['full_group_log_probabilities']['FULL_PROFILE']),abs(gain-z['gain_bits']),abs(egain-z['emission_over_global_bits'])];maxgroup=max(maxgroup,*checks);assert max(checks)<=1e-8;assert z['source_indices']==[r['source_index'] for r in old['records']] and z['lines']==len(ks);gs.append(dict(group=group,gain_bits=gain,glyphs=z['glyphs'],emission_over_global_bits=egain));groupsdone+=1
            maxtail=max(maxtail,*[e.max_tail for e in engines.values()]);maxiter=max(maxiter,*[e.max_iterations for e in engines.values()]);print('audit',view,f,'biasvectors/lines',vectors,done,round(time.monotonic()-start,2),flush=True)
        gs.sort(key=lambda g:g['group']);b=load(f'{folder}/bootstrap.json');rng=np.random.Generator(np.random.PCG64(1149000+vi));ix=rng.integers(0,len(gs),size=(2000,len(gs)));assert ix.tolist()==b['indices'];vs=[g['gain_bits']/g['glyphs'] for g in gs];ds=[math.fsum(vs[i] for i in draw)/len(gs) for draw in ix];assert all(abs(x-y)<=1e-10 for x,y in zip(ds,b['draws']));drawschecked+=len(ds);summary=dict(mean=math.fsum(vs)/len(gs),low=quantile(ds,.025),high=quantile(ds,.975),negative_groups=sum(v<0 for v in vs),pooled_bits_per_glyph=math.fsum(g['gain_bits'] for g in gs)/sum(g['glyphs'] for g in gs),EMISSION_over_GLOBAL_equal_group_bits_per_glyph=math.fsum(g['emission_over_global_bits']/g['glyphs'] for g in gs)/len(gs));near_tree(summary,b['summary']);near_tree(summary,load(f'{folder}/summary.json')['summary']);configs.append(summary)
    if all(s['mean']>.005 and s['low']>0 for s in configs):outcome='CONTEXT_SPECIFIC_PROFILE_ADVANTAGE'
    elif all(s['mean']<-.005 and s['high']<0 for s in configs):outcome='EMISSION_MAIN_EFFECT_ADVANTAGE'
    else:outcome='UNRESOLVED_AT_REGISTERED_MARGIN'
    s=load('results/E1149/v1/summary.json');assert outcome==s['outcome'];near_tree(configs,s['configurations']);save('results/E1149/audit.json',dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,bias_vectors=vectors,lines=done,groups=groupsdone,event_factors_including_initials=factors,bootstrap_draws=drawschecked,max_fit_margin_stationarity_residual=maxfit,max_line_density_residual=maxdensity,max_group_density_gain_residual=maxgroup,max_neumann_tail=maxtail,max_neumann_iterations=maxiter,fullprofiles_frozen=True,original_metadata_or_protected_or_image_or_source_rule_reads=0));print('E1149auditPASS',outcome,done,vectors,flush=True)
if __name__=='__main__':main()
