"""Independent unrestricted segment audit and postfreeze same-count identity check."""
import gzip,hashlib,json,sys,time,random
from pathlib import Path
from math import fsum,log
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1122_gap_oracle import SegmentOracle,score_segments,conditioned_control
NAMES=('GAP4_FREE','STATE_FREE')
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def close(a,b,path=''):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for k in a:close(a[k],b[k],path+'/'+str(k))
    elif isinstance(a,(tuple,list)):
        assert len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):close(x,y,path+'/'+str(i))
    elif isinstance(a,float):assert abs(a-b)<=1e-9,(path,a,b)
    else:assert a==b,(path,a,b)
def summary_scores(rows):
    groups=[]
    for g in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==g];n=sum(r['n_gaps'] for r in rs);assert len({r['fold'] for r in rs})==1
        loss={m:fsum(r['evaluation'][m]['bits'] for r in rs)/n for m in NAMES};brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rs)/n for m in NAMES}
        mse={m:fsum(r['evaluation'][m]['count_squared_error'] for r in rs)/len(rs) for m in NAMES};bias={m:fsum(r['evaluation'][m]['count_bias'] for r in rs)/len(rs) for m in NAMES}
        groups.append(dict(group=g,fold=rs[0]['fold'],lines=len(rs),n_gaps=n,losses=loss,brier=brier,count_mse=mse,count_bias=bias,gain=loss['GAP4_FREE']-loss['STATE_FREE']))
    n=sum(r['n_gaps'] for r in rows);out=dict(lines=len(rows),n_gaps=n,groups=groups,group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in NAMES},
        pooled_losses={m:fsum(r['evaluation'][m]['bits'] for r in rows)/n for m in NAMES},group_brier={m:fsum(g['brier'][m] for g in groups)/len(groups) for m in NAMES},
        pooled_brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rows)/n for m in NAMES},group_count_mse={m:fsum(g['count_mse'][m] for g in groups)/len(groups) for m in NAMES},
        pooled_count_mse={m:fsum(r['evaluation'][m]['count_squared_error'] for r in rows)/len(rows) for m in NAMES},group_count_bias={m:fsum(g['count_bias'][m] for g in groups)/len(groups) for m in NAMES},
        pooled_count_bias={m:fsum(r['evaluation'][m]['count_bias'] for r in rows)/len(rows) for m in NAMES})
    rng=random.Random(1122);draws=[]
    for _ in range(2000):
        chosen=[rng.randrange(len(groups)) for _ in groups];draws.append(fsum(groups[i]['gain'] for i in chosen)/len(groups))
    draws.sort();gain=dict(equal_group=out['group_losses']['GAP4_FREE']-out['group_losses']['STATE_FREE'],pooled=out['pooled_losses']['GAP4_FREE']-out['pooled_losses']['STATE_FREE'])
    for field,q in (('low',.025),('high',.975)):
        x=1999*q;i=int(x);gain[field]=draws[i]+(x-i)*(draws[i+1]-draws[i])
    out['gain']=gain;out['primary']=gain['equal_group']>.01 and gain['low']>0;out['marginal_calibration']=out['group_brier']['STATE_FREE']<out['group_brier']['GAP4_FREE'];out['count_calibration']=out['group_count_mse']['STATE_FREE']<out['group_count_mse']['GAP4_FREE']
    return out
def gap_score(ps,cuts):
    lp=fsum(log(p) if i in cuts else log(1-p) for i,p in enumerate(ps,1));expected=1+fsum(ps);actual=len(cuts)+1
    return dict(log_numerator=lp,log_probability=lp,bits=-lp/log(2),brier_sum=fsum((p-int(i in cuts))**2 for i,p in enumerate(ps,1)),
        expected_words=expected,actual_words=actual,count_squared_error=(expected-actual)**2,count_bias=expected-actual)
def main():
    start=time.monotonic();reg=load('data/metadata/E1122_preregistration.json');packets=[reg,load('results/E1120/manifest.json'),load('results/E1121/manifest.json'),load('data/metadata/E1122_code_freeze.json'),load('results/E1122/production_output_freeze.json')]
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    for path in ('data/metadata/E1120_preregistration.json','data/metadata/E1120_v2_code_freeze.json','data/metadata/E1121_preregistration.json','data/metadata/E1121_code_freeze.json'):
        for p,h in load(path)['bindings'].items():
            if p.endswith('.py') and p.startswith(('src/','tools/','tests/')):assert sha(p)==h,p
    assert not (R/'results/E1122/v1/audit.json').exists();summaries=[];nlines=0;nfactors=0;nmarginals=0;maxbit=0.;maxmarginal=0.;maxsame=0.
    for view in ('ZL_EVA','IT_EVA'):
        folder=f'results/E1122/v1/{view}';rows=[];details=[];seen=set()
        for fold in range(5):
            oldmodelpath=f'results/E1120/v2/{view}/model_fold{fold}.json.gz';oldmodel=gz(oldmodelpath);oracle=SegmentOracle(oldmodel)
            assert len(set(oldmodel['fit_source_indices']))==len(oldmodel['fit_source_indices']) and not set(oldmodel['fit_groups'])&set(oldmodel['evaluation_groups'])
            detail=dict(fold=fold,original_model_path=oldmodelpath,original_model_sha256=sha(oldmodelpath),**oracle.snapshot());assert detail==load(f'{folder}/model_fold{fold}.json');details.append(detail)
            for index in oldmodel['evaluation_source_indices']:
                assert index not in seen;seen.add(index);basepath=f'results/E1120/v2/{view}/fold{fold}/line_{index}.json.gz';base=gz(basepath);priorpath=f'results/E1121/v1/{view}/fold{fold}/line_{index}.json.gz';prior=gz(priorpath)
                assert prior['original_path']==basepath and prior['original_sha256']==sha(basepath)
                assert prior['fold']==fold and prior['group'] in oldmodel['evaluation_groups'] and prior['group'] not in oldmodel['fit_groups']
                assert prior['stream']==base['stream'] and prior['cuts']==base['cuts'];stream=tuple(prior['stream']);cuts=tuple(prior['cuts'])
                prediction_path=f'{folder}/fold{fold}/prediction_{index}.json.gz';pred=gz(prediction_path);result=gz(f'{folder}/fold{fold}/evaluation_{index}.json.gz')
                identity={k:prior[k] for k in ('source_index','locus','page','group','fold','n_gaps')}
                for k,v in identity.items():assert pred[k]==result[k]==v
                assert pred['stream']==list(stream) and pred['held_count_input'] is False
                assert result['prediction_path']==prediction_path and result['prediction_sha256']==sha(prediction_path)
                assert result['original_path']==priorpath and result['original_sha256']==sha(priorpath) and result['original_base_path']==basepath and result['original_base_sha256']==sha(basepath)
                assert result['cuts']==list(cuts) and result['actual_words']==len(cuts)+1==base['n_words']
                state=pred['predictions']['STATE_FREE'];gap=pred['predictions']['GAP4_FREE'];assert state['all_masks'] and gap['all_masks'] and not state['held_count_input'] and not gap['held_count_input']
                assert gap['marginals']==base['gap_probabilities'] and gap['log_partition']==0.;assert abs(gap['expected_words']-(1+fsum(gap['marginals'])))<=1e-10
                # Independent unrestricted segment summation: no original k argument.
                independent=oracle.predict(stream);assert abs(state['log_partition']-independent['log_partition'])<=1e-9
                assert abs(state['expected_words']-independent['expected_words'])<=1e-9
                for a,b in zip(state['marginals'],independent['marginals']):
                    d=abs(a-b);assert d<=1e-10;maxmarginal=max(maxmarginal,d);nmarginals+=1
                # Check every local factor directly from independently rebuilt LM rows.
                lm=oracle.lm;rho=oracle.rho;first=lm.first;target=lm.targets[None];m=lm.m_L
                initial=log(float(rho))+first[stream[0]]+log(float(target/m if stream[0]=='q' else (1-target)/(1-m)))
                assert abs(initial-state['initial_log_factor'])<=1e-9
                for i,matrix in enumerate(state['potentials'],1):
                    for a in (0,1):
                        context=('<START>',stream[i-1]) if i==1 or a else stream[i-2:i];row=lm.row(context);t=lm.targets[stream[i-1]=='y'];factor=t/m if stream[i]=='q' else (1-t)/(1-m)
                        expected=[row[stream[i]],row['<EOS>']+log(float(1-rho))+first[stream[i]]+log(float(factor))]
                        for x,y in zip(matrix[a],expected):assert abs(x-y)<=1e-9;nfactors+=1
                for b in (0,1):
                    context=('<START>',stream[-1]) if b or len(stream)==1 else stream[-2:];assert abs(state['terminal_logs'][b]-lm.row(context)['<EOS>'])<=1e-9
                ev=dict(STATE_FREE=score_segments(independent,cuts),GAP4_FREE=gap_score(gap['marginals'],cuts))
                for name in NAMES:
                    close(ev[name],result['evaluation'][name]);maxbit=max(maxbit,abs(ev[name]['bits']-result['evaluation'][name]['bits']))
                # POST-PRODUCTION-FREEZE control only: original k may enter this check.
                control=conditioned_control(state,cuts);old=prior['evaluation']['LM']
                d=abs(control['log_probability']-old['log_probability']);assert d<=1e-9;maxsame=max(maxsame,d)
                for a,b in zip(control['marginals'],old['marginals']):assert abs(a-b)<=1e-10
                rows.append(dict(**identity,evaluation=ev));nlines+=1
                assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
            print(view,fold,'unrestricted segment and same-k controls verified',round(time.monotonic()-start,2),flush=True)
        summary=summary_scores(rows);summary.update(configuration=view,model_details=details);close(summary,load(f'{folder}/summary.json'));summaries.append(summary)
    outcome='COUNT_FREE_STATE_SUPPORTED' if all(s['primary'] and s['marginal_calibration'] and s['count_calibration'] for s in summaries) else 'CRITERION_NOT_MET'
    close(dict(outcome=outcome,configurations=summaries),load('results/E1122/v1/summary.json'))
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    with (R/'results/E1122/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(dict(independent_segment_audit=True,outcome=outcome,line_identities=nlines,
        local_factor_entries=nfactors,cut_marginals=nmarginals,complete_mask_densities=2*nlines,same_k_postfreeze_controls=nlines,bootstrap_draws=4000,
        max_line_bits_difference=maxbit,max_marginal_difference=maxmarginal,max_same_k_log_probability_difference=maxsame,
        seconds=time.monotonic()-start,held_count_input_to_predictions=False,new_raw_source=False),f,indent=2);f.write('\n')
    print('E1122 audit PASS',outcome,nlines,nfactors,nmarginals,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
