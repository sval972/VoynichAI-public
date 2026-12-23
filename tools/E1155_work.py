"""Matched-marginal length-only study with independent backward audit branch."""
import sys,time,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1155_io import load,sha,write,gz,models,minimal,independent_minimal
from src.statistics.invariant_wordshape import forward
from tools.E1155_oracle import backward
from src.statistics.word_budget_sampling import ConditionalWordSampler
from tools.E1128_count_oracle import CountOracle
from src.statistics.persistent_profiles import mixtures
from tools.E1142_profile_oracle import integrated
from src.statistics.profile_joint_generation import count_log
from tools.E1144_oracle import count_log as oracle_count
from tools.audit_E1141 import near_tree,quantile

def decision(ss):
    if all(s['mean']>.01 and s['low']>0 for s in ss):return 'PERSISTENT_RENAMING_INVARIANT_SHAPE_INFORMATION'
    if all(s['mean']<-.01 and s['high']<0 for s in ss):return 'IID_SHAPE_ADVANTAGE'
    return 'UNRESOLVED_INVARIANT_SHAPE'

def resample(gs,seed,audit):
    ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(gs),size=(2000,len(gs)));vs=[g['gain_bits']/g['observed_words'] for g in gs];ds=[math.fsum(vs[i] for i in row)/len(gs) for row in ix] if audit else np.array(vs)[ix].mean(axis=1).tolist();s=dict(mean=math.fsum(vs)/len(gs),low=quantile(ds,.025) if audit else float(np.quantile(ds,.025)),high=quantile(ds,.975) if audit else float(np.quantile(ds,.975)),negative_groups=sum(v<0 for v in vs),pooled_bits_per_observed_word=math.fsum(g['gain_bits'] for g in gs)/sum(g['observed_words'] for g in gs));return dict(indices=ix.tolist(),draws=ds,summary=s)

def run(audit=False):
    start=time.monotonic();reg=load('data/metadata/E1155_preregistration.json');assert load('data/metadata/E1155_qualification.json')['feasible']
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    for p,h in load('data/metadata/E1151_model_freeze.json')['bindings'].items():assert sha(p)==h,p
    out='results/E1155/v1';done=0;steps=0;maxline=0.;maxgroup=0.;maxarrival=0.;checks=0;groupsdone=0;configs=[]
    def budget():assert time.monotonic()-start<900 and steps<=500000 and sum(x.stat().st_size for x in (R/out).rglob('*') if x.is_file())<128*1024**2
    if audit:
        assert load(f'{out}/complete.json')['outcome']!='UNASSESSABLE_SUPPORT'
        for p,h in load('results/E1155/production_output_freeze.json')['bindings'].items():assert sha(p)==h,p
    else:(R/out).mkdir(parents=True,exist_ok=False)
    try:
        bundle=models();manifest=load('results/E1150/manifest.json')['bindings'];split=load('data/metadata/folio_split.json');frames={};readies=[]
        for view in ('ZL_EVA','IT_EVA'):
            byfold={};rows=[]
            for f in range(5):
                paths=sorted(p for p in manifest if p.startswith(f'results/E1150/v1/{view}/fold{f}/prediction_') and p.endswith('.json.gz'));rs=[(independent_minimal if audit else minimal)(p,manifest,split,reg['fit_groups'],view,f) for p in paths];byfold[f]=rs;rows+=rs
            assert len(rows)=={'ZL_EVA':682,'IT_EVA':1575}[view] and len({r['source_index'] for r in rows})==len(rows);ready=dict(configuration=view,lines=len(rows),groups=len({r['group'] for r in rows}),ready=len(rows)>=100 and len({r['group'] for r in rows})>=10);readies.append(ready);frames[view]=byfold
            if audit:near_tree(dict(rows=rows,readiness=ready),gz(f'{out}/{view}/length_frame.json.gz'))
            else:write(f'{out}/{view}/length_frame.json.gz',dict(rows=rows,readiness=ready),True)
        if not all(x['ready'] for x in readies):outcome='UNASSESSABLE_SUPPORT'
        else:
            for vi,view in enumerate(('ZL_EVA','IT_EVA')):
                gs=[];viewdone=0
                for f in bundle[view]:
                    j=f['fold'];engines={};ks=f['kernels']['models']['FULL_PROFILE']
                    for c in ('A','B'):
                        e=(CountOracle if audit else ConditionalWordSampler)(f['profiles'][c]);engines[c]=e;assert list(e.gs)==ks[c]['glyphs']
                        if not audit:
                            r0=e.first@e.absorb[:e.g,1:];residual=max(abs(x-y) for x,y in zip(r0,ks[c]['arrival_mass']));assert residual<=1e-10;maxarrival=max(maxarrival,residual)
                    groups={}
                    for r in frames[view][j]:
                        parts={c:(backward if audit else forward)(engines[c],ks[c],r['lengths'],r['K']) for c in ('A','B')};ells={c:x['conditional_shape_log_probability'] for c,x in parts.items()};steps+=sum(x['propagation_steps'] for x in parts.values());one=(integrated if audit else mixtures)([ells],f['prior_A']);assert one['GROUP_STYLE']==one['IID_STYLE'];checks+=1;z=dict(**r,components=parts,component_log_probabilities=ells,single_line_marginals_identical=True);path=f'{out}/{view}/fold{j}/prediction_{r["source_index"]}.json.gz'
                        if audit:
                            old=gz(path);near_tree({k:v for k,v in z.items() if k!='components'},{k:v for k,v in old.items() if k!='components'});near_tree(parts,old['components']);maxline=max(maxline,*[abs(parts[c]['conditional_shape_log_probability']-old['components'][c]['conditional_shape_log_probability']) for c in ('A','B')])
                        else:write(path,z,True)
                        groups.setdefault(r['group'],[]).append(z);done+=1;viewdone+=1
                        if done%25==0:budget()
                    for g,rs in sorted(groups.items()):
                        common=(oracle_count if audit else count_log)([r['K'] for r in rs],f['mu']);style=(integrated if audit else mixtures)([r['component_log_probabilities'] for r in rs],f['prior_A']);lps={m:common+style[m] for m in ('GROUP_STYLE','IID_STYLE')};gain=(lps['GROUP_STYLE']-lps['IID_STYLE'])/math.log(2);z=dict(group=g,fold=j,lines=len(rs),source_indices=[r['source_index'] for r in rs],observed_words=sum(r['observed_words'] for r in rs),common_count_log_probability=common,full_length_record_log_probabilities=lps,gain_bits=gain);path=f'{out}/{view}/group_{g}.json'
                        if len(rs)==1:assert gain==0
                        if audit:old=load(path);near_tree(z,old);maxgroup=max(maxgroup,abs(gain-old['gain_bits']))
                        else:write(path,z)
                        gs.append(z);groupsdone+=1
                    budget();print('audit' if audit else 'producer',view,j,done,steps,round(time.monotonic()-start,2),flush=True)
                gs.sort(key=lambda g:g['group']);b=resample(gs,1155000+vi,audit);path=f'{out}/{view}/bootstrap.json'
                if audit:near_tree(b,load(path))
                else:write(path,b)
                configs.append(dict(configuration=view,summary=b['summary'],lines=viewdone,groups=len(gs),observed_words=sum(g['observed_words'] for g in gs)))
            outcome=decision([c['summary'] for c in configs])
        summary=dict(outcome=outcome,configurations=configs,readiness=readies,no_glyph_identities_or_firstword_given=True,newfit=False);receipt=dict(outcome=outcome,seconds=time.monotonic()-start,lines=done,groups=groupsdone,propagation_steps=steps,single_line_marginal_checks=checks,max_line_residual=maxline,max_group_gain_residual=maxgroup,max_rebuilt_arrival_residual=maxarrival)
        if audit:near_tree(summary,load(f'{out}/summary.json'));write('results/E1155/audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{out}/summary.json',summary);write(f'{out}/complete.json',receipt);budget();write('results/E1155/production_output_freeze.json',dict(bindings={x.relative_to(R).as_posix():sha(x.relative_to(R)) for x in (R/out).rglob('*') if x.is_file()}))
        print('E1155auditPASS' if audit else 'E1155complete',outcome,flush=True)
    except BaseException as e:
        write('results/E1155/original_audit_failure.json' if audit else f'{out}/FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,lines=done,propagation_steps=steps));raise
if __name__=='__main__':run(audit='--audit'in sys.argv)
