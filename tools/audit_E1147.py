"""Independent page partition/class integration/count integral/bootstrap audit."""
import sys,time,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1147_io import load,verify,inputs,fold,VIEWS,save
from tools.E1147_oracle import support,evaluate
from tools.E1144_oracle import count_log
from tools.audit_E1141 import near_tree,quantile

def main():
    start=time.monotonic();reg=load('data/metadata/E1147_preregistration.json')
    for p in ('data/metadata/E1147_preregistration.json','data/metadata/E1147_code_freeze.json','results/E1147/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];allrows={v:inputs(v) for v in VIEWS};gate={v:support(rs) for v,rs in allrows.items()};near_tree(gate,load('results/E1147/v1/support.json'));c=load('results/E1147/v1/complete.json')
    if not all(g['passes'] for g in gate.values()):
        assert c['outcome']=='UNASSESSABLE_SUPPORT' and c['native_effects_absent'];save('results/E1147/audit.json',dict(audit='PASS',outcome=c['outcome'],support_only=True,seconds=time.monotonic()-start));return
    configs=[];done=0;lines=0;single=0;pages=0;maxdensity=0.;drawschecked=0
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1147/v1/{view}';rows=allrows[view];gs=[]
        for f in range(5):
            sp=fold(view,f,rows);assert load(f'{folder}/bindings_fold{f}.json')==dict(prior=sp['prior'],mu=sp['mu'],bindings=sp['bindings'],newfit=False)
            for group,old in sp['groups'].items():
                z=load(f'{folder}/group_{group}.json');rs=old['records'];assert rs==z['projection'] and z['source_indices']==[r['source_index'] for r in rs] and z['lines']==len(rs) and z['glyphs']==sum(r['glyphs'] for r in rs);assert z['prior_A']==sp['prior'] and z['mu']==sp['mu'];x=evaluate(rs,sp['prior']);count=count_log([r['K'] for r in rs],sp['mu'])
                for k,v in x.items():
                    if isinstance(v,float):maxdensity=max(maxdensity,abs(v-z[k]));assert abs(v-z[k])<=1e-8
                    else:near_tree(v,z[k])
                assert abs(count-z['common_count_log_probability'])<=1e-8
                for m,key in (('GROUP_PROFILE','GROUP'),('PAGE_PROFILE','PAGE')):
                    d=abs(count+x[key+'_conditional_log_probability']-z['full_group_log_probabilities'][m]);maxdensity=max(maxdensity,d);assert d<=1e-8
                assert abs(z['full_group_log_probabilities']['GROUP_PROFILE']-old['baseline']['full_group_log_probabilities']['GROUP_STYLE'])<=1e-8
                if x['singlepage_identity']:assert abs(x['gain_bits'])<=1e-10;single+=1
                gs.append(dict(group=group,gain_bits=x['gain_bits'],glyphs=z['glyphs'],singlepage_identity=x['singlepage_identity']));done+=1;lines+=len(rs);pages+=len(x['page_components']);assert time.monotonic()<deadline
            print('audit',view,f,'page/groupdensity',done,round(time.monotonic()-start,2),flush=True)
        gs.sort(key=lambda g:g['group']);b=load(f'{folder}/bootstrap.json');rng=np.random.Generator(np.random.PCG64(1147000+vi));ix=rng.integers(0,len(gs),size=(2000,len(gs)));assert ix.tolist()==b['indices'];vs=[g['gain_bits'] for g in gs];ds=[math.fsum(vs[i] for i in row)/len(gs) for row in ix];assert all(abs(x-y)<=1e-10 for x,y in zip(ds,b['draws']));drawschecked+=len(ds);summary=dict(mean=math.fsum(vs)/len(gs),low=quantile(ds,.025),high=quantile(ds,.975),negative_groups=sum(v<0 for v in vs),singlepage_groups=sum(g['singlepage_identity'] for g in gs),equal_group_bits_per_glyph=math.fsum(g['gain_bits']/g['glyphs'] for g in gs)/len(gs),pooled_bits_per_glyph=math.fsum(vs)/sum(g['glyphs'] for g in gs));near_tree(summary,b['summary']);near_tree(summary,load(f'{folder}/summary.json')['summary']);configs.append(summary)
    if all(s['mean']>.10 and s['low']>0 for s in configs):outcome='LEAF_EXCESS_COHERENCE_SUPPORTED'
    elif all(s['mean']<-.10 and s['high']<0 for s in configs):outcome='PAGE_RESET_PREDICTIVE_ADVANTAGE'
    else:outcome='UNRESOLVED_AT_REGISTERED_MARGIN'
    s=load('results/E1147/v1/summary.json');assert outcome==s['outcome']==c['outcome'];near_tree(configs,s['configurations']);save('results/E1147/audit.json',dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,groups=done,lines=lines,page_components=pages,singlepage_identities=single,bootstrap_draws=drawschecked,max_density_residual=maxdensity,original_metadata_or_protected_or_image_reads=0,newfit=False,same_individual_page_marginals_by_construction=True));print('E1147auditPASS',outcome,done,flush=True)
if __name__=='__main__':main()
