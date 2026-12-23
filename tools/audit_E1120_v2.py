"""Independent E1120 v2 source/count/segment/mask/marginal/score audit."""
import gzip,hashlib,json,sys,time,random
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as F
from math import fsum
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1120_mask_oracle import WordOracle,gap_counts,gap_probabilities,graphic_weights,cuts_for
from tools.E1120_mask_oracle_v2 import evaluate
from tools.audit_E1112 import prior_snapshot
from tools.E1112_word_oracle import OraclePrior
NAMES=('GAP4','WORD_QY');ALPHABET=tuple('abcdefghijklmnopqrstuvxyz')
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def check_scores(rows):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==group];n=sum(r['n_gaps'] for r in rs);assert n>0
        losses={m:fsum(r['evaluation'][m]['bits'] for r in rs)/n for m in NAMES};brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rs)/n for m in NAMES}
        groups.append(dict(group=group,fold=rs[0]['fold'],lines=len(rs),n_gaps=n,losses=losses,brier=brier,
            gain=losses['GAP4']-losses['WORD_QY'],brier_gain=brier['GAP4']-brier['WORD_QY']))
    n=sum(r['n_gaps'] for r in rows);out=dict(lines=len(rows),n_gaps=n,groups=groups,
        group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in NAMES},pooled_losses={m:fsum(r['evaluation'][m]['bits'] for r in rows)/n for m in NAMES},
        group_brier={m:fsum(g['brier'][m] for g in groups)/len(groups) for m in NAMES},pooled_brier={m:fsum(r['evaluation'][m]['brier_sum'] for r in rows)/n for m in NAMES})
    rng=random.Random(1120);draws=[]
    for _ in range(2000):
        indices=[rng.randrange(len(groups)) for _ in groups];draws.append(fsum(groups[i]['gain'] for i in indices)/len(groups))
    ordered=sorted(draws);gain=dict(equal_group=out['group_losses']['GAP4']-out['group_losses']['WORD_QY'],pooled=out['pooled_losses']['GAP4']-out['pooled_losses']['WORD_QY'])
    for field,q in (('low',.025),('high',.975)):
        x=1999*q;i=int(x);gain[field]=ordered[i]+(x-i)*(ordered[i+1]-ordered[i])
    out['gain']=gain;out['brier_gain']=dict(equal_group=out['group_brier']['GAP4']-out['group_brier']['WORD_QY'],pooled=out['pooled_brier']['GAP4']-out['pooled_brier']['WORD_QY'])
    out['primary']=gain['equal_group']>.01 and gain['low']>0;out['calibration']=out['brier_gain']['equal_group']>0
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
    start=time.monotonic();reg=load('data/metadata/E1120_preregistration.json')
    for packet in (reg,load('data/metadata/E1120_v1_pre_native_park.json'),load('data/metadata/E1120_v2_preregistration.json'),load('data/metadata/E1120_v2_code_freeze.json'),load('results/E1120/v2_production_output_freeze.json')):
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    assert not (R/'results/E1120/v2/audit.json').exists()
    split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];members=load('results/E030/v1/memberships.json');source=[]
    with gzip.open(R/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as f:
        for index,text in enumerate(f):
            r=json.loads(text);assert r['split']==split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
            if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((index,r))
    counts=Counter();summaries=[];maximum_weight_difference=0.;maximum_score_difference=0.;maximum_marginal_difference=0.
    for view in ('ZL','IT'):
        folder=f'results/E1120/v2/{view}_EVA';selected=sorted([(i,r) for i,r in source if r['view']==view+'|strict-v1'],key=lambda item:item[1]['locus_id'])
        assert [r['locus_id'] for _,r in selected]==sorted(members[view+'|strict-v1|native'])
        lines=[]
        for index,r in selected:
            words=[tuple(w) for w in r['tokens']];assert len(words)>=3 and all(w and set(w)<=set(ALPHABET) for w in words)
            lines.append(dict(source_index=index,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=folds[r['folio_group']],words=words))
        scored=[];details=[]
        for fold in range(5):
            fitting=[l for l in lines if l['fold']!=fold];evaluation=[l for l in lines if l['fold']==fold]
            fitgroups=sorted({l['group'] for l in fitting});evalgroups=sorted({l['group'] for l in evaluation});assert not set(fitgroups)&set(evalgroups)
            prior=prior_snapshot([(w,'ALL') for l in fitting for w in l['words']],ALPHABET,None);qcounts={False:Counter(),True:Counter()}
            for l in fitting:
                for a,b in zip(l['words'],l['words'][1:]):qcounts[a[-1]=='y'][b[0]=='q']+=1
            word=WordOracle(prior,qcounts);mass=OraclePrior(prior,'q').mass('ALL',True);gs=gap_counts([l['words'] for l in fitting])
            ws=dict(alphabet=list(ALPHABET),q='q',y='y',prior=prior,first_q_mass=str(mass),
                qcounts=[dict(previous_y=b,counts={str(int(flag)):n for flag,n in sorted(c.items())}) for b,c in sorted(qcounts.items())],
                adjusted_q={str(b):str(p) for b,p in word.adjust.items()})
            model=dict(fold=fold,fit_groups=fitgroups,evaluation_groups=evalgroups,fit_source_indices=[l['source_index'] for l in fitting],evaluation_source_indices=[l['source_index'] for l in evaluation],word=ws,gap=gs)
            assert json.loads(json.dumps(model))==gz(f'{folder}/model_fold{fold}.json.gz')
            n=prior['lm']['total'];bound=F(1,10*n+len(ALPHABET)+1)*F(20,n+20)**2
            fitdetail=dict(fold=fold,fit_lines=len(fitting),evaluation_lines=len(evaluation),fit_words=sum(len(l['words']) for l in fitting),
                word_vocabulary=sum(len(r['entries']) for r in prior['words']),word_lm_order2_contexts=len(prior['lm']['c2']),gap_pair_contexts=len(gs['pairs']),gap_four_contexts=len(gs['quads']),word_EOS_lower_bound=str(bound))
            assert fitdetail==load(f'{folder}/fold{fold}_complete.json')['fit_detail'];details.append(fitdetail)
            for line in evaluation:
                stream,cuts=cuts_for(line['words']);stored=gz(f'{folder}/fold{fold}/line_{line["source_index"]}.json.gz')
                for k,v in dict(**line,stream=stream,cuts=cuts,n_words=len(line['words']),n_gaps=len(stream)-1).items():assert json.loads(json.dumps(v))==stored[k],k
                ps=gap_probabilities(gs,stream);weights=word.weights(stream)
                assert len(ps)==len(stored['gap_probabilities'])
                for a,b in zip(ps,stored['gap_probabilities']):assert abs(a-b)<=1e-10;counts['gap_probabilities']+=1
                assert len(weights)==len(stored['word_segment_logs'])
                for a,b in zip(weights,stored['word_segment_logs']):
                    assert len(a)==len(b)
                    for x,y in zip(a,b):
                        d=abs(x-y);assert d<=1e-9,(view,line['locus'],d);maximum_weight_difference=max(maximum_weight_difference,d);counts['word_segment_weights']+=1
                ev={'GAP4':evaluate(graphic_weights(ps),cuts),'WORD_QY':evaluate(weights,cuts)}
                for m in NAMES:
                    for a,b in zip(ev[m]['marginals'],stored['evaluation'][m]['marginals']):
                        d=abs(a-b);assert d<=1e-10,(view,line['locus'],m,'marginal',d);maximum_marginal_difference=max(maximum_marginal_difference,d);counts['conditional_marginals']+=1
                    d=abs(ev[m]['bits']-stored['evaluation'][m]['bits']);assert d<=1e-9;maximum_score_difference=max(maximum_score_difference,d)
                    close(ev[m],stored['evaluation'][m]);counts['complete_mask_densities']+=1
                scored.append(dict(**{k:v for k,v in line.items() if k!='words'},n_gaps=len(stream)-1,evaluation=ev));counts['line_identities']+=1
                assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
            print(view,'fold',fold,'all identities/counts/segments/partitions/marginals verified',round(time.monotonic()-start,2),flush=True)
        summary=check_scores(scored);summary.update(configuration=view+'_EVA',fit_details=details,max_expected_cut_residual=max(r['evaluation'][m]['expected_cut_residual'] for r in scored for m in NAMES))
        close(summary,load(f'{folder}/summary.json'));summaries.append(summary);counts['bootstrap_draws']+=2000
    outcome='MASK_WORD_LAW_SUPPORTED' if all(s['primary'] and s['calibration'] for s in summaries) else 'CRITERION_NOT_MET'
    close(dict(outcome=outcome,configurations=summaries),load('results/E1120/v2/summary.json'))
    for packet in (reg,load('data/metadata/E1120_v1_pre_native_park.json'),load('data/metadata/E1120_v2_preregistration.json'),load('data/metadata/E1120_v2_code_freeze.json'),load('results/E1120/v2_production_output_freeze.json')):
        for p,h in packet['bindings'].items():assert sha(p)==h,p
    with (R/'results/E1120/v2/audit.json').open('x',encoding='utf-8') as f:
        json.dump(dict(independent_audit=True,outcome=outcome,counts=dict(counts),max_segment_log_difference=maximum_weight_difference,
            max_line_bits_difference=maximum_score_difference,max_marginal_difference=maximum_marginal_difference,seconds=time.monotonic()-start,
            production_mask_functions_imported=False),f,indent=2);f.write('\n')
    print('E1120 audit PASS',outcome,dict(counts),round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
