"""Known-word versus productive class coherence, at identical word marginals."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import comb,exp,fsum,log,log1p
from pathlib import Path
from random import Random
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1480 as prior
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1491','data/metadata/E1491_registration.json'
LAWS=('IID','GLYPH','LEXICAL')
METRICS=('glyph_lexical','glyph_iid','lexical_iid')


def logsigmoid(x):
    return -log1p(exp(-x)) if x>=0 else x-log1p(exp(x))


class LexComponent:
    def __init__(self,owner,z):self.owner,self.z,self.proposals,self.accepted=owner,z,0,0
    def word_log(self,w):
        x=self.owner.odds.get(w,0.)+self.owner.bias
        return self.owner.q.word_log(w)+logsigmoid(x if self.z==0 else -x)-self.owner.log_priors[self.z]
    def draw(self,rng):
        for _ in range(10000):
            self.proposals+=1;word=self.owner.q.draw(rng)
            x=self.owner.odds.get(word,0.)+self.owner.bias
            if self.owner.audit:
                odds=exp(self.owner.bias)*float(self.owner.ratios.get(word,Fraction(1)))
                gate=odds/(1+odds) if self.z==0 else 1/(1+odds)
            else:gate=exp(logsigmoid(x if self.z==0 else -x))
            if rng.random()<gate:self.accepted+=1;return word
        raise AssertionError('Lexical rejection proposal cap; no replacement')


class Lexical:
    def __init__(self,q,classes,audit):
        self.q,self.probability,self.log_priors,self.alphabet=q,q.probability,q.log_priors,q.alphabet
        self.audit=audit
        vocabulary=sorted(set(classes['A'])|set(classes['B']))
        self.ratios={w:Fraction(2*classes['A'][w]+1,2*classes['B'][w]+1) for w in vocabulary}
        self.odds={w:log(float(self.ratios[w])) if audit else log((classes['A'][w]+.5)/(classes['B'][w]+.5)) for w in vocabulary}
        masses=[exp(q.word_log(w)) for w in vocabulary]
        total=fsum(masses);remaining=1-total
        assert -1e-12<=remaining<=1+1e-12
        self.remaining=max(0.,min(1.,remaining))
        def average(b):
            if audit:
                return fsum([*(m*exp(logsigmoid(self.odds[w]+b)) for w,m in zip(vocabulary,masses,strict=True)),self.remaining*exp(logsigmoid(b))])
            return self.remaining*exp(logsigmoid(b))+fsum(m*exp(logsigmoid(self.odds[w]+b)) for w,m in zip(vocabulary,masses,strict=True))
        lo,hi=-128.,128.;assert average(lo)<q.probability<average(hi)
        for _ in range(200):
            mid=(lo+hi)/2
            if average(mid)<q.probability:lo=mid
            else:hi=mid
            if audit and hi-lo<1e-14:break
        self.bias=(lo+hi)/2
        mean=average(self.bias);assert abs(mean-q.probability)<1e-12
        complement=fsum([*(m*exp(logsigmoid(-self.odds[w]-self.bias)) for w,m in zip(vocabulary,masses,strict=True)),self.remaining*exp(logsigmoid(-self.bias))])
        assert abs(complement-(1-q.probability))<1e-12
        self.certificate=dict(vocabulary=len(vocabulary),known_Q_mass=total,remaining_Q_mass=self.remaining,
             raw_remaining_Q_mass=remaining,bias=self.bias,prior=q.probability,gate_mean=mean,
             normalizers=[mean/q.probability,complement/(1-q.probability)],unseen_gate=exp(logsigmoid(self.bias)))
        self.components=[LexComponent(self,z) for z in (0,1)]
    def word_log(self,w):return self.q.word_log(w)


def prefixes(words,model,audit):
    return prior.profile_prefixes(words,model,audit)


def strict_compare(a,b,path='root',maximum=None):
    if maximum is None:maximum=[0.,'']
    if isinstance(a,dict):
        assert isinstance(b,dict) and a.keys()==b.keys(),path
        for key in a:strict_compare(a[key],b[key],path+'.'+str(key),maximum)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),path
        for i,(x,y) in enumerate(zip(a,b,strict=True)):strict_compare(x,y,path+f'[{i}]',maximum)
    elif isinstance(a,float):
        delta=abs(a-b)
        if delta>maximum[0]:maximum[:]=[delta,path]
        assert delta<=1e-10,(path,a,b)
    else:assert a==b,(path,a,b)
    return maximum


def summarize(groups,audit,seed):
    old=prior.summarize(groups,audit,seed)
    return {new:old[key] for new,key in zip(METRICS,prior.METRICS,strict=True)}


def view(support,prepared,audit,seed,budget,checkpoint):
    strata={s:defaultdict(list) for s in ('all','novel')}
    observed=defaultdict(lambda:[0,0,0]);cohorts={law:[defaultdict(lambda:[0,0]) for _ in range(39)] for law in LAWS}
    hashes={law:[sha256() for _ in range(39)] for law in LAWS}
    rows=[];fits={}
    for fold,data in prepared.items():
        budget();components=[prior.ProfileLaw(data['counts'],data['classes'][label],sorted(base.ALPHABET),audit) for label in ('A','B')]
        q=prior.MixtureLaw(components,data['probability'],audit);lex=Lexical(q,data['classes'],audit)
        fits[str(fold)]=dict(lexical=lex.certificate,prior_exact=str(data['probability']),fitting_groups=data['groups'],
             count_digest=sha256(encode(data['counts'])).hexdigest(),class_digests={k:sha256(encode(v)).hexdigest() for k,v in data['classes'].items()})
        max_marginal=0.
        for row,words in data['targets']:
            budget();glyph=prefixes(words,q,audit);lexical=prefixes(words,lex,audit)
            novelty=[w not in data['counts'] for w in words];gains=[]
            for k,w in enumerate(words):
                values=[(glyph[k+1]-glyph[k]-lexical[k+1]+lexical[k])/prior.LN2,
                        (glyph[k+1]-glyph[k])/prior.LN2,(lexical[k+1]-lexical[k])/prior.LN2]
                gains.append(values);strata['all'][row['group']].append(values)
                if novelty[k]:strata['novel'][row['group']].append(values)
                mixture=prior.prior.logsum(p+c.word_log(w) for p,c in zip(lex.log_priors,lex.components,strict=True))
                max_marginal=max(max_marginal,abs(mixture-q.word_log(w)))
            assert max_marginal<1e-10 and max(map(abs,gains[0]))<1e-10
            moments=prior.prior.observed_moments(words)
            for i,x in enumerate((*moments,comb(len(words),2))):observed[row['group']][i]+=x
            rows.append({k:row[k] for k in ('source_index','locus','page','group','fold')}|
                        dict(novel=novelty,scores=gains,word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng=Random(seed+1000*fold+draw)
            for row,words in data['targets']:
                budget();z=0 if rng.random()<q.probability else 1;seeds=[rng.getrandbits(64) for _ in words]
                outputs=dict(IID=[q.draw(Random(s)) for s in seeds],GLYPH=[components[z].draw(Random(s)) for s in seeds],
                             LEXICAL=[lex.components[z].draw(Random(s)) for s in seeds])
                for law,output in outputs.items():
                    assert len(output)==len(words)
                    for i,x in enumerate(prior.prior.observed_moments(output)):cohorts[law][draw][row['group']][i]+=x
                    hashes[law][draw].update(encode([row['source_index'],output]))
        fits[str(fold)].update(max_marginal_log_error=max_marginal,
             lexical_proposals=[c.proposals for c in lex.components],lexical_accepted=[c.accepted for c in lex.components])
        checkpoint(dict(fold=fold,fit=fits[str(fold)],hashes={law:[h.hexdigest() for h in hs] for law,hs in hashes.items()}))
    actual=[fsum(1000*v[i]/v[2] for v in observed.values())/len(observed) for i in range(2)]
    predictions={}
    for law,draws in cohorts.items():
        rates=[[fsum(1000*groups[g][i]/v[2] for g,v in observed.items())/len(observed) for i in range(2)] for groups in draws]
        means=[fsum(r[i] for r in rates)/39 for i in range(2)];low=[min(r[i] for r in rates) for i in range(2)];high=[max(r[i] for r in rates) for i in range(2)]
        calibrated=all(low[i]<=actual[i]<=high[i] and abs(actual[i]-means[i])<=2 for i in range(2))
        predictions[law]=dict(rates=rates,means=means,low=low,high=high,calibrated=calibrated,
            groups=[dict(g) for g in draws],hashes=[h.hexdigest() for h in hashes[law]])
    return dict(support=support,fits=fits,rows=sorted(rows,key=lambda r:r['source_index']),
        summaries={s:summarize(g,audit,seed) for s,g in strata.items()},observed=dict(rates=actual,groups=dict(observed)),predictions=predictions)


def decision(views):
    def wins(metric,sign=1):
        return all(sign*d['summaries'][s][metric]['mean']>.01 and sign*d['summaries'][s][metric]['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    winner='GLYPH' if wins('glyph_lexical') and wins('glyph_iid') else 'LEXICAL' if wins('glyph_lexical',-1) and wins('lexical_iid') else None
    return dict(outcome=winner+('_SUPPORTED' if all(d['predictions'][winner]['calibrated'] for d in views.values()) else '_PREDICTIVE_ONLY') if winner else 'UNRESOLVED',winner=winner)


def evaluate(read,audit,budget,checkpoint):
    meta=read(prior.META);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET)
        keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index'])
        ready[v]=prior.prepare(frame,prior.labels(meta,v,split,folds),audit)
    if not all(d[0]['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',support={v:d[0] for v,d in ready.items()})
    views={v:view(*d,audit,1491000+10000*i,budget,lambda record:checkpoint(dict(view=v,**record))) for i,(v,d) in enumerate(ready.items())}
    return dict(views=views,**decision(views))


class Finite:
    def __init__(self,masses):self.masses=masses;self.alphabet=('a','b')
    def word_log(self,w):return log(self.masses[w])
    def draw(self,rng):
        u=rng.random();total=0.
        for w,p in self.masses.items():
            total+=p
            if u<total:return w
        raise AssertionError('Finite probability sum')


def selfcheck(audit):
    classcounts={'A':Counter(a=8,aa=2),'B':Counter(b=9,aa=1)}
    q=prior.MixtureLaw([Finite(dict(a=.5,b=.2,aa=.2,bb=.1)),Finite(dict(a=.1,b=.5,aa=.1,bb=.3))],Fraction(2,5),audit)
    lex=Lexical(q,classcounts,audit)
    for z,c in enumerate(lex.components):assert abs(fsum(exp(c.word_log(w)) for w in ('a','b','aa','bb'))-1)<1e-12
    for w in ('a','b','aa','bb'):
        assert abs(exp(q.word_log(w))-fsum(exp(p+c.word_log(w)) for p,c in zip(lex.log_priors,lex.components,strict=True)))<1e-12
    assert lex.odds.get('bb',0)==lex.odds.get('unseen',0)==0
    assert lex.components[0].word_log('a')-q.word_log('a')>lex.components[0].word_log('b')-q.word_log('b')
    blind=Lexical(q,{'A':Counter(a=1,b=1),'B':Counter(a=1,b=1)},audit)
    assert max(abs(c.word_log(w)-q.word_log(w)) for c in blind.components for w in ('a','b','aa','bb'))<1e-12
    swapped=prior.MixtureLaw(list(reversed(q.components)),Fraction(3,5),audit)
    other=Lexical(swapped,{'A':classcounts['B'],'B':classcounts['A']},not audit)
    peer=Lexical(q,classcounts,not audit)
    for z in (0,1):
        for seed in range(100):assert lex.components[z].draw(Random(seed))==peer.components[z].draw(Random(seed))
        assert lex.components[z].proposals==peer.components[z].proposals
    for n in range(1,5):
        for words in product(('a','b','aa','bb'),repeat=n):
            a=prefixes(words,lex,audit);b=prefixes(words,lex,not audit);c=prefixes(words,other,not audit)
            assert max(abs(x-y) for x,y in zip(a,b,strict=True))<1e-11
            assert max(abs(x-y) for x,y in zip(a,c,strict=True))<1e-11
    return dict(finite_component_normalizers=True,pointwise_common_Q=True,calibrated_prior=True,
        unseen_gate_constancy=True,identity_blind_negative=True,asymmetric_positive=True,
        sequential_direct_joint=True,label_swap_invariance=True,independent_rejection_replay=True,strict_float_comparison=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==prior.sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': gate/calibration/normalization/prefix checks pass, no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1491.py','experiments/E1491_LEXICAL_PROFILE_PROTOCOL.md'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(freeze_commit=freeze,sources=allowed))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<600
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                if path.endswith('.gz'):raw=archive.read_once(path,allowed[path],cap=4*1024**2)
                else:
                    raw=(ROOT/path).read_bytes();assert len(raw)<4*1024**2 and sha256(raw).hexdigest()==allowed[path]
                return json.loads(raw)
            def checkpoint(record):
                progress.write(encode(record).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')}
            maximum=strict_compare(result,base.readgz(OUT+'/producer.json.gz'))
        raw=encode(result);assert len(raw)<64*1024**2
        output=OUT+f'/{phase}.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,
            sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
