"""Independent posterior smoothing/count convolution, baseline and score audit."""
import gzip,hashlib,json,sys,time,random
from pathlib import Path
from math import fsum,exp
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1123_projection_oracle import independent_projection,independent_score
from tools.E1122_gap_oracle import conditioned_control
COMPONENTS=('total','placement','count');MODELS=('COUPLED','PRODUCT')
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def close(a,b,path=''):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for k in a:close(a[k],b[k],path+'/'+str(k))
    elif isinstance(a,(list,tuple)):
        assert len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):close(x,y,path+'/'+str(i))
    elif isinstance(a,float):assert abs(a-b)<=1e-9,(path,a,b)
    else:assert a==b,(path,a,b)
def summarize_independently(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];assert len({r['fold'] for r in rs})==1;n=sum(r['n_gaps'] for r in rs)
        losses={m:{c:fsum(r['score']['losses_bits'][m][c] for r in rs)/n for c in COMPONENTS} for m in MODELS}
        gains={c:fsum(r['score']['gains_bits'][c] for r in rs)/n for c in COMPONENTS};assert abs(gains['total']-gains['placement']-gains['count'])<=1e-9
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),n_gaps=n,losses=losses,gains=gains))
    n=sum(r['n_gaps'] for r in rows);out=dict(lines=len(rows),n_gaps=n,groups=groups,gains={},
        group_losses={m:{c:fsum(g['losses'][m][c] for g in groups)/len(groups) for c in COMPONENTS} for m in MODELS},
        pooled_losses={m:{c:fsum(r['score']['losses_bits'][m][c] for r in rows)/n for c in COMPONENTS} for m in MODELS})
    rng=random.Random(1123);samples={c:[] for c in COMPONENTS};residual=0.
    for _ in range(2000):
        indices=[rng.randrange(len(groups)) for _ in groups];means={c:fsum(groups[i]['gains'][c] for i in indices)/len(groups) for c in COMPONENTS}
        residual=max(residual,abs(means['total']-means['placement']-means['count']))
        for c in COMPONENTS:samples[c].append(means[c])
    for c in COMPONENTS:
        ordered=sorted(samples[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n)
        for field,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[field]=ordered[i]+(x-i)*(ordered[i+1]-ordered[i])
        out['gains'][c]=entry
    assert residual<=1e-9;out['primary']=out['gains']['total']['equal_group']>.005 and out['gains']['total']['low']>0
    out['placement_support']=out['gains']['placement']['equal_group']>.005 and out['gains']['placement']['low']>0;out['max_bootstrap_accounting_residual']=residual
    return out
def main():
    start=time.monotonic();reg=load('data/metadata/E1123_preregistration.json');oldmanifest=load('results/E1122/manifest.json');samekmanifest=load('results/E1121/manifest.json')
    packets=[reg,oldmanifest,samekmanifest,load('data/metadata/E1123_code_freeze.json'),load('results/E1123/production_output_freeze.json')]
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    assert not (R/'results/E1123/v1/audit.json').exists();summaries=[];nlines=0;npost=0;ncoef=0;maxmarginal=0.;maxlogs=0.;maxscore=0.;maxbrier=0.;maxcountmean=0.
    for view in ('ZL_EVA','IT_EVA'):
        folder=f'results/E1123/v1/{view}';rows=[];seen=set()
        for fold in range(5):
            prefix=f'results/E1122/v1/{view}/fold{fold}/prediction_';paths=sorted(p for p in oldmanifest['bindings'] if p.startswith(prefix) and p.endswith('.json.gz'));assert paths
            for oldpath in paths:
                original=gz(oldpath);state=original['predictions']['STATE_FREE'];index=original['source_index'];assert index not in seen and original['fold']==fold;seen.add(index)
                identity={k:original[k] for k in ('source_index','locus','page','group','fold','n_gaps')}
                projectionpath=f'{folder}/fold{fold}/projection_{index}.json.gz';stored=gz(projectionpath);result=gz(f'{folder}/fold{fold}/evaluation_{index}.json.gz')
                for k,v in identity.items():assert stored[k]==result[k]==v
                assert stored['original_prediction_path']==oldpath and stored['original_prediction_sha256']==sha(oldpath)
                assert result['projection_path']==projectionpath and result['projection_sha256']==sha(projectionpath)
                oracle=independent_projection(state);p=stored['projection'];assert not p['held_count_input'] and not p['new_fit']
                assert len(oracle['binary_logs'])==len(p['binary_log_probabilities'])==original['n_gaps']
                for a,b in zip(oracle['binary_logs'],p['binary_log_probabilities']):
                    for x,y in zip(a,b):d=abs(x-y);assert d<=1e-9;maxlogs=max(maxlogs,d)
                assert len(oracle['marginals'])==len(p['marginals'])==len(state['marginals'])==original['n_gaps']
                for a,b,old in zip(oracle['marginals'],p['marginals'],state['marginals']):
                    d=max(abs(a-b),abs(a-old),abs(b-old));assert d<=1e-10;maxmarginal=max(maxmarginal,d);npost+=1
                assert len(oracle['count_logs'])==len(p['count_log_probabilities'])==original['n_gaps']+1
                for a,b in zip(oracle['count_logs'],p['count_log_probabilities']):d=abs(a-b);assert d<=1e-9;maxlogs=max(maxlogs,d);ncoef+=1
                assert abs(fsum(exp(v) for v in oracle['count_logs'])-1)<=1e-10
                mean=fsum((i+1)*exp(v) for i,v in enumerate(oracle['count_logs']));dm=max(abs(mean-state['expected_words']),abs(oracle['expected_words']-state['expected_words']));assert dm<=1e-9;maxcountmean=max(maxcountmean,dm)
                assert abs(oracle['log_partition']-state['log_partition'])<=1e-9
                assert abs(p['recovered_state_log_partition']-oracle['log_partition'])<=1e-9 and abs(p['expected_words']-oracle['expected_words'])<=1e-9
                assert abs(p['count_log_mass'])<=1e-10 and abs(p['count_mean_difference'])<=1e-9
                evalpath=oldpath.replace('/prediction_','/evaluation_');evaluation=gz(evalpath);assert result['original_evaluation_path']==evalpath and result['original_evaluation_sha256']==sha(evalpath)
                assert evaluation['prediction_path']==oldpath and evaluation['prediction_sha256']==sha(oldpath)
                priorpath=evaluation['original_path'];assert samekmanifest['bindings'][priorpath]==evaluation['original_sha256'];prior=gz(priorpath)
                assert result['same_k_path']==priorpath and result['same_k_sha256']==sha(priorpath)
                cuts=tuple(evaluation['cuts']);assert result['cuts']==list(cuts)==prior['cuts']
                for k,v in identity.items():assert evaluation[k]==prior[k]==v
                baseline=evaluation['evaluation']['STATE_FREE'];same=prior['evaluation']['LM'];control=conditioned_control(state,cuts)
                assert abs(control['log_probability']-same['log_probability'])<=1e-9
                state_count=control['log_partition']-state['log_partition'];assert abs(state_count-(baseline['log_probability']-same['log_probability']))<=1e-9
                value=independent_score(oracle,cuts,baseline['log_probability'],same['log_probability'],baseline['brier_sum']);close(value,result['score'])
                for c in COMPONENTS:maxscore=max(maxscore,abs(value['gains_bits'][c]-result['score']['gains_bits'][c]))
                maxbrier=max(maxbrier,abs(value['marginal_brier_difference']));assert maxbrier<=1e-9
                assert abs(value['accounting_residual'])<=1e-9
                rows.append(dict(**identity,score=value));nlines+=1;assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
            print(view,fold,'posteriors/count polynomials/baselines/decomposition verified',round(time.monotonic()-start,2),flush=True)
        summary=summarize_independently(rows);summary.update(configuration=view,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows),max_marginal_brier_difference=max(abs(r['score']['marginal_brier_difference']) for r in rows))
        close(summary,load(f'{folder}/summary.json'));summaries.append(summary)
    outcome='COUPLING_BEYOND_MARGINALS_AND_COUNT_SUPPORTED' if all(s['primary'] and s['placement_support'] for s in summaries) else 'CRITERION_NOT_MET'
    close(dict(outcome=outcome,configurations=summaries),load('results/E1123/v1/summary.json'))
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    with (R/'results/E1123/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(dict(independent_projection_audit=True,outcome=outcome,line_identities=nlines,cut_posteriors=npost,count_coefficients=ncoef,
        same_k_baseline_controls=nlines,bootstrap_draws=4000,max_marginal_difference=maxmarginal,max_log_probability_difference=maxlogs,max_gain_bits_difference=maxscore,
        max_brier_identity_difference=maxbrier,max_count_mean_identity_difference=maxcountmean,seconds=time.monotonic()-start,new_raw_source=False,new_fit=False),f,indent=2);f.write('\n')
    print('E1123 audit PASS',outcome,nlines,npost,ncoef,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
