"""Independent new-law/count/identity/mask and paired-score audit; no raw source."""
import gzip,hashlib,json,sys,time,random
from pathlib import Path
from math import fsum
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1121_lm_oracle import LMOracle
from tools.E1120_mask_oracle_v2 import evaluate
from tools.audit_E1112 import prior_snapshot
NAMES=('GAP4','MIX','LM');PAIRS={'mix_over_lm':('LM','MIX'),'lm_over_gap':('GAP4','LM')}
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def scores(rows):
    groups=[]
    for g in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==g];n=sum(r['n_gaps'] for r in rs);assert len({r['fold'] for r in rs})==1
        loss={m:fsum(r['evaluation'][m]['bits'] for r in rs)/n for m in NAMES};brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rs)/n for m in NAMES}
        groups.append(dict(group=g,fold=rs[0]['fold'],lines=len(rs),n_gaps=n,losses=loss,brier=brier,gains={k:loss[a]-loss[b] for k,(a,b) in PAIRS.items()}))
    n=sum(r['n_gaps'] for r in rows);out=dict(lines=len(rows),n_gaps=n,groups=groups,group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in NAMES},
        pooled_losses={m:fsum(r['evaluation'][m]['bits'] for r in rows)/n for m in NAMES},group_brier={m:fsum(g['brier'][m] for g in groups)/len(groups) for m in NAMES},
        pooled_brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rows)/n for m in NAMES},gains={})
    rng=random.Random(1121);samples={k:[] for k in PAIRS}
    for _ in range(2000):
        indices=[rng.randrange(len(groups)) for _ in groups]
        for k in PAIRS:samples[k].append(fsum(groups[i]['gains'][k] for i in indices)/len(groups))
    for k,(a,b) in PAIRS.items():
        ordered=sorted(samples[k]);entry=dict(equal_group=out['group_losses'][a]-out['group_losses'][b],pooled=out['pooled_losses'][a]-out['pooled_losses'][b])
        for field,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[field]=ordered[i]+(x-i)*(ordered[i+1]-ordered[i])
        out['gains'][k]=entry
    g=out['gains']['mix_over_lm'];out['primary']=g['equal_group']>.005 and g['low']>0;out['calibration']=out['group_brier']['MIX']<out['group_brier']['LM']
    return out
def close(a,b,path=''):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for k in a:close(a[k],b[k],path+'/'+str(k))
    elif isinstance(a,(tuple,list)):
        assert len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):close(x,y,path+'/'+str(i))
    elif isinstance(a,float):assert abs(a-b)<=1e-9,(path,a,b)
    else:assert a==b,(path,a,b)
def main():
    start=time.monotonic();reg=load('data/metadata/E1121_preregistration.json')
    packets=[reg,load('results/E1120/manifest.json'),load('data/metadata/E1121_code_freeze.json'),load('results/E1121/production_output_freeze.json')]
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    assert not (R/'results/E1121/v1/audit.json').exists();summaries=[];nlines=0;nweights=0;nmarginals=0;maxweight=0.;maxbits=0.;maxmarginal=0.
    for view in ('ZL_EVA','IT_EVA'):
        folder=f'results/E1121/v1/{view}';rows=[];meta=[];seen=set()
        for fold in range(5):
            oldmodelpath=f'results/E1120/v2/{view}/model_fold{fold}.json.gz';oldmodel=gz(oldmodelpath);snapshot=oldmodel['word'];original=snapshot['prior'];records=[]
            for r in original['words']:
                for w,n in r['entries']:records.extend([(tuple(w),r['role'])]*n)
            assert prior_snapshot(records,snapshot['alphabet'],None)==original
            model=LMOracle(snapshot);detail=dict(fold=fold,original_model_path=oldmodelpath,original_model_sha256=sha(oldmodelpath),**model.snapshot())
            assert detail==load(f'{folder}/model_fold{fold}.json');meta.append(detail)
            assert not set(oldmodel['fit_groups'])&set(oldmodel['evaluation_groups'])
            for index in oldmodel['evaluation_source_indices']:
                assert index not in seen;seen.add(index);oldpath=f'results/E1120/v2/{view}/fold{fold}/line_{index}.json.gz';old=gz(oldpath);stored=gz(f'{folder}/fold{fold}/line_{index}.json.gz')
                assert old['fold']==fold and old['group'] in oldmodel['evaluation_groups'] and old['group'] not in oldmodel['fit_groups']
                stream=tuple(u for w in old['words'] for u in w);cuts=[];offset=0
                for w in old['words'][:-1]:offset+=len(w);cuts.append(offset)
                assert tuple(old['stream'])==stream and old['cuts']==cuts and old['n_words']==len(cuts)+1 and old['n_gaps']==len(stream)-1
                identity={k:old[k] for k in ('source_index','locus','page','group','fold','n_gaps','n_words')}
                for k,v in dict(**identity,original_path=oldpath,original_sha256=sha(oldpath),stream=list(stream),cuts=cuts).items():assert stored[k]==v,k
                assert stored['evaluation']['MIX']==old['evaluation']['WORD_QY'] and stored['evaluation']['GAP4']==old['evaluation']['GAP4']
                weights=model.weights(stream);assert len(weights)==len(stored['lm_segment_logs'])
                for a,b in zip(weights,stored['lm_segment_logs']):
                    assert len(a)==len(b)
                    for x,y in zip(a,b):d=abs(x-y);assert d<=1e-9;maxweight=max(maxweight,d);nweights+=1
                ev=evaluate(weights,tuple(cuts));saved=stored['evaluation']['LM'];close(ev,saved);maxbits=max(maxbits,abs(ev['bits']-saved['bits']))
                for a,b in zip(ev['marginals'],saved['marginals']):d=abs(a-b);assert d<=1e-10;maxmarginal=max(maxmarginal,d);nmarginals+=1
                rows.append(dict(**identity,evaluation=dict(GAP4=old['evaluation']['GAP4'],MIX=old['evaluation']['WORD_QY'],LM=ev)));nlines+=1
                assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
            print(view,fold,'all count identities/new segments/masks verified',round(time.monotonic()-start,2),flush=True)
        summary=scores(rows);summary.update(configuration=view,model_details=meta,max_expected_cut_residual=max(r['evaluation']['LM']['expected_cut_residual'] for r in rows));close(summary,load(f'{folder}/summary.json'));summaries.append(summary)
    outcome='LEXICAL_MASK_CONTRIBUTION_SUPPORTED' if all(s['primary'] and s['calibration'] for s in summaries) else 'LEXICAL_CONTRIBUTION_NOT_ESTABLISHED'
    close(dict(outcome=outcome,configurations=summaries),load('results/E1121/v1/summary.json'))
    for packet in packets:
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    with (R/'results/E1121/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(dict(independent_audit=True,outcome=outcome,line_identities=nlines,segment_weights=nweights,
        cut_marginals=nmarginals,complete_mask_densities=nlines,bootstrap_draws=4000,max_segment_log_difference=maxweight,max_line_bits_difference=maxbits,max_marginal_difference=maxmarginal,
        seconds=time.monotonic()-start,new_raw_source=False,E1120_source_audit_reused=True),f,indent=2);f.write('\n')
    print('E1121 audit PASS',outcome,nlines,nweights,nmarginals,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
