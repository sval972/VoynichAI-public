"""Frozen matched-pair persistent versus propagating mechanism comparison."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb,fsum,log
from pathlib import Path
from random import Random
import copy,json,subprocess,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1549 as previous,E1563_core as core,E1563_profiles as laws,E1498 as measures
from tools.E1519_cost import working_set
science,base,archive,encode=previous.science,previous.base,previous.archive,previous.encode
SOURCES=previous.SOURCES;OUT='results/E1563';REG='data/metadata/E1563_registration.json';PROTOCOL='experiments/E1563_MATCHED_FAMILY_PROCESS_PROTOCOL.md'
MODELS=('STAR','CHAIN','IID','LEX');GENERATORS=MODELS[:3];MODES=('q','L');CONTRASTS=(('STAR','CHAIN'),('STAR','IID'),('STAR','LEX'),('CHAIN','IID'),('CHAIN','LEX'),('IID','LEX'));LN2=log(2)


def measured(words):
    repeat,variant=measures.mathcore.pair.observed_moments(words);close=sum(len(a)==len(b) and sum(x!=y for x,y in zip(a,b))<=1 for a,b in zip(words,words[1:]));return [repeat,variant,comb(len(words),2),int(close>=2),1]


def rates(groups):
    return [fsum(1000*v[i]/v[2] for v in groups.values())/len(groups) for i in (0,1)]+[fsum(1000*v[3]/v[4] for v in groups.values())/len(groups)]


def add_moments(groups,g,values):
    old=groups.setdefault(g,[0]*5);groups[g]=[a+b for a,b in zip(old,values,strict=True)]


def seed_for(seed,fold,rep,index,kind):return int.from_bytes(sha256(encode([seed,fold,rep,index,kind])).digest()[:8],'big')


def generate(row,words,parameters,seed,fold,rep,audit):
    qbits=[int(w.startswith('q')) for w in words];p=parameters['prior'];n=Counter(qbits);weights=[pi*__import__('math').prod(parameters['qmass'][z][h]**n[h] for h in (0,1)) for z,pi in (('A',p),('B',1-p))];prob=weights[0]/sum(weights,F());rng=Random(seed_for(seed,fold,rep,row['source_index'],'CLASS'));z='A' if rng.randrange(prob.denominator)<prob.numerator else 'B';outputs={}
    for model in GENERATORS:
        outputs[model]=core.draw_tail(qbits,parameters['kernels'][z],model,Random(seed_for(seed,fold,rep,row['source_index'],model)))
    return outputs


def accumulate(groups,row,novel,prefixes):
    g=groups.setdefault(row['group'],dict(words=0,novel_words=0,sums={m:{s:[[] for _ in CONTRASTS] for s in ('all','novel')} for m in MODES}));g['words']+=len(novel);g['novel_words']+=sum(novel)
    for mode in MODES:
        for j in range(len(novel)):
            for i,(a,b) in enumerate(CONTRASTS):
                gain=((prefixes[a][mode][j+1]-prefixes[a][mode][j])-(prefixes[b][mode][j+1]-prefixes[b][mode][j]))/LN2;g['sums'][mode]['all'][i].append(gain)
                if novel[j]:g['sums'][mode]['novel'][i].append(gain)


def summarize(groups,seed,audit):
    names=sorted(groups);rng=np.random.Generator(np.random.PCG64(seed));ix=rng.integers(0,len(names),size=(2000,len(names))).tolist();output={}
    for mode in MODES:
        output[mode]={}
        for stratum in ('all','novel'):
            output[mode][stratum]={};countkey='words' if stratum=='all' else 'novel_words'
            for ci,(a,b) in enumerate(CONTRASTS):
                values=[fsum(groups[g]['sums'][mode][stratum][ci])/groups[g][countkey] if groups[g][countkey] else None for g in names];active=[x for x in values if x is not None];point=fsum(active)/len(active) if active else 0.
                if audit:
                    ds=[];empty=0
                    for ids in ix:
                        vs=[values[i] for i in ids if values[i] is not None];empty+=not vs;ds.append(fsum(vs)/len(vs) if vs else 0.)
                    ordered=sorted(ds)
                    def quantile(q):
                        k=q*(len(ordered)-1);lo=k.numerator//k.denominator;hi=min(lo+1,len(ordered)-1);return ordered[lo]+float(k-lo)*(ordered[hi]-ordered[lo])
                    low,high=quantile(F(1,40)),quantile(F(39,40))
                else:
                    vv=np.array([0. if v is None else v for v in values]);mask=np.array([v is not None for v in values],dtype=int);idx=np.array(ix);den=mask[idx].sum(axis=1);ds=np.divide(vv[idx].sum(axis=1),den,out=np.zeros(len(ix)),where=den>0).tolist();empty=int(sum(den==0));low,high=map(float,np.quantile(ds,[.025,.975]))
                output[mode][stratum][a+'__'+b]=dict(mean=point,low=low,high=high,negative_groups=sum(v is not None and v< -1e-7 for v in values),numerical_zero_groups=sum(v is not None and abs(v)<=1e-7 for v in values),empty_groups=sum(v is None for v in values),groups=names,group_values=values,draws=ds,all_empty_draws=empty)
    return dict(indices=ix,groups=names,contrasts=output,group_counts={g:{k:groups[g][k] for k in ('words','novel_words')} for g in names})


def compare(a,b,path='root'):
    if isinstance(a,float) or isinstance(b,float):
        d=abs(a-b);assert d<=1e-7,(path,a,b);return d,path
    if isinstance(a,dict):assert a.keys()==b.keys(),path;return max((compare(a[k],b[k],path+'.'+str(k)) for k in a),default=(0.,path))
    if isinstance(a,list):assert len(a)==len(b),path;return max((compare(x,y,path+'.'+str(i)) for i,(x,y) in enumerate(zip(a,b,strict=True))),default=(0.,path))
    assert a==b,(path,a,b);return 0.,path


def predict_winner(views):
    passed=[]
    for model in ('STAR','CHAIN'):
        ok=True
        for view in views.values():
            for mode in MODES:
                for stratum in ('all','novel'):
                    for other in ('CHAIN' if model=='STAR' else 'STAR','IID','LEX'):
                        if (model,other) in CONTRASTS:r=view['summaries']['contrasts'][mode][stratum][model+'__'+other];mean,low=r['mean'],r['low']
                        else:r=view['summaries']['contrasts'][mode][stratum][other+'__'+model];mean,low=-r['mean'],-r['high']
                        ok &= mean>.01 and low>0
        if ok:passed.append(model)
    assert len(passed)<=1
    if not passed:return 'UNRESOLVED'
    m=passed[0];joint=all(v['predictions'][m]['calibrated'] for v in views.values());return ('CONDITIONAL_COMPARISON_WINNER_' if joint else 'PREDICTIVE_ONLY_')+m


def view(frame,fits,lex,split,folds,audit,seed,budget,checkpoint,gencohorts=39):
    originals,prepared=science.prepare(frame,fits,split,folds,audit);raw={r['source_index']:r for r in frame};groups={};records=[];fit_records={};observed={};cohorts={m:[{} for _ in range(gencohorts)] for m in GENERATORS};hashes={m:[sha256() for _ in range(gencohorts)] for m in GENERATORS};novel_groups=set();totalnovel=0;maxmatched=0.
    limit=max(len(w) for r in frame for w in r['line'].split(' ')[1:])
    for fold,d in prepared.items():
        budget();cert=previous.previous.check_lexical_fit(d['fit'],lex[str(fold)]);params=laws.build(d['counts'],d['classes'],d['prior'],cert,limit,audit,budget);fit_records[str(fold)]=dict(original_fit_identity={k:d['fit'][k] for k in ('prior_exact','fitting_groups','count_digest','class_digests')},frozen_lexical_certificate=cert,conditional_certificate=params['certificate']);checkpoint(dict(stage='MODEL_READY',fold=fold))
        targets=[r for r in originals if r['fold']==fold]
        for identity in targets:
            budget();words=raw[identity['source_index']]['line'].split(' ')[1:];prefixes,receipt=laws.line(words,params,audit);novel=[w not in d['counts'] for w in words];totalnovel+=sum(novel)
            if any(novel):novel_groups.add(identity['group'])
            accumulate(groups,identity,novel,prefixes);record=identity|dict(novel=novel,q_bits_given=[int(w.startswith('q')) for w in words],lengths_given_in_second_budget=list(map(len,words)),prefixes=prefixes,method_receipt=receipt);records.append(record);maxmatched=max(maxmatched,receipt['max_pair_matched_prefix_log_error']);obs=measured(words);assert obs[0]==identity['observed_repeats'];add_moments(observed,identity['group'],obs);checkpoint(dict(stage='LINE_SCORED',source_index=identity['source_index'],group=identity['group'],novel_words=sum(novel),method_receipt=receipt))
        for rep in range(gencohorts):
            for identity in targets:
                budget();words=raw[identity['source_index']]['line'].split(' ')[1:];outputs=generate(identity,words,params,seed,fold,rep,audit)
                for m,out in outputs.items():
                    assert len(out)==len(words) and [int(w.startswith('q')) for w in out]==[int(w.startswith('q')) for w in words];add_moments(cohorts[m][rep],identity['group'],measured(out));hashes[m][rep].update(encode([identity['source_index'],out]))
            checkpoint(dict(stage='FOLD_COHORT_COMPLETE',fold=fold,rep=rep,hashes={m:hashes[m][rep].hexdigest() for m in GENERATORS}))
        fit_records[str(fold)]['minimum_raw_metropolis_stay']={z:{str(h):k.minimum_raw_stay for h,k in ps.items()} for z,ps in params['kernels'].items()}
    assert totalnovel>=800 and len(novel_groups)>=25,'NOVEL_SUPPORT'
    for g in groups.values():
        for mode in MODES:
            for s in ('all','novel'):
                for xs in g['sums'][mode][s]:assert len(xs)==g['words' if s=='all' else 'novel_words']
    actual=rates(observed);predictions={}
    for m,ds in cohorts.items():
        for cohort in ds:assert set(cohort)==set(observed) and all(cohort[g][2:3]==observed[g][2:3] and cohort[g][4]==observed[g][4] for g in observed)
        rs=[rates(x) for x in ds];mean=[fsum(x[i] for x in rs)/gencohorts for i in range(3)];lo=[min(x[i] for x in rs) for i in range(3)];hi=[max(x[i] for x in rs) for i in range(3)];calibrated=all(lo[i]<=actual[i]<=hi[i] and abs(mean[i]-actual[i])<=(2,2,10)[i] for i in range(3));predictions[m]=dict(rates=rs,means=mean,low=lo,high=hi,calibrated=calibrated,group_counts=ds,hashes=[h.hexdigest() for h in hashes[m]])
    return dict(rows=sorted(records,key=lambda r:r['source_index']),fits=fit_records,summaries=summarize(groups,seed,audit),observed=dict(rates=actual,groups=observed),predictions=predictions,support=dict(lines=len(records),tailwords=sum(r['words'] for r in records),groups=len(groups),novel_words=totalnovel,novel_groups=len(novel_groups)),max_matched_pair_prefix_log_error=maxmatched)


def evaluate(frames,container,lex,split,folds,audit,budget,checkpoint):
    views={v:view(frames[v],container['views'][v]['fits'],lex['views'][v]['fits'],split,folds,audit,1563000+i*10000,budget,lambda r:checkpoint(r|dict(view=v))) for i,v in enumerate(base.VIEWS)}
    assert [(d['support']['lines'],d['support']['tailwords'],d['support']['groups'],d['support']['novel_words']) for d in views.values()]==[(682,5000,43,1300),(1575,12676,45,2557)]
    return dict(outcome=predict_winner(views),views=views,share_exact='1/12',chain_weight_exact='1/144',count_q_vector_given=True,actual_MS_word1_unused=True,not_complete_qchannel_or_generator_acceptance=True)


def qualify_wrapper():
    checks=core.selfcheck();counts=Counter({'aa':20,'qa':10,'ay':8,'qay':12,'abn':4,'qny':4});classes=dict(A=Counter(aa=10,qa=2,ay=6,qay=1),B=Counter(aa=1,qa=8,ay=2,qay=11));outputs=[];maximum=0.
    for audit in (False,True):
        params=laws.build(counts,classes,F(2,5),dict(unseen_gate=.375),3,audit,lambda:None);rows=[];groups={}
        for i,words in enumerate((['aa','ay','aa','qay','qa'],['qa','qay','qa','aaa'],['aay','aaa','aaa','qa'])):
            p,r=laws.line(words,params,audit);identity=dict(source_index=i,group='owned'+str(i));novel=[w not in counts for w in words];accumulate(groups,identity,novel,p);rows.append(dict(prefixes=p,receipt=r));out=generate(identity,words,params,1563000,0,0,audit);rows[-1]['generated']=out
        summary=summarize(groups,1563000,audit);result=json.loads(encode(dict(rows=rows,summary=summary,certificate=params['certificate'])));outputs.append(result)
    maximum=compare(*outputs);compare(outputs[0],json.loads(encode(outputs[0])))
    for d in outputs:
        assert d['summary']['contrasts']['q']['novel']['STAR__CHAIN']['empty_groups']==1
        assert d['summary']['contrasts']['q']['novel']['STAR__CHAIN']['all_empty_draws']>0
        for r in d['rows']:
            for out in r['generated'].values():assert len(out)>1
    def control(winner,calibrated=True):
        vs={}
        for view in ('a','b'):
            contrasts={}
            for mode in MODES:
                contrasts[mode]={}
                for s in ('all','novel'):
                    contrasts[mode][s]={}
                    for a,b in CONTRASTS:
                        x=.02 if a==winner else -.02 if b==winner else 0.
                        contrasts[mode][s][a+'__'+b]=dict(mean=x,low=x-.005,high=x+.005)
            vs[view]=dict(summaries=dict(contrasts=contrasts),predictions={m:dict(calibrated=calibrated) for m in GENERATORS})
        return vs
    for m in ('STAR','CHAIN'):
        vv=control(m);assert predict_winner(vv)=='CONDITIONAL_COMPARISON_WINNER_'+m
        assert predict_winner(control(m,False))=='PREDICTIVE_ONLY_'+m
        key=m+'__LEX';vv['a']['summaries']['contrasts']['L']['novel'][key]['low']=0.;assert predict_winner(vv)=='UNRESOLVED'
    return dict(status='PASS',source_payload_reads=0,core=checks,maximum_wrapper_delta=maximum,unfamiliar_positive_support=True,existing_G_LEX_length_enclosures=True,full_q_and_length_class_mixtures=True,three_sampler_replay_and_measurement=True,all_group_strata_paired_JSON=True,empty_groups_and_resamples_retained=True,all_winner_and_missed_conjunctions=True)


def main():
    if '--owned' in sys.argv:
        path=OUT+'/wrapper_qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1563.py'),core_sha256=base.sha('tools/E1563_core.py'),profiles_sha256=base.sha('tools/E1563_profiles.py')))
        try:
            start=time.monotonic();r=qualify_wrapper()|dict(seconds=time.monotonic()-start);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    audit='--audit' in sys.argv;ph='auditor' if audit else 'producer';reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());assert all(base.load(reg[k])['status']=='PASS' for k in ('qualification','cost'));freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1563.py','tools/E1563_core.py','tools/E1563_profiles.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<900,'TIME_CAP';peak=max(peak,working_set());assert peak<1024**3,'MEMORY_CAP'
    try:
        data=[]
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            for path,h in SOURCES[ph].items():budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();data.append(json.loads(archive.read_once(path,h,cap=64*1024**2)))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(base.VIEWS,data[:2],strict=True)),data[2],data[3],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));assert len(encode(result))<=64*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main()
