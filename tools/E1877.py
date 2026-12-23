"""Test centered join association in the known missing-space challenge."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from math import exp2, fsum, log1p, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1860 as known, E1875 as joins

base,page,encode = known.base,known.page,known.encode
fusion,historical = known.fusion,known.historical
SOURCE = known.SOURCE
OUT = 'results/E1877'
REG = 'data/metadata/E1877_registration.json'
PROTOCOL = 'experiments/E1877_KNOWN_SPACE_JOIN_ASSOCIATION_PROTOCOL.md'
CODE = 'tools/E1877.py'
FORMS = known.FORMS
LAWS = ('FUSE','WITHIN','ACROSS')
CONTRASTS = ((2,0),(2,1),(1,0),(1,2))
fixture = known.fixture


class KnownJoin:
    def __init__(self,rows,audit):
        self.audit = audit
        self.law = fusion.Law(rows,audit)
        self.parts = self.law.fusion
        self.shared = self.law.shared
        counts = joins.paired_counts(rows,self.shared.convert)
        self.opportunities = counts[0].total()
        self.maps = tuple(joins.association(z,self.shared.size) for z in counts)
        self.map_sha = [sha256(encode(sorted((a,b,h) for (a,b),h in z.items()))).hexdigest() for z in self.maps]
        self.left,self.right = {},{}
        for n,z in self.parts.stock.items():
            l,r = Counter(),Counter()
            for w,c in z.items():
                l[w[-1]] += c
                r[w[0]] += c
            self.left[n],self.right[n] = l,r
        self.factor_cache = {}
        self.cache = {}

    def factors(self,j,k):
        key = j,k
        if key not in self.factor_cache:
            self.factor_cache[key] = tuple(joins.Centered(self.left[j],self.right[k],h,self.audit) for h in self.maps)
        return self.factor_cache[key]

    def prediction(self,word):
        if word in self.cache:
            return self.cache[word]
        w = self.shared.convert(word)
        n = len(w)
        if self.audit:
            spelling = (float(self.shared.rational(n,j,w[max(0,j-2):j],fusion.spelling.UNKNOWN,s))
                        for j,s in enumerate(w))
        else:
            spelling = (self.shared.distribution(n,j,w[max(0,j-2):j],fusion.spelling.UNKNOWN)[0][s]
                        for j,s in enumerate(w))
        base_bits = fsum(log2(q) for q in spelling)
        masses = [dict(),dict(),dict()]
        for j in range(1,n):
            q = self.parts.words[w[:j]]*self.parts.words[w[j:]]
            if not q:
                continue
            masses[0][j] = q
            for z,f in zip(masses[1:],self.factors(j,n-j),strict=True):
                z[j] = q*f.factor(w[j-1],w[j])
        denominator = self.parts.convolution[2][n]
        assert denominator>0 and all(masses)
        totals = [fsum(z.values()) for z in masses]
        ratios = [known.log_mixture_ratio(F(total)/denominator,base_bits) for total in totals]
        posterior = [{j:q/total for j,q in z.items()} for z,total in zip(masses,totals,strict=True)]
        self.cache[word] = ratios,posterior
        return self.cache[word]


def accepted(p,true):
    best = max(p.values())
    tops = [k for k,x in p.items() if abs(x-best)<=1e-12]
    unique = len(tops)==1
    high = unique and best>=.8
    return unique,high,high and tops[0]==true


def score_pairs(pairs,model,budget):
    groups = defaultdict(list)
    identity = sha256()
    for i,(page,a,b) in enumerate(pairs):
        if i%100==0:
            budget()
        positive,cuts = model.prediction(a[0])
        negative,_ = model.prediction(b[0])
        odds = [x-y for x,y in zip(positive,negative,strict=True)]
        assign = [known.log_assignment(q) for q in odds]
        cut = [log2(p[a[1]]) for p in cuts]
        hit = [1 if q>1e-12 else 0 if q< -1e-12 else .5 for q in odds]
        decisions = [accepted(p,a[1]) for p in cuts]
        groups[page].append((assign,cut,hit,decisions))
        identity.update(encode([page,a[2],a[3],a[1],b[2],b[3],len(a[0])]))
    return groups,identity.hexdigest()


def summarize(groups,seed,audit):
    ledger = {}
    for page,z in groups.items():
        columns = [[fsum(a)/len(a) for a in zip(*(r[i] for r in z),strict=True)] for i in range(3)]
        counts = [[sum(r[3][m][j] for r in z) for j in range(3)] for m in range(len(LAWS))]
        ledger[page] = dict(pairs=len(z),assignment=columns[0],cut=columns[1],accuracy=columns[2],decisions=counts)
    contrasts = {}
    if len(ledger)>=2:
        for i,(a,b) in enumerate(CONTRASTS):
            label = LAWS[a]+'_'+LAWS[b]
            vals = {}
            for j,k in enumerate(('assignment','cut')):
                stats,_ = fusion.effects.effect({g:r[k][a]-r[k][b] for g,r in ledger.items()},seed+2*i+j,audit)
                vals[k] = stats
            s,t = vals['assignment'],vals['cut']
            vals['passes'] = min(s['mean'],*s['deletion'])>.005 and s['range'][0]>0 and min(t['mean'],*t['deletion'],t['range'][0])>=-.005
            contrasts[label] = vals
    summary = {m:dict(accuracy=fsum(r['accuracy'][i] for r in ledger.values())/len(ledger),
                      cut=[sum(r['decisions'][i][j] for r in ledger.values()) for j in range(3)])
               for i,m in enumerate(LAWS)} if ledger else {}
    return dict(pages=len(ledger),pairs=sum(r['pairs'] for r in ledger.values()),
                contrasts=contrasts,detectors=summary,ledger=ledger)


def evaluate(aligned,runs,audit,budget,checkpoint,owned):
    rows,policy = historical.historical.paired_runs(BytesIO(aligned),BytesIO(runs),audit,budget,not owned)
    views = {}
    for i,form in enumerate(FORMS):
        groups,coverage = {},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held]
            assert not ({r['page'] for r in train}&{r['page'] for r in test})
            stock = {w for r in train for w in r['forms'][form]}
            fit = [dict(word=w,role=0,locus=r['run'],i=j) for r in train for j,w in enumerate(r['forms'][form])]
            model = KnownJoin(fit,audit)
            widths = {n for k,n in model.parts.sequence_total if k==2 and model.parts.convolution[2][n]}
            pairs,details = known.candidates(test,stock,widths,form,budget)
            scores,identity = score_pairs(pairs,model,budget)
            assert not groups.keys()&scores.keys()
            groups.update(scores)
            coverage[str(held)] = details|dict(map_opportunities=model.opportunities,map_sha=model.map_sha,
                                               match_identity=identity)
            checkpoint(dict(form=form,fold=held,groups=len(scores),pairs=len(pairs),map_opportunities=model.opportunities))
        z = summarize(groups,1877000+100*i,audit)
        z['support'] = z['pages']>=25 and z['pairs']>=200 and all(r['map_opportunities']>=500 for r in coverage.values())
        assert owned or z['pairs']==(2928 if form=='facs' else 2801)
        views[form] = z|dict(coverage=coverage)
    state = 'OPEN' if all(v['support'] for v in views.values()) else 'UNASSESSABLE'
    if state=='OPEN':
        for own,other in (('ACROSS','WITHIN'),('WITHIN','ACROSS')):
            if all(all(v['contrasts'][own+'_'+r]['passes'] for r in ('FUSE',other)) for v in views.values()):
                state = own
    return dict(outcome='KNOWN_SPACE_JOIN_'+state,decision=dict(status=state),
                views=views,source_policy_counts=policy['statuses'])


def qualify():
    assert accepted({1:.5,2:.5},2)==(False,False,False)
    assert accepted({1:.1,2:.9},2)==(True,True,True)
    assert accepted({1:.1,2:.9},1)==(True,True,False)
    lines = [('aa','bb','aa'),('bb','aa','bb')]
    rows = [dict(word=w,role=0,locus=i,i=j) for i,z in enumerate(lines) for j,w in enumerate(z)]
    for audit in (False,True):
        law = KnownJoin(rows,audit)
        assert law.opportunities==4
        a,c = law.prediction('aabb')
        b,d = law.prediction('aaaa')
        assert a[2]-b[2]>a[1]-b[1]
        assert all(p=={2:1.} for p in c+d)
        n = len(law.shared.alphabet)
        for f in law.factors(2,2):
            for k in f.row:
                assert abs(fsum(f.factor(k,t)/n for t in f.col)-1)<1e-12


def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,historical.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,h in sources.items():
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='HISTORICAL_E013_DERIVED')))
                journal.flush()
                consumed.append(path)
                inputs.append(historical.read(path,h))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        sources = {}
        for i,z in enumerate(fixture()):
            p = out+f'/invented_{i}.jsonl.gz'
            with gzip.open(ROOT/p,'xb') as stream:
                stream.write(z)
            sources[p] = base.sha(p)
        for audit in (False,True):
            receipt = run_once(sources,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert r['source_policy_counts']['accepted']>=59158
        assert all(z['support'] and len(z['detectors'])==3 for z in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['centered matched piece marginals','separate classification and cut posteriors','held known-space matches and support',
                'both complete invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()
