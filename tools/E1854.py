"""Balance fitting exposure between roles separately on every page."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb, fsum, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1847 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
SOURCE = earlier.native.SOURCE
OUT = 'results/E1854'
REG = 'data/metadata/E1854_registration.json'
PROTOCOL = 'experiments/E1854_PAGE_BALANCED_ROLE_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1854.py'


def quotas(pages,limit=60):
    capacities = {p:min(c.total() for c in arms) for p,arms in pages.items()}
    order = sorted(pages,key=lambda p:(sha256(encode(['E1854',p])).hexdigest(),p))
    q = Counter()
    total = 0
    while total<limit:
        admitted = [p for p in order if q[p]<capacities[p]]
        if not admitted:
            break
        for p in admitted[:limit-total]:
            q[p] += 1
            total += 1
    assert total==min(limit,sum(capacities.values()))
    return dict(q)


class Exposure:
    def __init__(self,pages):
        self.quotas = quotas(pages)
        self.m = sum(self.quotas.values())
        self.pool = [Counter(),Counter()]
        self.pages_by_word = [defaultdict(list),defaultdict(list)]
        for p,m in self.quotas.items():
            for i,c in enumerate(pages[p]):
                self.pool[i].update(c)
                n = c.total()
                for w,f in c.items():
                    self.pages_by_word[i][w].append((n,f,m))
        self.cache = {}

    def probabilities(self,word,role,audit):
        key = word,role
        if key in self.cache:
            return self.cache[key]
        stock = self.pool[role]
        pooled = earlier.absence(stock.total(),stock[word],self.m,audit)
        args = self.pages_by_word[role].get(word,())
        if audit:
            values = (F(comb(n-f,m),comb(n,m)) if n-f>=m else F(0) for n,f,m in args)
            balanced = float(prod(values))
        else:
            balanced = prod(earlier.absence(n,f,m,False) for n,f,m in args)
        result = pooled,balanced
        self.cache[key] = result
        return result


def rows(entries):
    return [(z['group'],z['fold'],z['page'],(z['tokens'],z['units'])) for z in entries.values()]


def project(lines,audit,budget,checkpoint,view):
    populations = defaultdict(lambda:defaultdict(lambda:[Counter(),Counter()]))
    pg_folds = {}
    for g,f,p,forms in lines:
        assert pg_folds.setdefault(p,f)==f
        for j,w in enumerate(forms[0][1:],1):
            width = tuple(len(z[j]) for z in forms)
            role = int(j==len(forms[0])-1)
            populations[width][p][role][w] += 1
    data = defaultdict(list)
    fit_receipts = {}
    for f in sorted(set(pg_folds.values())):
        budget()
        fits = {width:Exposure({p:c for p,c in pages.items() if pg_folds[p]!=f})
                for width,pages in populations.items()}
        retained = no_fit = 0
        used = Counter()
        for g,k,p,forms in lines:
            if k!=f:
                continue
            width = tuple(len(z[-1]) for z in forms)
            body = [w for j,w in enumerate(forms[0][1:-1],1) if tuple(len(z[j]) for z in forms)==width]
            if not body:
                continue
            fit = fits[width]
            if fit.m<20:
                no_fit += 1
                continue
            assert p not in fit.quotas
            final = fit.probabilities(forms[0][-1],1,audit)
            body_probs = [fit.probabilities(w,0,audit) for w in body]
            mean = [fsum(v)/len(v) for v in zip(*body_probs,strict=True)]
            differences = [u-v for u,v in zip(final,mean,strict=True)]
            data[g].append(dict(differences=differences,n=len(body),final=final,body=mean))
            used[width] += 1
            retained += 1
        report = [[list(width),c,fits[width].m,len(fits[width].quotas),
                    sha256(encode(fits[width].quotas)).hexdigest()] for width,c in sorted(used.items())]
        fit_receipts[str(f)] = dict(scored=retained,insufficient_stock=no_fit,widths=report)
        checkpoint(dict(view=view,fold=f,scored=retained,insufficient_stock=no_fit))
    assert len(fit_receipts)==5
    return data,fit_receipts


def summarize(groups,seed,audit):
    n = len(groups)
    count = sum(map(len,groups.values()))
    varying = sum(abs(z['differences'][0])>1e-12 for rs in groups.values() for z in rs)
    support = n>=25 and count>=140 and varying>=50
    out = dict(groups=n,scored=count,variable=varying,support=support,status='UNASSESSABLE')
    if n<2:
        return out
    ledger = {}
    for g,z in groups.items():
        ledger[g] = dict(lines=len(z),candidates=sum(r['n'] for r in z))
        for term in ('differences','final','body'):
            ledger[g][term] = [fsum(a)/len(a) for a in zip(*(r[term] for r in z),strict=True)]
    modes = ('POOLED','BALANCED','ATTENUATION')
    def value(row,i):
        z = row['differences']
        return z[i] if i<2 else z[0]-z[1]
    effects = {k:earlier.effect({g:value(r,j) for g,r in ledger.items()},seed,audit)[0]
               for j,k in enumerate(modes)}
    def passes(k):
        z = effects[k]
        return min(z['mean'],*z['deletion'])>.03 and z['range'][0]>0
    bal = effects['BALANCED']
    equivalent = max(abs(bal['mean']),*map(abs,bal['deletion']),*map(abs,bal['range']))<=.04
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if passes('POOLED') and passes('BALANCED'):
            status = 'RESIDUAL_GAP'
        elif passes('POOLED') and equivalent and passes('ATTENUATION'):
            status = 'PAGE_MIX_SUFFICIENT'
    return out|dict(status=status,effects=effects,balanced_equivalent=equivalent,ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,z) in enumerate(entries.items()):
        grouped,receipts = project(rows(z),audit,budget,checkpoint,v)
        views[v] = summarize(grouped,1854000+i,audit)|dict(fit_receipts=receipts)
    states = {z['status'] for z in views.values()}
    status = 'UNASSESSABLE' if 'UNASSESSABLE' in states else 'OPEN'
    if len(states)==1:
        status = next(iter(states))
    outcome = 'PAGE_BALANCED_NOVELTY_'+status
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        small = {'p':[Counter(a=3,b=1),Counter(b=1)],'q':[Counter(a=1),Counter(b=1,a=3)],
                 'r':[Counter(b=4),Counter()]}
        assert quotas(small)=={'p':1,'q':1} and sum(quotas(small,1).values())==1
        fit = Exposure(small)
        assert fit.probabilities('a',0,audit)==(0,0)
        assert fit.probabilities('b',0,audit)==(.6,.75)
        assert fit.probabilities('b',1,audit)==(.3,0)
        for gaps,want in (((.2,.15),'RESIDUAL_GAP'),((.2,0.),'PAGE_MIX_SUFFICIENT'),((.2,-.1),'OPEN')):
            row = dict(differences=gaps,n=1,final=[.4,.4],body=[.4-x for x in gaps])
            z = summarize({str(j):[row]*6 for j in range(25)},1854000,audit)
            assert z['status']==want


fixture = earlier.native.fixture



def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==2 and all(p['scored'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['page quota equality','exact stratified absence and pooled controls','known decision cases','both complete invented phases']))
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
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
