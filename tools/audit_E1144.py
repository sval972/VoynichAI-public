"""Decimal finite-prefix tail audit and independent whole-group bootstrap."""
import sys,time,math
from pathlib import Path
from fractions import Fraction as F
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1144_io import load,verify,inputs,fold,VIEWS,save
from tools.E1144_oracle import orient,evaluate,count_log
from tools.audit_E1141 import near_tree,quantile

def main():
    start=time.monotonic();reg=load('data/metadata/E1144_preregistration.json')
    for p in ('data/metadata/E1144_preregistration.json','data/metadata/E1144_code_freeze.json','results/E1144/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];done=0;lines=0;maxdensity=0.;maxweight=0.;configs=[];drawschecked=0
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1144/v1/{view}';rows=inputs(view);gs=[]
        for f in range(5):
            sp=fold(view,f,rows);o=orient(sp['profiles']);fitted=load(f'{folder}/fit_fold{f}.json');assert fitted==dict(orientation=o,prior=sp['prior'],mu=sp['mu'],bindings=sp['bindings'],newfit=False)
            for group,old in sp['groups'].items():
                z=load(f'{folder}/group_{group}.json');rs=old['records'];assert z['projection']==rs and z['source_indices']==[r['source_index'] for r in rs] and z['lines']==len(rs) and z['glyphs']==sum(r['glyphs'] for r in rs) and z['mu']==sp['mu'] and z['prior_A']==sp['prior'];near_tree(o,z['orientation']);ks=[r['K'] for r in rs];ells=[r['component_logs'] for r in rs];effect=evaluate(ks,ells,sp['prior'],sp['mu'],o,z['unit_threshold']);count=count_log(ks,sp['mu'])
                for k,v in effect.items():
                    if k=='posterior_log_weights':maxweight=max(maxweight,*[abs(v[c]-z[k][c]) for c in ('A','B')]);assert all(abs(v[c]-z[k][c])<=1e-8 for c in ('A','B'))
                    elif isinstance(v,float):maxdensity=max(maxdensity,abs(v-z[k]));assert abs(v-z[k])<=1e-8
                    else:near_tree(v,z[k])
                assert abs(count-z['common_count_log_probability'])<=1e-8
                for m,key in (('INDEPENDENT_STATE','INDEPENDENT'),('MONOTONE_STATE','MONOTONE')):
                    d=abs(count+effect[key+'_conditional_log_probability']-z['full_group_log_probabilities'][m]);maxdensity=max(maxdensity,d);assert d<=1e-8
                oldfull=old['baseline']['full_group_log_probabilities']['GROUP_STYLE'];assert abs(oldfull-z['full_group_log_probabilities']['INDEPENDENT_STATE'])<=1e-8 and abs((z['full_group_log_probabilities']['MONOTONE_STATE']-oldfull)/math.log(2)-effect['gain_bits'])<=1e-8;gs.append(dict(group=group,gain_bits=effect['gain_bits'],glyphs=z['glyphs']));done+=1;lines+=len(rs);assert time.monotonic()<deadline
            print('audit',view,f,'Decimalgroups',done,round(time.monotonic()-start,2),flush=True)
        gs.sort(key=lambda g:g['group']);b=load(f'{folder}/bootstrap.json');rng=np.random.Generator(np.random.PCG64(1144000+vi));ix=rng.integers(0,len(gs),size=(2000,len(gs)));assert b['indices']==ix.tolist();vs=[g['gain_bits'] for g in gs];ds=[math.fsum(vs[i] for i in draw)/len(gs) for draw in ix];assert all(abs(x-y)<=1e-10 for x,y in zip(ds,b['draws']));drawschecked+=len(ds);summary=dict(mean=math.fsum(vs)/len(gs),low=quantile(ds,.025),high=quantile(ds,.975),negative_groups=sum(x<0 for x in vs),equal_group_bits_per_glyph=math.fsum(g['gain_bits']/g['glyphs'] for g in gs)/len(gs),pooled_bits_per_glyph=math.fsum(vs)/sum(g['glyphs'] for g in gs));near_tree(summary,b['summary']);near_tree(summary,load(f'{folder}/summary.json')['summary']);configs.append(summary)
    outcome='MONOTONE_COUNT_STYLE_CRITERION_MET' if all(s['mean']>.10 and s['low']>0 for s in configs) else 'MONOTONE_COUNT_STYLE_CRITERION_NOT_MET';summary=load('results/E1144/v1/summary.json');assert outcome==summary['outcome'];near_tree(configs,summary['configurations']);result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,groups=done,lines=lines,paired_bootstrap_draws=drawschecked,max_density_residual=maxdensity,max_logweight_residual=maxweight,newfit=False,original_metadata_reads=0,old_generated_body_reads=0,Decimal_Poisson_prefix=True,original_C_D_adequacy_not_retested=True);save('results/E1144/audit.json',result);print(result,flush=True)
if __name__=='__main__':main()
