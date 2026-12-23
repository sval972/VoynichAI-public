"""Independent absorbing/backward count marginals and charged line score audit."""
import sys,time,json,random
from pathlib import Path
from math import log,fsum
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,load,gz,sha,IDENTITY
from tools.E1128_inputs import verify,baseline
from tools.E1128_count_oracle import CountOracle,fit_independently,independent_score
from tools.audit_E1124 import close
MODELS=('CONT','WORD','GLYPH');CONTRASTS=('G_over_W','G_over_CONT','W_over_CONT')
def summary_independently(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];assert len({r['fold'] for r in rs})==1;n=len(rs);glyphs=sum(r['n_gaps']+1 for r in rs)
        loss={m:fsum(r['score']['losses_bits'][m] for r in rs)/n for m in MODELS};gain=dict(G_over_W=loss['WORD']-loss['GLYPH'],G_over_CONT=loss['CONT']-loss['GLYPH'],W_over_CONT=loss['CONT']-loss['WORD'])
        gl={m:fsum(r['score']['losses_bits'][m] for r in rs)/glyphs for m in MODELS};gg=dict(G_over_W=gl['WORD']-gl['GLYPH'],G_over_CONT=gl['CONT']-gl['GLYPH'],W_over_CONT=gl['CONT']-gl['WORD'])
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=n,glyphs=glyphs,losses=loss,gains=gain,per_glyph_losses=gl,per_glyph_gains=gg))
    n=len(rows);glyphs=sum(r['n_gaps']+1 for r in rows);out=dict(lines=n,glyphs=glyphs,groups=groups,gains={},losses={m:dict(equal_group=fsum(g['losses'][m] for g in groups)/len(groups),pooled=fsum(r['score']['losses_bits'][m] for r in rows)/n,
        per_glyph_equal_group=fsum(g['per_glyph_losses'][m] for g in groups)/len(groups),per_glyph_pooled=fsum(r['score']['losses_bits'][m] for r in rows)/glyphs) for m in MODELS})
    rng=random.Random(1128);draws={c:[] for c in CONTRASTS};residual=0.
    for _ in range(2000):
        chosen=[rng.randrange(len(groups)) for _ in groups];means={c:fsum(groups[i]['gains'][c] for i in chosen)/len(groups) for c in CONTRASTS};residual=max(residual,abs(means['G_over_W']-means['G_over_CONT']+means['W_over_CONT']))
        for c in CONTRASTS:draws[c].append(means[c])
    for c in CONTRASTS:
        vs=sorted(draws[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n,
            per_glyph_equal_group=fsum(g['per_glyph_gains'][c] for g in groups)/len(groups),per_glyph_pooled=fsum(r['score']['gains_bits'][c] for r in rows)/glyphs)
        for key,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[key]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    assert residual<=1e-9;out['max_bootstrap_accounting_residual']=residual;return out
def outcome_independently(summaries):
    if all(s['gains']['G_over_W']['equal_group']>.05 and s['gains']['G_over_W']['low']>0 and s['gains']['G_over_CONT']['equal_group']>.05 and s['gains']['G_over_CONT']['low']>0 for s in summaries):return 'GLYPH_BUDGET_JOINT_ADVANTAGE'
    if all(s['gains']['G_over_W']['equal_group']<-.05 and s['gains']['G_over_W']['high']<0 and s['gains']['W_over_CONT']['equal_group']>.05 and s['gains']['W_over_CONT']['low']>0 for s in summaries):return 'WORD_BUDGET_JOINT_ADVANTAGE'
    return 'NO_JOINT_BUDGET_WINNER'
def main():
    start=time.monotonic();reg=load('data/metadata/E1128_preregistration.json');manifest=load('results/E1122/manifest.json')
    packets=[reg,manifest,load('results/E1124/manifest.json'),load('results/E1125/manifest.json'),load('data/metadata/E1125_code_freeze.json'),load('data/metadata/E1128_code_freeze.json'),load('results/E1128/production_output_freeze.json')]
    for packet in packets:verify(packet)
    assert not (R/'results/E1128/v1/audit.json').exists();summaries=[];nlines=0;nk=0;nl=0;maxkernel=0.;maxlog=0.;maxscore=0.;absorption=[]
    for view in ('ZL_EVA','IT_EVA'):
        folder=f'results/E1128/v1/{view}';allrows=records(view,manifest);rows=[];details=[]
        for fold in range(5):
            fit,target=partition(allrows,fold);cp=f'results/E1124/v1/{view}/model_fold{fold}.json.gz';old=gz(cp)
            assert old['fit_source_indices']==[r['source_index'] for r in fit] and old['evaluation_source_indices']==[r['source_index'] for r in target]
            npth=f'results/E1125/v1/{view}/normalizer_fold{fold}.json.gz';norm=gz(npth);assert norm['model_path']==cp and norm['model_sha256']==sha(cp)
            wf=fit_independently([len(r['cuts'])+1 for r in fit]);gf=fit_independently([len(r['stream']) for r in fit]);fitpath=f'{folder}/fit_fold{fold}.json';savedfit=load(fitpath)
            detail=dict(fold=fold,WORD=wf,GLYPH=gf,fit_source_indices=[r['source_index'] for r in fit],evaluation_source_indices=[r['source_index'] for r in target],fit_groups=sorted({r['group'] for r in fit}),
                evaluation_groups=sorted({r['group'] for r in target}),source_manifest_sha256=sha('results/E1122/manifest.json'),bindings={p:sha(p) for p in (cp,npth)},before_target_scores=True)
            close(detail,savedfit);details.append(dict(fold=fold,WORD=wf,GLYPH=gf))
            max_k=max(len(r['cuts'])+1 for r in target);max_l=max(len(r['stream']) for r in target);kernelpath=f'{folder}/kernel_fold{fold}.json.gz';stored=gz(kernelpath);kernel=stored['kernel']
            assert stored['fold']==fold and stored['fit_path']==fitpath and stored['fit_sha256']==sha(fitpath) and stored['max_k']==max_k and stored['max_l']==max_l and stored['before_target_scores']
            oracle=CountOracle(old['model']['lm']).absorb(deadline=start+reg['phase_seconds']);word=oracle.word_logs(max_k);glyph=oracle.glyph_logs(max_l);absorption.append(dict(configuration=view,fold=fold,**oracle.absorption))
            assert kernel['glyph_alphabet']==list(oracle.gs) and kernel['states_count']==675 and kernel['max_equation_residual']<=1e-11 and kernel['max_word_row_mass_residual']<=1e-11 and kernel['max_glyph_mass_residual']<=1e-11
            for name,a,b in (('t0',oracle.t0,kernel['t0']),('r0',oracle.r0,kernel['r0']),('t',oracle.t,kernel['t']),('B',oracle.B,kernel['B']),('event',oracle.event_mass,kernel['event_mass'])):
                diff=float(np.max(np.abs(np.asarray(a)-np.asarray(b))));assert diff<=1e-11,(name,diff);maxkernel=max(maxkernel,diff)
            assert abs(oracle.event_mass-norm['CONTINUOUS']['probability'])<=1e-11
            eventlog=norm['CONTINUOUS']['log2_probability']*log(2);assert abs(stored['old_event_log']-eventlog)<=1e-9
            for original,reported in ((word,stored['word_count_logs']),(glyph,stored['glyph_count_joint_E_logs'])):
                assert len(original)==len(reported)
                for a,b in zip(original,reported):
                    if a is None:assert b is None
                    else:diff=abs(a-b);assert diff<=1e-9;maxlog=max(maxlog,diff)
            nk+=max_k;nl+=max_l-2
            for r in target:
                identity={key:r[key] for key in IDENTITY};k=len(r['cuts'])+1;l=len(r['stream']);source=baseline(view,fold,r);saved=gz(f'{folder}/fold{fold}/evaluation_{r["source_index"]}.json.gz')
                assert all(saved[key]==value for key,value in identity.items()) and saved['k']==k and saved['l']==l and saved['bindings']==source['bindings']
                assert saved['fit_path']==fitpath and saved['fit_sha256']==sha(fitpath) and saved['kernel_path']==kernelpath and saved['kernel_sha256']==sha(kernelpath)
                value=independent_score(source['full'],eventlog,k,l,word[k],glyph[l],wf,gf);close(value,saved['score']);assert abs(value['losses_bits']['CONT']-source['eligible_bits'])<=1e-9
                maxscore=max(maxscore,max(abs(value['gains_bits'][c]-saved['score']['gains_bits'][c]) for c in CONTRASTS));rows.append(dict(**identity,score=value));nlines+=1;assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
            print(view,fold,'independent absorption/backward coefficients/charged scores verified',round(time.monotonic()-start,2),flush=True)
        s=summary_independently(rows);s.update(configuration=view,model_details=details,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows),max_budget_ratio_residual=max(r['score']['budget_ratio_residual'] for r in rows));close(s,load(f'{folder}/summary.json'));summaries.append(s)
    outcome=outcome_independently(summaries);close(dict(outcome=outcome,configurations=summaries),load('results/E1128/v1/summary.json'))
    for packet in packets:verify(packet)
    audit=dict(independent_budget_audit=True,outcome=outcome,line_identities=nlines,budget_mean_fits=20,word_count_coefficients=nk,glyph_count_coefficients=nl,bootstrap_draws=4000,
        max_kernel_difference=maxkernel,max_count_log_difference=maxlog,max_gain_bits_difference=maxscore,absorption=absorption,seconds=time.monotonic()-start,new_budget_fits=True,new_character_fit=False,new_raw_source=False,protected_scope=False)
    with (R/'results/E1128/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
    print('E1128 audit PASS',outcome,nlines,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
