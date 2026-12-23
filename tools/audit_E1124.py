"""Independent line-prefix/count rebuild and context-dictionary spacing audit."""
import sys,time,json,random
from fractions import Fraction as F
from pathlib import Path
from math import log,fsum
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import records,partition,GLYPHS,IDENTITY,load,gz,sha
from tools.E1124_line_oracle import LineOracle
from tools.audit_E1112 import prior_snapshot
COMPONENTS=('full','glyph','mask');MODELS=('RESET','CONTINUOUS')

def close(a,b,path=''):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for k in a:close(a[k],b[k],path+'/'+str(k))
    elif isinstance(a,(list,tuple)):
        assert len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):close(x,y,path+'/'+str(i))
    elif isinstance(a,float):assert abs(a-b)<=1e-9,(path,a,b)
    else:assert a==b,(path,a,b)
def render_independently(row):
    out=[];cutset=set(row['cuts'])
    for i,u in enumerate(row['stream']):
        if i in cutset:out.append(' ')
        out.append(u)
    return tuple(out)
def score_independently(reset,pred,lp,cuts):
    conditional=lp-pred['log_partition'];selected=set(cuts);expected=1+fsum(pred['marginals']);actual=len(cuts)+1
    continuous=dict(brier_sum=fsum((v-(i in selected))**2 for i,v in enumerate(pred['marginals'],1)),expected_words=expected,actual_words=actual,
        count_squared_error=(expected-actual)**2,count_bias=expected-actual)
    logs=dict(RESET=dict(full=reset['log_numerator'],glyph=reset['log_numerator']-reset['log_probability'],mask=reset['log_probability']),
        CONTINUOUS=dict(full=lp,glyph=pred['log_partition'],mask=conditional))
    losses={m:{c:-logs[m][c]/log(2) for c in COMPONENTS} for m in MODELS};gains={c:losses['RESET'][c]-losses['CONTINUOUS'][c] for c in COMPONENTS}
    cal={m:{k:v[k] for k in ('brier_sum','expected_words','actual_words','count_squared_error','count_bias')} for m,v in (('RESET',reset),('CONTINUOUS',continuous))}
    return dict(log_probabilities=logs,losses_bits=losses,gains_bits=gains,calibration=cal,accounting_residual=gains['full']-gains['glyph']-gains['mask'])
def summary_independently(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];n=sum(r['n_gaps']+1 for r in rs);ng=n-len(rs);assert len({r['fold'] for r in rs})==1
        losses={m:{c:fsum(r['score']['losses_bits'][m][c] for r in rs)/n for c in COMPONENTS} for m in MODELS}
        gains={c:losses['RESET'][c]-losses['CONTINUOUS'][c] for c in COMPONENTS}
        cal={m:dict(brier=fsum(r['score']['calibration'][m]['brier_sum'] for r in rs)/ng,
            count_mse=fsum(r['score']['calibration'][m]['count_squared_error'] for r in rs)/len(rs),count_bias=fsum(r['score']['calibration'][m]['count_bias'] for r in rs)/len(rs)) for m in MODELS}
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),glyphs=n,gaps=ng,losses=losses,gains=gains,calibration=cal))
    n=sum(r['n_gaps']+1 for r in rows);ng=n-len(rows)
    out=dict(lines=len(rows),glyphs=n,gaps=ng,groups=groups,gains={},
        group_losses={m:{c:fsum(g['losses'][m][c] for g in groups)/len(groups) for c in COMPONENTS} for m in MODELS},
        pooled_losses={m:{c:fsum(r['score']['losses_bits'][m][c] for r in rows)/n for c in COMPONENTS} for m in MODELS},
        calibration={m:{k:fsum(g['calibration'][m][k] for g in groups)/len(groups) for k in ('brier','count_mse','count_bias')} for m in MODELS},
        pooled_calibration={m:dict(brier=fsum(r['score']['calibration'][m]['brier_sum'] for r in rows)/ng,
            count_mse=fsum(r['score']['calibration'][m]['count_squared_error'] for r in rows)/len(rows),count_bias=fsum(r['score']['calibration'][m]['count_bias'] for r in rows)/len(rows)) for m in MODELS})
    rng=random.Random(1124);samples={c:[] for c in COMPONENTS};residual=0.
    for _ in range(2000):
        chosen=[rng.randrange(len(groups)) for _ in groups]
        means={c:fsum(groups[i]['gains'][c] for i in chosen)/len(groups) for c in COMPONENTS};residual=max(residual,abs(means['full']-means['glyph']-means['mask']))
        for c in COMPONENTS:samples[c].append(means[c])
    for c in COMPONENTS:
        vs=sorted(samples[c]);entry=dict(equal_group=fsum(g['gains'][c] for g in groups)/len(groups),pooled=fsum(r['score']['gains_bits'][c] for r in rows)/n)
        for k,q in (('low',.025),('high',.975)):
            pos=1999*q;i=int(pos);entry[k]=vs[i]+(pos-i)*(vs[i+1]-vs[i])
        out['gains'][c]=entry
    assert residual<=1e-9;out['max_bootstrap_accounting_residual']=residual
    return out
def outcome_independently(summaries):
    def check(s,positive):
        f=s['gains']['full'];m=s['gains']['mask']['equal_group'];delta=s['calibration']['RESET']['count_mse']-s['calibration']['CONTINUOUS']['count_mse']
        return (f['equal_group']>.01 and f['low']>0 and m>0 and delta>0) if positive else (f['equal_group']<-.01 and f['high']<0 and m<0 and delta<0)
    if all(check(s,True) for s in summaries):return 'CONTINUOUS_JOINT_ADVANTAGE'
    if all(check(s,False) for s in summaries):return 'RESET_JOINT_ADVANTAGE'
    return 'NO_JOINT_WINNER'
def dimensions_independently(s):return dict(events=s['total'],order0_rows=len(s['c0']),order1_rows=len(s['c1']),order2_rows=len(s['c2']),alphabet_events=len(s['alphabet']),roles=sorted({r['role'] for r in s['c0']}))
def main():
    start=time.monotonic();reg=load('data/metadata/E1124_preregistration.json');manifest=load('results/E1122/manifest.json')
    packets=(reg,manifest,load('results/E1123/manifest.json'),load('data/metadata/E1122_code_freeze.json'),load('data/metadata/E1124_code_freeze.json'),load('results/E1124/production_output_freeze.json'))
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    assert not (R/'results/E1124/v1/audit.json').exists();summaries=[];nlines=0;npost=0;maxlog=0.;maxmarg=0.;maxbits=0.;ncounts=0
    for view in ('ZL_EVA','IT_EVA'):
        folder=f'results/E1124/v1/{view}';allrows=records(view,manifest);rows=[];details=[]
        for fold in range(5):
            fit,target=partition(allrows,fold);snapshot=prior_snapshot([(render_independently(r),'LINE') for r in fit],(*GLYPHS,' '),' ')['lm'];oracle=LineOracle(snapshot)
            mp=f'{folder}/model_fold{fold}.json.gz';model=gz(mp);close(snapshot,model['model']['lm']);ncounts+=snapshot['total']
            assert model['fit_source_indices']==[r['source_index'] for r in fit] and model['evaluation_source_indices']==[r['source_index'] for r in target]
            assert model['fit_groups']==sorted({r['group'] for r in fit}) and model['evaluation_groups']==sorted({r['group'] for r in target})
            assert model['source_bindings']=={r[k]:sha(r[k]) for r in allrows for k in ('original_prediction_path','original_evaluation_path')}
            assert model['model']['glyph_alphabet']==list(GLYPHS) and model['model']['after_SPACE_glyphs_only'] and model['model']['proper_stop_within_two_steps']
            assert model['model']['first_probabilities']=={u:str(p) for u,p in oracle.first.items()}
            lower=F(1,10*snapshot['total']+len(snapshot['alphabet'])+1)*F(20,snapshot['total']+20)**2
            assert F(model['model']['raw_EOS_lower_bound'])==lower>0
            rp=f'results/E1122/v1/{view}/model_fold{fold}.json';rm=load(rp);oldpath=rm['original_model_path'];old=gz(oldpath)
            assert model['reset_model_path']==rp and model['reset_model_sha256']==sha(rp) and model['reset_prior_path']==oldpath and model['reset_prior_sha256']==sha(oldpath)==rm['original_model_sha256']
            continuous_dim=dimensions_independently(snapshot);reset_dim=dimensions_independently(old['word']['prior']['lm'])
            close(continuous_dim,model['continuous_dimensions']);close(reset_dim,model['reset_dimensions']);details.append(dict(fold=fold,continuous_dimensions=continuous_dim,reset_dimensions=reset_dim))
            for r in target:
                identity={k:r[k] for k in IDENTITY};index=r['source_index'];pp=f'{folder}/fold{fold}/prediction_{index}.json.gz';p=gz(pp);e=gz(f'{folder}/fold{fold}/evaluation_{index}.json.gz')
                assert all(p[k]==e[k]==v for k,v in identity.items());assert p['model_path']==mp and p['model_sha256']==sha(mp) and not p['held_count_input'] and p['primary_prefix_law'] and p['secondary_given_glyphs']
                assert p['stream']==list(r['stream']) and e['cuts']==list(r['cuts']) and e['observed_spaced_line']==list(render_independently(r))
                assert e['prediction_path']==pp and e['prediction_sha256']==sha(pp)
                for k in ('original_prediction_path','original_evaluation_path'):assert e[k]==r[k] and e[k.replace('_path','_sha256')]==sha(r[k])
                independent=oracle.predict(r['stream']);observed=render_independently(r);lp=oracle.full_log_probability(observed);pred=p['prediction']
                assert len(independent['marginals'])==len(pred['marginals'])==r['n_gaps']
                for a,b in zip(independent['marginals'],pred['marginals']):
                    diff=abs(a-b);assert diff<=1e-10;maxmarg=max(maxmarg,diff);npost+=1
                maxlog=max(maxlog,abs(independent['log_partition']-pred['log_partition']),abs(lp-e['direct_continuous_full_log_probability']));assert maxlog<=1e-9
                # Independently evaluate every saved edge and end factor, not only the final sums.
                from tools.E1112_word_oracle import S,END
                stream=r['stream'];assert abs(pred['initial_log_factor']-oracle.initial[stream[0]])<=1e-9
                for i,matrix in enumerate(pred['potentials'],1):
                    for a in (0,1):
                        context=(S,stream[i-1]) if i==1 else ((' ',stream[i-1]) if a else stream[i-2:i]);raw=oracle.rowlog(context)
                        weights=(raw[stream[i]],raw[' ']+oracle.rowlog((stream[i-1],' '))[stream[i]])
                        for b,w in enumerate(weights):assert abs(w-matrix[a][b])<=1e-9
                for b,w in enumerate(pred['terminal_logs']):
                    context=(S,stream[-1]) if len(stream)==1 else ((' ',stream[-1]) if b else stream[-2:]);assert abs(w-oracle.rowlog(context)[END])<=1e-9
                assert abs(r['reset']['log_numerator']-r['old_prediction']['log_partition']-r['reset']['log_probability'])<=1e-9
                value=score_independently(r['reset'],independent,lp,r['cuts']);close(value,e['score']);maxbits=max(maxbits,max(abs(value['gains_bits'][c]-e['score']['gains_bits'][c]) for c in COMPONENTS))
                rows.append(dict(**identity,score=value));nlines+=1;assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
            print(view,fold,'independent line prefixes/counts/all-mask factors verified',round(time.monotonic()-start,2),flush=True)
        summary=summary_independently(rows);summary.update(configuration=view,model_details=details,max_line_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows));close(summary,load(f'{folder}/summary.json'));summaries.append(summary)
    outcome=outcome_independently(summaries);close(dict(outcome=outcome,configurations=summaries),load('results/E1124/v1/summary.json'))
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    audit=dict(independent_line_audit=True,outcome=outcome,line_identities=nlines,cut_posteriors=npost,count_events_rebuilt=ncounts,model_fits_rebuilt=10,bootstrap_draws=4000,
        max_log_difference=maxlog,max_marginal_difference=maxmarg,max_gain_bits_difference=maxbits,seconds=time.monotonic()-start,new_raw_source=False,protected_source=False)
    with (R/'results/E1124/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
    print('E1124 audit PASS',outcome,nlines,npost,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
