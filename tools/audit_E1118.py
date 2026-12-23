"""Independent scalar/source/baseline/checkpoint/score/full-generation E1118 audit."""
import gzip,hashlib,json,random,sys,time
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as F
from math import fsum,log2,log,isclose
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1118_state_oracle import ScalarState
from tools.E1112_word_oracle import OracleModel,OracleCensor
from tools.audit_E1112 import rebuilt_model
VIEWS=('ZL_EVA','ZL_STA','IT_EVA','IT_STA');NAMES=('BASE','IID2','CHAIN2')
PAIRS={'chain_over_iid':('IID2','CHAIN2'),'chain_over_base':('BASE','CHAIN2'),'iid_over_base':('BASE','IID2')}
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(ROOT/p,'rt',encoding='utf-8'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def check(a,b,path=''):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for k in a:check(a[k],b[k],path+'/'+str(k))
    elif isinstance(a,(list,tuple)):
        assert len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b)):check(x,y,path+'/'+str(i))
    elif isinstance(a,float):assert isclose(a,b,rel_tol=1e-9,abs_tol=1e-9),(path,a,b)
    else:assert a==b,(path,a,b)
def bits(p):
    if isinstance(p,str):p=F(p);return log2(p.denominator)-log2(p.numerator)
    return -log2(p)
def scores(rows):
    groups=[]
    for g in sorted({r['group'] for r in rows}):
        rs=[r for r in rows if r['group']==g];losses={m:fsum(bits(r['p'][m]) for r in rs)/len(rs) for m in NAMES}
        groups.append(dict(group=g,fold=rs[0]['fold'],n=len(rs),losses=losses,gains={k:losses[a]-losses[b] for k,(a,b) in PAIRS.items()}))
    summary=dict(n=len(rows),groups=groups,token_losses={m:fsum(bits(r['p'][m]) for r in rows)/len(rows) for m in NAMES},
        group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in NAMES},gains={})
    samples={k:[] for k in PAIRS};rng=random.Random(1118)
    for _ in range(2000):
        indices=[rng.randrange(len(groups)) for _ in groups]
        for k in PAIRS:samples[k].append(fsum(groups[i]['gains'][k] for i in indices)/len(groups))
    for k,(a,b) in PAIRS.items():
        ordered=sorted(samples[k]);entry=dict(equal_group=summary['group_losses'][a]-summary['group_losses'][b],token=summary['token_losses'][a]-summary['token_losses'][b])
        for field,q in (('low',.025),('high',.975)):
            x=1999*q;i=int(x);entry[field]=ordered[i]+(x-i)*(ordered[i+1]-ordered[i])
        summary['gains'][k]=entry
    return summary
def diagnostics(lines,q,y,native):
    grouped=defaultdict(list);counts=Counter();censors=[]
    for r in lines:
        if r['censor']:censors.append(dict(locus=r['locus'],group=r['group'],**r['censor']))
        prev=r['first_supplied']
        for w in r['generated_words']:counts[prev[-1]==y,w[0]==q]+=1;grouped[r['group']].append(w);prev=w
    rates={str(b):(counts[b,True]/sum(n for (flag,_),n in counts.items() if flag==b) if sum(n for (flag,_),n in counts.items() if flag==b) else None) for b in (False,True)}
    groups=[]
    for g,ws in sorted(native.items()):
        gs=grouped[g];reuse=1-len(set(gs))/len(gs) if gs else None;nr=1-len(set(ws))/len(ws)
        groups.append(dict(group=g,n=len(gs),expected_n=len(ws),types=len(set(gs)),reuse=reuse,native_reuse=nr,absolute_error=abs(reuse-nr) if reuse is not None else None))
    return dict(q_counts=[dict(previous_y=b,q=flag,n=n) for (b,flag),n in sorted(counts.items())],q_rates=rates,
        q_delta=rates['True']-rates['False'] if all(v is not None for v in rates.values()) else None,
        groups=groups,censors=censors,mean_absolute_reuse_error=fsum(g['absolute_error'] for g in groups)/len(groups) if all(g['absolute_error'] is not None for g in groups) else None,
        complete=not censors and all(g['n']==g['expected_n'] for g in groups))
def role(i,n):return 'SECOND' if i==1 else ('LAST' if i+1==n else 'INTERIOR')

def main():
    start=time.monotonic();reg=load('data/metadata/E1118_preregistration.json')
    for frozen in (reg,load('data/metadata/E1118_code_freeze.json'),load('results/E1118/production_output_freeze.json')):
        for p,h in frozen['bindings'].items():assert sha(p)==h,p
    assert not (ROOT/'results/E1118/v1/audit.json').exists()
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900-second audit cap'
    split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];membership=load('results/E030/v1/memberships.json');source=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as f:
        for index,text in enumerate(f):
            r=json.loads(text);assert r['split']==split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
            if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((index,r))
    oldsummary=load('results/E1112/v1/summary.json');savedsummary=load('results/E1118/v1/summary.json');summaries=[];counts=Counter()
    for v,config in enumerate(VIEWS):
        witness,rep=config.split('_');q,y=('q','y') if rep=='EVA' else ('D1','A2');prefix=f'results/E1118/v1/{config}'
        alphabet=tuple('abcdefghijklmnopqrstuvxyz') if rep=='EVA' else tuple(r['unit'] for r in load(f'results/E712/v1/{witness}_strict-v1_native_STA/analysis.json')['preferences'])
        selected=sorted([(i,r) for i,r in source if r['view']==witness+'|strict-v1'],key=lambda pair:pair[1]['locus_id'])
        assert [r['locus_id'] for _,r in selected]==sorted(membership[witness+'|strict-v1|native'])
        lines=[];native=defaultdict(list)
        for index,r in selected:
            words=[tuple(w) for w in r['tokens' if rep=='EVA' else 'units']];assert len(words)>=3 and all(w and set(w)<=set(alphabet) for w in words)
            l=dict(source_index=index,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=folds[r['folio_group']],words=words)
            l['events']=[dict(source_index=index,locus=l['locus'],page=l['page'],group=l['group'],fold=l['fold'],index=i,word=w,previous_end=words[i-1][-1],role=role(i,len(words))) for i,w in enumerate(words) if i]
            lines.append(l);native[l['group']].extend(words[1:])
        allpred=[];generations={(m,r):[] for m in ('IID2','CHAIN2') for r in range(2)};details=[]
        for fold in range(5):
            fitting=[l for l in lines if l['fold']!=fold];evaluation=[l for l in lines if l['fold']==fold]
            fitrows=[r for l in fitting for r in l['events']];evalrows=[r for l in evaluation for r in l['events']]
            old=gz(f'results/E1112/v1/{config}/model_fold{fold}.json.gz');rebuilt=rebuilt_model(fitrows,alphabet,q,y)
            assert {k:old[k] for k in rebuilt}==rebuilt
            assert old['fit_groups']==sorted({l['group'] for l in fitting}) and old['evaluation_groups']==sorted({l['group'] for l in evaluation})
            assert not set(old['fit_groups'])&set(old['evaluation_groups']);baseline=OracleModel(rebuilt)
            vocabulary=sorted({r['word'] for r in fitrows});wordmap={w:i for i,w in enumerate(vocabulary)}
            seqs=[]
            for population in (fitting,evaluation):
                ss=[]
                for line in population:
                    rs=line['events'];ps=[baseline.density(r['word'],r['role'],r['previous_end'])['RAW_QY'] for r in rs];assert all(p>0 for p in ps)
                    ss.append(dict(source_index=line['source_index'],locus=line['locus'],page=line['page'],group=line['group'],fold=line['fold'],
                        word_ids=[wordmap.get(r['word'],-1) for r in rs],contexts=[2*('SECOND','INTERIOR','LAST').index(r['role'])+int(r['previous_end']==y) for r in rs],
                        base=[float(p) for p in ps],base_exact=[str(p) for p in ps],q_flags=[r['word'][0]==q for r in rs]))
                    counts['exact_baseline_densities']+=len(rs)
                seqs.append(ss)
            fitseq,evalseq=seqs;inputs=dict(vocabulary=[list(w) for w in vocabulary],fitting=fitseq,evaluation=evalseq,fit_groups=old['fit_groups'],evaluation_groups=old['evaluation_groups'])
            # Source identities, fraction strings, vocabularies and contexts are exact.
            assert inputs==gz(f'{prefix}/inputs_fold{fold}.json.gz')
            oldpred=gz(f'results/E1112/v1/{config}/predictions_fold{fold}.json.gz')
            assert len(oldpred)==len(evalrows)
            for r,o in zip(evalrows,oldpred):
                for k,val in r.items():assert o[k]==(list(val) if isinstance(val,tuple) else val)
                assert str(baseline.density(r['word'],r['role'],r['previous_end'])['RAW_QY'])==o['p']['RAW_QY']
            fitted={};fitdetail=dict(fold=fold,fit_targets=len(fitrows),eval_targets=len(evalrows),vocabulary=len(vocabulary),contexts=6,classes=2,models={})
            for name in ('IID2','CHAIN2'):
                model=ScalarState(vocabulary,name);model.initialize(fitseq);check(dict(step=0,parameters=model.snapshot()),gz(f'{prefix}/checkpoint_fold{fold}_{name}_00.json.gz'))
                losses=[];maxresid=0.
                for step in range(1,21):
                    diagnostic=model.step(fitseq);losses.append(diagnostic['before_update_nll']);maxresid=max(maxresid,diagnostic['max_expected_count_residual'])
                    stored=gz(f'{prefix}/checkpoint_fold{fold}_{name}_{step:02d}.json.gz')
                    check(dict(step=step,parameters=model.snapshot(),**diagnostic),stored)
                    counts['parameter_checkpoints']+=1;budget()
                final_nll=-fsum(log(p['p']) for s in fitseq for p in model.predict(s));losses.append(final_nll)
                fitdetail['models'][name]=dict(training_nll=losses,loss_changes=[b-a for a,b in zip(losses,losses[1:])],max_expected_count_residual=maxresid,
                    stored_positive_count_entries=sum(len(r['entries']) for r in model.snapshot()['counts']),transition_free_parameters=2 if name=='CHAIN2' else 1)
                fitted[name]=model
            predictions=[]
            for line,s in zip(evaluation,evalseq):
                ps={m:fitted[m].predict(s) for m in fitted}
                for t,r in enumerate(line['events']):
                    row=dict(**r,p=dict(BASE=s['base_exact'][t],**{m:ps[m][t]['p'] for m in fitted}),states={m:{k:val for k,val in ps[m][t].items() if k!='p'} for m in fitted})
                    predictions.append(row);allpred.append(row);counts['evaluation_target_states']+=1
            check(json.loads(json.dumps(predictions)),gz(f'{prefix}/predictions_fold{fold}.json.gz'))
            for mi,name in enumerate(('IID2','CHAIN2')):
                model=fitted[name]
                for repetition in range(2):
                    seed=1118000+1000000*v+100000*mi+100*fold+repetition;rng=random.Random(seed);records=[]
                    for line in evaluation:
                        state=0 if rng.random()<model.pi_start[0] else 1;prev=line['words'][0];words=[];states=[];censor=None
                        for i in range(1,len(line['words'])):
                            r=role(i,len(line['words']));c=2*('SECOND','INTERIOR','LAST').index(r)+int(prev[-1]==y);states.append(state)
                            try:w=model.draw_word(state,c,rng,lambda rng,cap:baseline.sample('RAW_QY',rng,r,prev[-1],cap))
                            except OracleCensor as error:
                                censor=dict(index=i,stage=error.stage,prefix=error.prefix,next_unit=error.next_unit,full_word=error.full_word,remaining_slots_in_line=len(line['words'])-i);break
                            words.append(w);prev=w;counts['generated_words']+=1
                            if i+1<len(line['words']):state=0 if rng.random()<model.transition[state][0] else 1
                        record=dict(**{k:val for k,val in line.items() if k not in ('words','events')},seed=seed,generated_words=words,states=states,censor=censor,
                            first_supplied_sha256=hashlib.sha256(json.dumps(line['words'][0],separators=(',',':')).encode()).hexdigest())
                        records.append(record);generations[name,repetition].append(dict(record,first_supplied=line['words'][0]))
                    # All generated discrete trajectories must agree EXACTLY, not within float tolerance.
                    assert json.loads(json.dumps(records))==gz(f'{prefix}/generation_fold{fold}_{name}_{repetition}.json.gz'),(config,fold,name,repetition)
                    counts['generation_batches']+=1
            check(fitdetail,load(f'{prefix}/fold{fold}_complete.json')['fit_detail']);details.append(fitdetail);budget()
            print(config,fold,'all parameters/predictions/seeded generation verified',round(time.monotonic()-start,2),flush=True)
        summary=scores(allpred);gen={m:[diagnostics(generations[m,r],q,y,native) for r in range(2)] for m in ('IID2','CHAIN2')}
        old=next(s for s in oldsummary['configurations'] if s['configuration']==config)
        complete=all(s['complete'] for values in gen.values() for s in values)
        primary=all(summary['gains'][k]['equal_group']>.01 and summary['gains'][k]['low']>0 for k in ('chain_over_iid','chain_over_base'))
        boundary=complete and all(s['q_delta'] is not None and s['q_delta']>0 for s in gen['CHAIN2'])
        recurrence=complete and fsum(s['mean_absolute_reuse_error'] for s in gen['CHAIN2'])/2<=fsum(s['mean_absolute_reuse_error'] for s in old['generation']['RAW_QY'])/2+.02
        summary.update(configuration=config,fit_details=details,generation=gen,generation_complete=complete,primary=primary,q_generation_support=boundary,recurrence_support=recurrence,
            frozen_baseline_recurrence=fsum(s['mean_absolute_reuse_error'] for s in old['generation']['RAW_QY'])/2)
        # Score tolerance is absolute 1e-9 bits (stricter than generic mixed parameter check).
        saved=load(f'{prefix}/summary.json')
        for a,b in zip(summary['groups'],saved['groups']):
            for m in NAMES:assert abs(a['losses'][m]-b['losses'][m])<=1e-9
        for k in PAIRS:
            for field in summary['gains'][k]:assert abs(summary['gains'][k][field]-saved['gains'][k][field])<=1e-9
        check(summary,saved);summaries.append(summary);counts['bootstrap_draws']+=2000
    complete=all(s['generation_complete'] for s in summaries);joint=all(s['primary'] and s['q_generation_support'] and s['recurrence_support'] for s in summaries)
    outcome='GENERATION_UNASSESSABLE' if not complete else ('WORD_CLASS_SEQUENCE_SUPPORTED' if joint else 'CRITERION_NOT_MET')
    check(dict(outcome=outcome,configurations=summaries),savedsummary);budget()
    with (ROOT/'results/E1118/v1/audit.json').open('x',encoding='utf-8') as f:json.dump(dict(independent_scalar_audit=True,counts=dict(counts),outcome=outcome,seconds=time.monotonic()-start,no_production_state_imports=True),f,indent=2);f.write('\n')
    print('E1118 AUDIT VERIFIED',outcome,dict(counts),round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
