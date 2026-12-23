"""Length-matched partial layer-order adequacy; no complete source grammar claim."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from math import exp, fsum, log
from pathlib import Path
from random import Random
import re
import subprocess
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1480 as prior
from tools import E1482 as length_prior
base,archive,encode=prior.base,prior.archive,prior.encode
REG='data/metadata/E1490_registration.json'
OUT='results/E1490'
START,EOS=prior.prior.START,prior.prior.EOS
MAPS=('PAIR_E','IGNORE_E')
LAWS=('IID','PROFILE')
UNITS=('cth','cph','ckh','cfh','ch','sh','ee')
RANK={**{c:1 for c in 'dlrsnximg'},**{c:2 for c in ('ch','sh','ee')},
      **{c:3 for c in ('t','p','k','f','cth','cph','ckh','cfh')}}


def parse(word,mapping,audit):
    units=UNITS if mapping=='PAIR_E' else UNITS[:-1]
    if audit:
        tokens=re.findall('|'.join(units)+r'|.',word)
    else:
        tokens=[];i=0
        while i<len(word):
            c=next((u for u in units if word.startswith(u,i)),word[i])
            tokens.append(c);i+=len(c)
    ranks=[RANK[c] for c in tokens if c in RANK]
    unknown=[c for c in tokens if c not in RANK and c not in 'qaoye']
    if audit:
        valley=any(ranks[j]<min(ranks[i],ranks[k]) for i,j,k in combinations(range(len(ranks)),3))
    else:
        down=False;valley=False
        for a,b in zip(ranks,ranks[1:]):
            valley=valley or (down and b>a)
            down=down or b<a
    return dict(ranks=ranks,unknown=unknown,status='UNKNOWN' if unknown else 'VALLEY' if valley else 'COMPATIBLE',
                opportunity=not unknown and len(ranks)>=3 and len(set(ranks))>=2)


def tally(words,audit):
    details={m:[parse(w,m,audit) for w in words] for m in MAPS}
    counts={m:[sum(d['status']=='VALLEY' for d in ds),sum(d['status']=='UNKNOWN' for d in ds),len(ds),
               sum(d['opportunity'] for d in ds)] for m,ds in details.items()}
    return counts,details


class FixedLength:
    def __init__(self,component,limit,audit):
        self.component,self.alphabet,self.audit=component,component.alphabet,audit
        self.n=len(self.alphabet);self.index={c:i for i,c in enumerate(self.alphabet)}
        self.initial=np.array([float(component.initial[c]) for c in self.alphabet])
        first=[component.row((START,c)) for c in self.alphabet]
        self.first_stop=np.array([float(r[EOS]) for r in first])
        self.first_trans=np.array([[float(r[c]) for c in self.alphabet] for r in first])
        rows=[[component.row((a,b)) for b in self.alphabet] for a in self.alphabet]
        stop=np.array([[float(r[EOS]) for r in rs] for rs in rows])
        self.trans=np.array([[[float(r[c]) for c in self.alphabet] for r in rs] for rs in rows])
        self.back=[stop];self.first_back=[self.first_stop]
        for r in range(1,limit):
            old=self.back[-1]
            if audit:
                value=np.array([[fsum(self.trans[a,b,c]*old[b,c] for c in range(self.n))
                                 for b in range(self.n)] for a in range(self.n)])
                front=np.array([fsum(self.first_trans[a,c]*old[a,c] for c in range(self.n)) for a in range(self.n)])
            else:
                value=np.einsum('abc,bc->ab',self.trans,old)
                front=np.sum(self.first_trans*old,axis=1)
            self.back.append(value);self.first_back.append(front)
        self.masses=[0.]+[float(self.initial @ x) for x in self.first_back]
        forward,_=length_prior.length_masses(component,limit,audit)
        self.error=max(abs(a-b)/b for a,b in zip(self.masses[1:],forward[1:],strict=True))
        assert self.error<1e-10 and min(self.masses[1:])>0
        self.cdfs={};self.row_error=0.

    def probabilities(self,length,prefix):
        j=len(prefix);remaining=length-j-1
        if j==0:
            values=self.initial*self.first_back[length-1];den=self.masses[length]
        elif j==1:
            a=self.index[prefix[0]]
            values=self.first_trans[a,:]*self.back[remaining][a,:];den=self.first_back[length-j][a]
        else:
            a,b=self.index[prefix[-2]],self.index[prefix[-1]]
            values=self.trans[a,b,:]*self.back[remaining][b,:];den=self.back[length-j][a,b]
        probabilities=values/den
        error=abs(float(probabilities.sum())-1);self.row_error=max(self.row_error,error)
        assert error<1e-10 and min(probabilities)>0
        return probabilities

    def draw(self,length,rng):
        word=''
        for j in range(length):
            key=(length-j,word[-2:])
            if key not in self.cdfs:
                probabilities=self.probabilities(length,word)
                cdf=np.cumsum(probabilities).tolist();cdf[-1]=1.
                self.cdfs[key]=cdf
            cdf=self.cdfs[key];u=rng.random()
            i=next(i for i,p in enumerate(cdf) if u<p) if self.audit else bisect_right(cdf,u)
            word+=self.alphabet[i]
        assert len(word)==length
        return word


def posterior(priors,masses,lengths):
    terms=[p+fsum(log(table[l]) for l in lengths) for p,table in zip(priors,masses,strict=True)]
    normalizer=prior.prior.logsum(terms)
    return exp(terms[0]-normalizer)


def bounds(groups,audit):
    records=sorted(groups.values())
    low=fsum(v[0]/v[2] for v in records)/len(records)
    high=fsum((v[0]+v[1])/v[2] for v in records)/len(records)
    if audit:
        assert abs(low-float(np.mean([v[0]/v[2] for v in records])))<1e-12
    return [low,high]


def analyze(ready,audit,budget,checkpoint):
    results={}
    for vi,(view,(support,prepared)) in enumerate(ready.items()):
        observed={m:defaultdict(lambda:[0,0,0,0]) for m in MAPS}
        cohorts={law:[{m:defaultdict(lambda:[0,0,0,0]) for m in MAPS} for _ in range(39)] for law in LAWS}
        hashes={law:[sha256() for _ in range(39)] for law in LAWS}
        component_hashes={law:[sha256() for _ in range(39)] for law in LAWS}
        component_records={law:[[] for _ in range(39)] for law in LAWS}
        cases=[];fits={}
        for fold,data in prepared.items():
            budget()
            components=[prior.ProfileLaw(data['counts'],data['classes'][c],sorted(base.ALPHABET),audit) for c in ('A','B')]
            max_length=max(len(w) for _,ws in data['targets'] for w in ws)
            assert 1<=max_length<=64
            fixed=[FixedLength(c,max_length,audit) for c in components]
            masses=[c.masses for c in fixed]
            log_priors=[log(float(data['probability'])),log(1-float(data['probability']))]
            fits[str(fold)]=dict(count_digest=sha256(encode(data['counts'])).hexdigest(),
                class_digests={k:sha256(encode(v)).hexdigest() for k,v in data['classes'].items()},
                fitting_groups=data['groups'],prior_exact=str(data['probability']),max_length=max_length,
                length_masses=masses,mass_errors=[c.error for c in fixed])
            for row,words in data['targets']:
                c,details=tally(words,audit)
                for m in MAPS:
                    observed[m][row['group']]=[a+b for a,b in zip(observed[m][row['group']],c[m],strict=True)]
                cases.append({k:row[k] for k in ('source_index','locus','page','group','fold')}|
                             dict(word_digests=[sha256(w.encode()).hexdigest() for w in words],details=details,counts=c))
            for draw in range(39):
                rng=Random(1490000+10000*vi+1000*fold+draw)
                for row,words in data['targets']:
                    budget();lengths=list(map(len,words));u=rng.random();seeds=[rng.getrandbits(64) for _ in words]
                    z=0 if u<posterior(log_priors,masses,lengths) else 1
                    for law in LAWS:
                        choices=[z]*len(words) if law=='PROFILE' else [0 if Random(s^0x1490).random()<posterior(log_priors,masses,[l]) else 1 for s,l in zip(seeds,lengths,strict=True)]
                        output=[fixed[k].draw(l,Random(s)) for k,l,s in zip(choices,lengths,seeds,strict=True)]
                        counts,_=tally(output,audit)
                        for m in MAPS:
                            old=cohorts[law][draw][m][row['group']]
                            cohorts[law][draw][m][row['group']]=[a+b for a,b in zip(old,counts[m],strict=True)]
                        hashes[law][draw].update(encode([row['source_index'],output]))
                        component_hashes[law][draw].update(encode([row['source_index'],choices]))
                        component_records[law][draw].append([row['source_index'],choices])
            fits[str(fold)]['row_errors']=[c.row_error for c in fixed]
            checkpoint(dict(view=view,fold=fold,fits=fits[str(fold)]))
        comparisons={}
        for m in MAPS:
            actual=bounds(observed[m],audit);comparisons[m]=dict(observed_bounds=actual,observed_groups=dict(observed[m]),laws={})
            for law in LAWS:
                for d in cohorts[law]:
                    assert set(d[m])==set(observed[m])
                    assert all(d[m][g][2]==observed[m][g][2] and 0<=d[m][g][0]+d[m][g][1]<=d[m][g][2] for g in observed[m])
                generated=[bounds(d[m],audit) for d in cohorts[law]]
                means=[fsum(x[i] for x in generated)/39 for i in range(2)]
                lows=[min(x[i] for x in generated) for i in range(2)];highs=[max(x[i] for x in generated) for i in range(2)]
                flag='DEFICIT' if actual[1]<lows[0] and means[0]-actual[1]>=.01 else 'EXCESS' if actual[0]>highs[1] and actual[0]-means[1]>=.01 else 'NONE'
                inside=all(lows[i]<=actual[i]<=highs[i] for i in range(2))
                comparisons[m]['laws'][law]=dict(bounds=generated,means=means,low=lows,high=highs,flag=flag,inside=inside,
                    groups=[dict(d[m]) for d in cohorts[law]])
        results[view]=dict(support=support,comparisons=comparisons,cases=sorted(cases,key=lambda r:r['source_index']),fits=fits,
            hashes={k:[h.hexdigest() for h in v] for k,v in hashes.items()},
            component_records=component_records,
            component_hashes={k:[h.hexdigest() for h in v] for k,v in component_hashes.items()})
    checks=[v['comparisons'][m]['laws']['PROFILE'] for v in results.values() for m in MAPS]
    flags={c['flag'] for c in checks}
    outcome='PROFILE_ORDER_MISMATCH' if len(flags)==1 and 'NONE' not in flags else 'NO_ORDER_MISMATCH_BY_THIS_CHECK' if all(c['inside'] for c in checks) else 'UNRESOLVED'
    return dict(outcome=outcome,views=results)


def evaluate(read,audit,budget,checkpoint):
    meta=read(prior.META);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds']
    ready={}
    for view in base.VIEWS:
        frame=read(f'results/E1165/v1/{view}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET)
        annotations=prior.labels(meta,view,split,folds)
        keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==view],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index'])
        support,prepared=prior.prepare(frame,annotations,audit)
        opportunities={m:Counter() for m in MAPS}
        for row in frame:
            for m,ds in tally(row['line'].split(' ')[1:],audit)[1].items():
                opportunities[m][row['group']]+=sum(d['opportunity'] for d in ds)
        support['layer_opportunities']={m:dict(words=sum(c.values()),groups=sum(n>0 for n in c.values())) for m,c in opportunities.items()}
        support['passes']=support['passes'] and all(c['words']>=100 and c['groups']>=10 for c in support['layer_opportunities'].values())
        ready[view]=(support,prepared)
    if not all(s['passes'] for s,_ in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',support={v:s for v,(s,_) in ready.items()})
    return analyze(ready,audit,budget,checkpoint)


def selfcheck(audit):
    for n in range(9):
        for ranks in product((1,2,3),repeat=n):
            word=''.join({1:'d',2:'ch',3:'k'}[r] for r in ranks)
            assert parse(word,'PAIR_E',audit)==parse(word,'PAIR_E',not audit)
    for word,kind in [('dchkchd','COMPATIBLE'),('kdk','VALLEY'),('c','UNKNOWN'),('','COMPATIBLE')]:
        assert parse(word,'PAIR_E',audit)['status']==kind
    assert parse('keek','PAIR_E',audit)['status']=='VALLEY' and parse('keek','IGNORE_E',audit)['status']=='COMPATIBLE'
    assert parse('ckh','PAIR_E',audit)['ranks']==[3]
    assert bounds({'a':[1,2,4,0],'b':[0,1,2,0]},audit)==[.125,.625]
    counts=Counter(dd=3,dk=2,ked=4,ekk=2)
    c=prior.ProfileLaw(counts,counts,('d','e','k'),audit);fixed=FixedLength(c,5,audit)
    error=0.
    for n in range(1,5):
        total=0.
        for chars in product(c.alphabet,repeat=n):
            word=''.join(chars);p=1.
            for j,ch in enumerate(word):p*=fixed.probabilities(n,word[:j])[fixed.index[ch]]
            expected=exp(c.word_log(word))/fixed.masses[n]
            error=max(error,abs(p-expected));total+=p
        assert abs(total-1)<1e-12
    assert error<1e-12
    for n in range(1,6):assert len(fixed.draw(n,Random(n)))==n
    assert posterior([log(.3),log(.7)],[[0,.2,.8],[0,.8,.2]],[1,2])==.3 or abs(posterior([log(.3),log(.7)],[[0,.2,.8],[0,.8,.2]],[1,2])-.3)<1e-12
    return dict(exhaustive_rank_strings=9841,independent_lexer_and_valley=True,unknown_bounds=True,
                wrapped_units=True,e_mapping_sensitivity=True,exact_tiny_conditional_law=True,
                length_mass_forward_backward=True,conditional_rows=True,profile_length_posterior=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==prior.sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': scientific checks passed, no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1490.py','experiments/E1490_LENGTH_MATCHED_LAYER_PROTOCOL.md'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze))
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
        assert set(consumed)==set(allowed);budget()
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')}
            prior.prior.compare(result,base.readgz(OUT+'/producer.json.gz'))
        raw=encode(result);assert len(raw)<64*1024**2
        output=OUT+f'/{phase}.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,
                     sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
