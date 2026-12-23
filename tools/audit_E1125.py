"""Independent absorbing normalizers, conditional scores and paired accounting."""
import sys,time,json,random
from pathlib import Path
from fractions import Fraction as F
from math import log2,fsum
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,IDENTITY,load,gz,sha
from tools.E1125_selection_oracle import absorbing
from tools.audit_E1124 import close
COMPONENTS=('full','selection','conditional')
def score_oracle(full,pr,pc):
    losses=dict(RESET=full['RESET']+pr,CONTINUOUS=full['CONTINUOUS']+pc);a=full['RESET']-full['CONTINUOUS'];b=pr-pc;c=losses['RESET']-losses['CONTINUOUS']
    return dict(old_full_losses_bits=full,conditional_losses_bits=losses,gains_bits=dict(full=a,selection=b,conditional=c),accounting_residual=c-a-b)
def summary_oracle(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];assert len({r['fold'] for r in rs})==1;n=sum(r['n_gaps']+1 for r in rs)
        loss={m:fsum(r['score']['conditional_losses_bits'][m] for r in rs)/n for m in ('RESET','CONTINUOUS')}
        gains={c:fsum(r['score']['gains_bits'][c] for r in rs)/n for c in COMPONENTS};groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),glyphs=n,gains=gains,losses=loss))
    n=sum(r['n_gaps']+1 for r in rows);out=dict(lines=len(rows),glyphs=n,groups=groups,gains={},losses={m:dict(equal_group=fsum(g['losses'][m] for g in groups)/len(groups),pooled=fsum(r['score']['conditional_losses_bits'][m] for r in rows)/n) for m in ('RESET','CONTINUOUS')})
    rng=random.Random(1125);draws={c:[] for c in COMPONENTS};residual=0.
    for _ in range(2000):
        indices=[rng.randrange(len(groups)) for _ in groups];means={c:fsum(groups[i]['gains'][c] for i in indices)/len(groups) for c in COMPONENTS}
        residual=max(residual,abs(means['conditional']-means['full']-means['selection']))
        for c in COMPONENTS:draws[c].append(means[c])
    for c in COMPONENTS:
        vs=sorted(draws[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n)
        for k,q in (('low',.025),('high',.975)):
            x=q*1999;i=int(x);entry[k]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    assert residual<=1e-9;out['max_bootstrap_accounting_residual']=residual;return out
def outcome_oracle(summaries):
    vals=[s['gains']['conditional'] for s in summaries]
    if all(v['equal_group']>.01 and v['low']>0 for v in vals):return 'CONT_RETAINS_ELIGIBLE_ADVANTAGE'
    if all(v['equal_group']<-.01 and v['high']<0 for v in vals):return 'RESET_ELIGIBLE_ADVANTAGE'
    return 'NEITHER_FROZEN_MARGIN'
def main():
    start=time.monotonic();reg=load('data/metadata/E1125_preregistration.json');manifest=load('results/E1122/manifest.json')
    packets=[reg,manifest,load('results/E1124/manifest.json'),load('data/metadata/E1124_code_freeze.json'),load('data/metadata/E1125_code_freeze.json'),load('results/E1125/production_output_freeze.json')]
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    assert not (R/'results/E1125/v1/audit.json').exists();summaries=[];details=[];nlines=0;maxprob=0.;maxlog=0.;maxscore=0.
    for view in ('ZL_EVA','IT_EVA'):
        folder=f'results/E1125/v1/{view}';allrows=records(view,manifest);rows=[]
        for fold in range(5):
            fit,target=partition(allrows,fold);np=f'{folder}/normalizer_fold{fold}.json.gz';norm=gz(np);mp=f'results/E1124/v1/{view}/model_fold{fold}.json.gz';model=gz(mp)
            assert norm['fold']==fold and norm['model_path']==mp and norm['model_sha256']==sha(mp) and norm['before_target_scores']
            assert model['fit_source_indices']==[r['source_index'] for r in fit] and model['evaluation_source_indices']==[r['source_index'] for r in target]
            rp=model['reset_model_path'];assert norm['reset_model_path']==rp and norm['reset_model_sha256']==sha(rp);rho=F(load(rp)['rho']);exact=(1-rho)**2
            assert norm['RESET']['probability_exact']==str(exact);pr=log2(exact.numerator)-log2(exact.denominator);assert abs(pr-norm['RESET']['log2_probability'])<=1e-9
            oracle=absorbing(model['model']['lm'],deadline=start+reg['phase_seconds']);p=norm['CONTINUOUS']['probability'];pc=oracle['log2_probability'];dense=norm['CONTINUOUS']
            assert oracle['lower']-1e-11<=p<=oracle['upper']+1e-11 and abs(pc-dense['log2_probability'])<=1e-9
            assert not dense['new_fit'] and dense['states_count']==len(dense['states'])==len(dense['h1'])==len(dense['h2'])==675
            maxprob=max(maxprob,abs(p-oracle['probability']));maxlog=max(maxlog,abs(pc-dense['log2_probability']));details.append(dict(configuration=view,fold=fold,RESET_probability_exact=str(exact),CONTINUOUS=dense['probability'],independent_absorption=oracle))
            for r in target:
                identity={k:r[k] for k in IDENTITY};i=r['source_index'];oldpath=f'results/E1124/v1/{view}/fold{fold}/evaluation_{i}.json.gz';old=gz(oldpath);saved=gz(f'{folder}/fold{fold}/evaluation_{i}.json.gz')
                assert all(old[k]==saved[k]==v for k,v in identity.items());assert old['cuts']==list(r['cuts']) and len(r['cuts'])+1==saved['actual_words']>=3
                assert saved['original_path']==oldpath and saved['original_sha256']==sha(oldpath) and saved['normalizer_path']==np and saved['normalizer_sha256']==sha(np)
                full={m:old['score']['losses_bits'][m]['full'] for m in ('RESET','CONTINUOUS')};value=score_oracle(full,pr,pc);close(value,saved['score'])
                maxscore=max(maxscore,max(abs(value['gains_bits'][c]-saved['score']['gains_bits'][c]) for c in COMPONENTS));rows.append(dict(**identity,score=value));nlines+=1
            assert time.monotonic()-start<reg['phase_seconds'];print(view,fold,'bounded absorption and eligible-line scores verified',round(time.monotonic()-start,2),flush=True)
        summary=summary_oracle(rows);summary.update(configuration=view,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows));close(summary,load(f'{folder}/summary.json'));summaries.append(summary)
    outcome=outcome_oracle(summaries);close(dict(outcome=outcome,configurations=summaries),load('results/E1125/v1/summary.json'))
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    audit=dict(independent_absorbing_audit=True,outcome=outcome,line_identities=nlines,normalizers=10,bootstrap_draws=4000,max_event_probability_difference=maxprob,
        max_lognormalizer_difference=maxlog,max_gain_bits_difference=maxscore,details=details,seconds=time.monotonic()-start,new_fit=False,new_raw_source=False,protected_scope=False)
    with (R/'results/E1125/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
    print('E1125 audit PASS',outcome,nlines,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
