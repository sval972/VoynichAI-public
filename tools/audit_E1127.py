"""Independent exact whole-word density and complete-line/count-cancel audit."""
import sys,time,json,random
from pathlib import Path
from fractions import Fraction as F
from math import log,fsum
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,load,gz,sha,IDENTITY
from tools.E1127_inputs import verify,line_inputs
from tools.E1127_word_oracle import WordOracle,independent_score
from tools.audit_E1124 import close
MODELS=('LMRESET','CONT','MIXRESET');CONTRASTS=('MIX_over_LM','MIX_over_CONT','CONT_over_LM')
def summarize_independently(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];assert len({r['fold'] for r in rs})==1;n=sum(r['n_gaps']+1 for r in rs)
        loss={m:fsum(r['score']['losses_bits'][m] for r in rs)/n for m in MODELS};gain=dict(MIX_over_LM=loss['LMRESET']-loss['MIXRESET'],MIX_over_CONT=loss['CONT']-loss['MIXRESET'],CONT_over_LM=loss['LMRESET']-loss['CONT'])
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),glyphs=n,losses=loss,gains=gain))
    n=sum(r['n_gaps']+1 for r in rows);out=dict(lines=len(rows),glyphs=n,groups=groups,gains={},losses={m:dict(equal_group=fsum(g['losses'][m] for g in groups)/len(groups),pooled=fsum(r['score']['losses_bits'][m] for r in rows)/n) for m in MODELS})
    rng=random.Random(1127);samples={c:[] for c in CONTRASTS};residual=0.
    for _ in range(2000):
        indices=[rng.randrange(len(groups)) for _ in groups];values={c:fsum(groups[i]['gains'][c] for i in indices)/len(groups) for c in CONTRASTS}
        residual=max(residual,abs(values['MIX_over_LM']-values['MIX_over_CONT']-values['CONT_over_LM']))
        for c in CONTRASTS:samples[c].append(values[c])
    for c in CONTRASTS:
        vs=sorted(samples[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n)
        for key,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[key]=vs[i]+(x-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    assert residual<=1e-9;out['max_bootstrap_accounting_residual']=residual;return out
def outcome_independently(summaries):
    good=all(s['gains'][c]['equal_group']>.01 and s['gains'][c]['low']>0 for c in ('MIX_over_LM','MIX_over_CONT') for s in summaries)
    return 'MIX_LINE_BENCHMARK_ADVANTAGE' if good else 'FULL_LINE_CRITERION_NOT_MET'
def main():
    start=time.monotonic();reg=load('data/metadata/E1127_preregistration.json');manifest=load('results/E1122/manifest.json')
    packets=[reg,manifest,load('results/E1120/manifest.json'),load('results/E1121/manifest.json'),load('results/E1124/manifest.json'),load('results/E1125/manifest.json'),load('data/metadata/E1127_code_freeze.json'),load('results/E1127/production_output_freeze.json')]
    for packet in packets:verify(packet)
    assert not (R/'results/E1127/v1/audit.json').exists();summaries=[];nlines=0;nwords=0;maxword=0.;maxscore=0.;maxcancel=0.
    for view in ('ZL_EVA','IT_EVA'):
        folder=f'results/E1127/v1/{view}';allrows=records(view,manifest);rows=[];details=[]
        for fold in range(5):
            fit,target=partition(allrows,fold);mp=f'results/E1120/v2/{view}/model_fold{fold}.json.gz';model=gz(mp);oracle=WordOracle(model['word'])
            assert set(model['fit_source_indices'])=={r['source_index'] for r in fit} and set(model['evaluation_source_indices'])=={r['source_index'] for r in target}
            rp=f'results/E1122/v1/{view}/model_fold{fold}.json';reset=load(rp);assert reset['original_model_path']==mp and reset['original_model_sha256']==sha(mp)
            np=f'results/E1125/v1/{view}/normalizer_fold{fold}.json.gz';norm=gz(np);assert norm['reset_model_path']==rp and norm['reset_model_sha256']==sha(rp)
            ns=dict(MIXRESET=norm['RESET']['log2_probability']*log(2),LMRESET=norm['RESET']['log2_probability']*log(2),CONT=norm['CONTINUOUS']['log2_probability']*log(2));rho=F(reset['rho'])
            assert abs(ns['LMRESET']-2*log(float(1-rho)))<=1e-9
            lex=next(row for row in model['word']['prior']['words'] if row['role']=='ALL')['entries'];detail=dict(fold=fold,rho=reset['rho'],vocabulary=len(lex),fit_words=sum(n for w,n in lex),word_order2_rows=len(model['word']['prior']['lm']['c2']),
                normalizer_logs=ns,fit_source_indices=[r['source_index'] for r in fit],evaluation_source_indices=[r['source_index'] for r in target],bindings={p:sha(p) for p in (mp,rp,np)})
            close(detail,load(f'{folder}/model_fold{fold}.json'));details.append(detail)
            for r in target:
                identity={k:r[k] for k in IDENTITY};old=line_inputs(view,fold,r);saved=gz(f'{folder}/fold{fold}/evaluation_{r["source_index"]}.json.gz')
                assert all(saved[k]==v for k,v in identity.items()) and saved['cuts']==list(r['cuts']) and saved['bindings']==old['bindings']
                bounds=(0,*r['cuts'],len(r['stream']));words=[r['stream'][a:b] for a,b in zip(bounds,bounds[1:])];assert old['mix']['words']==[list(w) for w in words] and len(words)>=3
                mixed,char=oracle.logs(words);assert len(mixed)==len(char)==len(saved['mix_word_logs'])==len(saved['lm_word_logs'])==len(words)
                for j,(a,b) in enumerate(zip(bounds,bounds[1:])):
                    for value,stored,frozen in ((mixed[j],saved['mix_word_logs'][j],old['mix']['word_segment_logs'][a][b-a-1]),(char[j],saved['lm_word_logs'][j],old['lm']['lm_segment_logs'][a][b-a-1])):
                        difference=max(abs(value-stored),abs(value-frozen));assert difference<=1e-9;maxword=max(maxword,difference)
                assert abs(fsum(mixed)-old['mix']['evaluation']['WORD_QY']['log_numerator'])<=1e-9 and abs(fsum(char)-old['lm']['evaluation']['LM']['log_numerator'])<=1e-9
                raw=dict(LMRESET=old['full']['score']['log_probabilities']['RESET']['full'],CONT=old['full']['score']['log_probabilities']['CONTINUOUS']['full']);assert abs(raw['LMRESET']-r['reset']['log_numerator'])<=1e-9
                value=independent_score(mixed,char,rho,raw,ns);close(value,saved['score'])
                for m,om in (('LMRESET','RESET'),('CONT','CONTINUOUS')):assert abs(value['losses_bits'][m]-old['eligible']['score']['conditional_losses_bits'][om])<=1e-9
                maxscore=max(maxscore,max(abs(value['gains_bits'][c]-saved['score']['gains_bits'][c]) for c in CONTRASTS));maxcancel=max(maxcancel,abs(value['stopping_cancellation_residual']))
                rows.append(dict(**identity,score=value));nlines+=1;nwords+=len(words);assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
            print(view,fold,'exact word densities/count cancellation/full scores verified',round(time.monotonic()-start,2),flush=True)
        s=summarize_independently(rows);s.update(configuration=view,model_details=details,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows),max_stopping_cancellation_residual=max(abs(r['score']['stopping_cancellation_residual']) for r in rows));close(s,load(f'{folder}/summary.json'));summaries.append(s)
    outcome=outcome_independently(summaries);close(dict(outcome=outcome,configurations=summaries),load('results/E1127/v1/summary.json'))
    for packet in packets:verify(packet)
    audit=dict(independent_exact_word_audit=True,outcome=outcome,line_identities=nlines,word_density_pairs=nwords,bootstrap_draws=4000,max_word_log_difference=maxword,
        max_gain_bits_difference=maxscore,max_stopping_cancellation_residual=maxcancel,seconds=time.monotonic()-start,new_fit=False,new_raw_source=False,protected_scope=False)
    with (R/'results/E1127/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
    print('E1127 audit PASS',outcome,nlines,nwords,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
