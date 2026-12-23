"""Productive hidden parent versus serial law with identical adjacent pairs."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import exp,fsum,log
from pathlib import Path
from random import Random
import gc,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1480 as old
from tools import E1498 as metrics
from tools import E1519_math as core
from tools.E1519_cost import working_set
base,archive,encode=old.base,old.archive,old.encode
OUT='results/E1520';REG='data/metadata/E1520_registration.json';PROTOCOL='experiments/E1520_SHARED_PARENT_SERIAL_PROTOCOL.md'
LAWS=('star','chain','profile');METRICS=('star_chain','star_profile','chain_profile')
SOURCES={'results/E1165/v1/ZL_EVA/frame.json.gz':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','results/E1165/v1/IT_EVA/frame.json.gz':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b',old.META:old.META_HASH}


def compare(a,b,path='root'):
    if isinstance(a,float) or isinstance(b,float):e=abs(a-b);assert e<=1e-8,(path,a,b);return e,path
    if isinstance(a,dict):assert a.keys()==b.keys();return max((compare(a[k],b[k],path+'.'+str(k)) for k in a),default=(0.,path))
    if isinstance(a,list):assert len(a)==len(b);return max((compare(x,y,f'{path}.{i}') for i,(x,y) in enumerate(zip(a,b,strict=True))),default=(0.,path))
    assert a==b,(path,a,b);return 0.,path


def H(word,c,rng,audit):
    if rng.random()<.5:return c.draw(rng)
    j=rng.randrange(len(word));others=[x for x in c.alphabet if x!=word[j]];new=others[rng.randrange(len(others))];u=word[:j]+new+word[j+1:]
    delta=c.word_log(u)-c.word_log(word) if audit else c.change(word,j,new)
    return u if rng.random()<exp(min(0.,delta)) else word


def draw(seeds,parentseed,c,law,audit):
    first=c.draw(Random(seeds[0]));out=[first]
    if law=='star':parent=H(first,c,Random(parentseed),audit)
    for seed in seeds[1:]:
        rng=Random(seed)
        out.append(c.draw(rng) if law=='profile' else H(parent,c,rng,audit) if law=='star' else H(H(out[-1],c,rng,audit),c,rng,audit))
    return out


def summaries(groups,audit,seed):
    sampler=base.reference_bootstrap if audit else base.bootstrap;answer={}
    for i,k in enumerate(METRICS):
        sample=[]
        for g,rs in sorted(groups.items()):
            gain=fsum(x[i] for x in rs);n=len(rs);sample.append(dict(group=g,glyphs=n,gain_bits=0. if abs(gain)<n*1e-10 else gain))
        answer[k]=sampler(sample,seed)
    return answer


def view(support,prepared,audit,seed,budget,checkpoint,draws=39):
    strata={s:defaultdict(list) for s in ('all','novel')};rows=[];fits={};plans=[]
    observed=defaultdict(lambda:[0]*9);cohorts={law:[defaultdict(lambda:[0]*9) for _ in range(draws)] for law in LAWS};hashes={law:[sha256() for _ in range(draws)] for law in LAWS}
    for fold,data in prepared.items():
        budget();parents=[core.ParentLaw(old.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),audit),audit) for z in ('A','B')];p=float(data['probability']);priors=[log(p),log(1-p)]
        fits[str(fold)]=dict(prior_exact=str(data['probability']),fitting_groups=data['groups'],count_digest=sha256(encode(data['counts'])).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in data['classes'].items()});checkpoint(dict(fold=fold,stage='FOLD_READY',fit=fits[str(fold)]))
        for row,words in data['targets']:
            budget();prefix=core.mixture_prefixes(words,parents,priors);novelty=[w not in data['counts'] for w in words];gains=[]
            for j in range(len(words)):
                values={law:xs[j+1]-xs[j] for law,xs in prefix.items()};gs=[(values['star']-values['chain'])/core.LN2,(values['star']-values['profile'])/core.LN2,(values['chain']-values['profile'])/core.LN2];assert abs(gs[0]+gs[2]-gs[1])<1e-10;gains.append(gs);strata['all'][row['group']].append(gs)
                if novelty[j]:strata['novel'][row['group']].append(gs)
            assert max(map(abs,gains[0]))<1e-9
            actual=metrics.moments(words);observed[row['group']]=[a+b for a,b in zip(observed[row['group']],actual,strict=True)]
            record={k:row[k] for k in ('source_index','locus','page','group','fold')};record.update(word_digest=sha256(encode(words)).hexdigest(),novel=novelty,scores=gains,prefix_log_densities=prefix);rows.append(record);checkpoint(dict(fold=fold,stage='LINE_SCORED',row=record))
        for d in range(draws):
            rng=Random(seed+1000+100*fold+d);plan=[]
            for row,words in data['targets']:
                budget();z=0 if rng.random()<p else 1;parentseed=rng.getrandbits(64);seeds=[rng.getrandbits(64) for _ in words];plan.append([row['source_index'],z,parentseed,seeds])
                outputs={law:draw(seeds,parentseed,parents[z].component,law,audit) for law in LAWS};assert all(xs[0]==outputs['profile'][0] and len(xs)==len(words) for xs in outputs.values())
                for law,xs in outputs.items():
                    cohorts[law][d][row['group']]=[a+b for a,b in zip(cohorts[law][d][row['group']],metrics.moments(xs),strict=True)];hashes[law][d].update(encode([row['source_index'],xs]))
            plans.append(dict(fold=fold,draw=d,seed=seed+1000+100*fold+d,lines=plan));checkpoint(dict(fold=fold,draw=d,stage='COHORT_COMPLETE',hashes={law:hashes[law][d].hexdigest() for law in LAWS},groups={law:dict(cohorts[law][d]) for law in LAWS}))
        del parents;gc.collect()
    actual=metrics.rates(observed)[:3];predictions={}
    for law,ds in cohorts.items():
        for d in ds:assert d.keys()==observed.keys() and all(d[g][2]==observed[g][2] and d[g][4]==observed[g][4] for g in d)
        rates=[metrics.rates(d)[:3] for d in ds];mean=[fsum(r[j] for r in rates)/draws for j in range(3)];low=[min(r[j] for r in rates) for j in range(3)];high=[max(r[j] for r in rates) for j in range(3)];calibrated=all(low[j]<=actual[j]<=high[j] and abs(mean[j]-actual[j])<=tol for j,tol in enumerate((2,2,10)))
        predictions[law]=dict(mean=mean,minimum=low,maximum=high,calibrated=calibrated,rates=rates,groups=[dict(d) for d in ds],cohort_hashes=[h.hexdigest() for h in hashes[law]])
    boot={s:summaries(g,audit,seed+(s=='novel')) for s,g in strata.items()};summary={s:{k:x['summary'] for k,x in xs.items()} for s,xs in boot.items()}
    return dict(support=support,rows=rows,fits=fits,seed_plans=plans,observed=actual,observed_group_counts=dict(observed),predictions=predictions,summaries=summary,bootstrap=boot)


def decision(views):
    def wins(k,sign=1):return all(sign*d['summaries'][s][k]['mean']>.01 and sign*d['summaries'][s][k]['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    winner='star' if wins('star_chain') and wins('star_profile') else 'chain' if wins('star_chain',-1) and wins('chain_profile') else 'profile' if wins('star_profile',-1) and wins('chain_profile',-1) else None
    return dict(winner=winner,outcome=winner.upper()+('_COMPONENT_SUPPORTED' if all(d['predictions'][winner]['calibrated'] for d in views.values()) else '_PREDICTIVE_ONLY') if winner else 'UNRESOLVED')


def evaluate(read,audit,budget,checkpoint):
    meta=read(old.META);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET);keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index']);ready[v]=old.prepare(frame,old.labels(meta,v,split,folds),audit)
    assert [(d[0]['lines'],d[0]['words']) for d in ready.values()]==[(682,5000),(1575,12676)]
    if not all(d[0]['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',views={v:dict(support=d[0]) for v,d in ready.items()})
    views={v:view(*d,audit,1520000+10000*i,budget,lambda row:checkpoint(row|dict(view=v))) for i,(v,d) in enumerate(ready.items())};return dict(views=views,**decision(views))


def selfcheck():
    checks=core.selfcheck();counts=Counter(aa=9,ab=4,ba=3,bb=8);cs=[Counter(aa=8,ab=2,ba=1),Counter(ab=2,ba=2,bb=8)];pp=[[core.ParentLaw(old.ProfileLaw(counts,c,('a','b'),audit),audit) for c in cs] for audit in (False,True)]
    for words in (['aa','ab','bb'],['a','bb','abb','aa'],['bb']*4):
        aa=core.mixture_prefixes(words,pp[0],[log(.3),log(.7)]);bb=core.mixture_prefixes(words,pp[1],[log(.3),log(.7)]);assert compare(aa,bb)[0]<1e-9
    for i in range(64):
        for law in LAWS:assert draw([i,i+100,i+200],i+500,pp[0][0].component,law,False)==draw([i,i+100,i+200],i+500,pp[1][0].component,law,True)
    assert metrics.moments(['qy']*3)==[3,0,3,1,1,0,0,0,2]
    for winner in LAWS:
        values={'star_chain':1 if winner=='star' else -1,'star_profile':1 if winner=='star' else -1,'chain_profile':1 if winner=='chain' else -1};toy={s:{k:dict(mean=v,low=v,high=v) for k,v in values.items()} for s in ('all','novel')};d=dict(summaries=toy,predictions={law:dict(calibrated=True) for law in LAWS});assert decision({'a':d,'b':d})['winner']==winner
    clamped={str(i):[[1e-14,-1e-14,0.]] for i in range(10)};a=summaries(clamped,False,1520000);b=summaries(clamped,True,1520000);assert compare(a,b)[0]==0 and all(x['summary']['negative_groups']==0 for x in a.values())
    row=dict(group='owned',page='owned',fold=0,source_index=0,locus='owned.1',line='aa aa ab',K=3,glyphs=6);split={'owned':dict(split='train',pages=['owned'])};folds={'owned':0};assert base.validate_frame([row],split,folds,('a','b'))['lines']==1
    for bad,sp in [(row|dict(analysis_role='val'),split),(row,{'owned':dict(split='validation',pages=['owned'])})]:
        try:base.validate_frame([bad],sp,folds,('a','b'))
        except AssertionError:pass
        else:raise AssertionError('protected role accepted')
    return checks|dict(productive_prefix_audit=True,random_H_and_draw_replay=True,reverseparent_detailedbalance=True,threeway_winner_logic=True,zero_clamp_bootstrap=True,recurrence_measurement=True,source_role_barriers=True)


def main(audit,preflight):
    checks=selfcheck()
    if preflight:print(json.dumps(checks,sort_keys=True));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);allowed=reg['sources'][ph];assert allowed==SOURCES and reg['scientific_checks']==checks and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1520.py','tools/E1519_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<900,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed;journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                if path.endswith('.gz'):raw=archive.read_once(path,allowed[path],cap=8*1024**2)
                else:raw=(ROOT/path).read_bytes();assert len(raw)<8*1024**2 and sha256(raw).hexdigest()==allowed[path]
                return json.loads(raw)
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<32*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)};maximum=compare(result,base.readgz(path))
        assert len(encode(result))<64*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
