"""Integrate page-level composition inside the fixed stronger continuation law."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import comb, fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1918 as lower

previous = lower.previous
base, page, encode = lower.base, lower.page, lower.encode
context, markers = lower.context, lower.markers
SOURCE = lower.SOURCE
OUT = 'results/E1919'
REG = 'data/metadata/E1919_registration.json'
PROTOCOL = 'experiments/E1919_SHARED_TWO_CONTEXT_BACKOFF_PROTOCOL.md'
CODE = 'tools/E1919.py'
HARD_SECONDS = 480
K = previous.STRENGTH
MODELS = ('STATIC_TWO','LINE_BACKOFF','PAGE_BACKOFF')
CONTRASTS = (('PAGE_BACKOFF','LINE_BACKOFF'),('PAGE_BACKOFF','STATIC_TWO'),('LINE_BACKOFF','STATIC_TWO'))


def rising_logs(shape, n):
    return np.concatenate(([0.],np.cumsum(np.log2(float(shape)+np.arange(n,dtype=float)))))


def multiply(a, b, audit):
    if len(a)>len(b):
        a,b = b,a
    if len(a)==1:
        return a[0]+b
    out = np.full(len(a)+len(b)-1,-np.inf)
    if audit:
        for i in range(len(out)):
            left,right = max(i-len(b)+1,0),min(len(a),i+1)
            j = np.arange(left,right)
            out[i] = np.logaddexp2.reduce(a[j]+b[i-j])
    else:
        for i,v in enumerate(a):
            sl = out[i:i+len(b)]
            np.logaddexp2(sl,b+v,out=sl)
    return out


def producer_coefficients(events, shape):
    coeff = np.array([0.])
    offset = 0
    for fixed,n in events:
        if fixed==0:
            offset += n
            continue
        total = fixed+shape
        stay,share = log2(fixed/total),log2(shape/total)
        for _ in range(n):
            new = np.empty(len(coeff)+1)
            new[0],new[-1] = coeff[0]+stay,coeff[-1]+share
            new[1:-1] = np.logaddexp2(coeff[1:]+stay,coeff[:-1]+share)
            coeff = new
    return coeff,offset


def auditor_coefficients(events):
    coeff = np.array([0.])
    offset = 0
    for fixed,n in events:
        if fixed==0:
            offset += n
            coeff += n*log2(K)
        else:
            term = np.array([log2(comb(n,j))+(n-j)*log2(fixed)+j*log2(K) for j in range(n+1)])
            coeff = multiply(coeff,term,True)
    return coeff,offset


def log_joint_continuation(fit, triples, prior, audit):
    by_middle = defaultdict(lambda:defaultdict(Counter))
    static_terms,denoms = [],[]
    for abc,n in sorted(triples.items()):
        ab,bc = abc[:2],abc[1:]
        fixed = fit.triples[abc]
        den = fit.context[ab]+K
        by_middle[bc[0]][bc[1]][fixed] += n
        if audit:
            denoms.append(n*log2(den))
        else:
            static_terms.append(n*log2((fixed+K*prior[bc])/den))
    terms = []
    for b,group in sorted(by_middle.items()):
        combined = np.array([0.])
        offset = 0
        for c,counts in sorted(group.items()):
            m = prior[b+c]
            a = K*m
            events = sorted(counts.items())
            if audit:
                coeff,shift = auditor_coefficients(events)
            else:
                coeff,shift = producer_coefficients(events,a)
            top = shift+len(coeff)-1
            weighted = coeff+rising_logs(a,top)[shift:]
            if not audit:
                weighted -= np.arange(shift,top+1)*log2(m)
            combined = multiply(combined,weighted,audit)
            offset += shift
        norm = rising_logs(K,offset+len(combined)-1)[offset:]
        terms.append(float(np.logaddexp2.reduce(combined-norm)))
    score = fsum(terms) + (fsum(static_terms) if not audit else -fsum(denoms))
    assert np.isfinite(score) and score <= 1e-10
    return score


def page_scores(fit, lines, alphabet, audit):
    size = len(alphabet)
    prior = {b+c:lower.mean_row(fit,b+c,size,audit) for b,c in product(alphabet,repeat=2)}
    starts = fsum(log2((fit.starts[text[:2]]+1/size**2)/(fit.starts.total()+1)) for text in lines)
    partition = [previous.counts([text],audit).triples for text in lines]
    pooled = Counter()
    for row in partition:
        pooled.update(row)
    fixed = fsum(n*log2(previous.base_probability(fit,s,size,audit)) for s,n in sorted(pooled.items()))
    separate = [log_joint_continuation(fit,z,prior,audit) for z in partition]
    page_score = separate[0] if len(separate)==1 else log_joint_continuation(fit,pooled,prior,audit)
    return dict(STATIC_TWO=starts+fixed,LINE_BACKOFF=starts+fsum(separate),PAGE_BACKOFF=starts+page_score)


def exact_small(fit, lines, alphabet):
    size = len(alphabet)
    events = [text[i-2:i+1] for text in lines for i in range(2,len(text))]
    start = prod((fit.starts[t[:2]]+Fraction(1,size**2))/(fit.starts.total()+1) for t in lines)
    fit_denominator = prod(fit.context[s[:2]]+K for s in events)
    total = Fraction(0)
    for routes in product((False,True),repeat=len(events)):
        replay = Counter(s[1:] for s,flag in zip(events,routes) if flag)
        visit = Counter()
        for bc,n in replay.items():
            visit[bc[0]] += n
        numerator = prod(K if flag else fit.triples[s] for s,flag in zip(events,routes))
        for bc,n in replay.items():
            a = K*lower.mean_row(fit,bc,size,True)
            numerator *= prod(a+j for j in range(n))
        denominator = fit_denominator*prod(prod(K+j for j in range(n)) for n in visit.values())
        total += Fraction(numerator,denominator)
    return start*total


def qualify():
    alphabet = 'ab'
    stock = ['aabababab','bbbaaabba','bbaaaaba']
    fit = previous.counts(stock,True)
    for lines in (['abaabb','abbaab'],['babbab','bbbbba'],['aabbb']):
        a = page_scores(fit,lines,alphabet,False)
        b = page_scores(fit,lines,alphabet,True)
        ordered = page_scores(fit,list(reversed(lines)),alphabet,True)
        known = exact_small(fit,lines,alphabet)
        independent = prod(exact_small(fit,[t],alphabet) for t in lines)
        assert max(abs(a[k]-b[k]) for k in MODELS)<1e-10
        assert max(abs(a[k]-ordered[k]) for k in MODELS)<1e-10
        assert abs(log2(known)-b['PAGE_BACKOFF'])<1e-10
        assert abs(log2(independent)-b['LINE_BACKOFF'])<1e-10
    texts = [''.join(w) for w in product(alphabet,repeat=3)]
    records = [page_scores(fit,[t],alphabet,False) for t in texts]
    for r in records:
        assert max(r.values())-min(r.values())<1e-10
    joint = [page_scores(fit,[a,b],alphabet,False) for a,b in product(texts,repeat=2)]
    assert all(abs(fsum(2.**r[k] for r in joint)-1.)<1e-12 for k in MODELS)
    stress = [('aaababbab'*5)[j%3:j%3+35] for j in range(100)]
    assert sum(map(len,stress))==3500
    a = page_scores(fit,stress,alphabet,False)
    b = page_scores(fit,stress,alphabet,True)
    assert max(abs(a[k]-b[k]) for k in MODELS)<1e-9

def compare(ledger,seed,audit):
    results = {}
    for i,(a,b) in enumerate(CONTRASTS):
        d = {g:(v['scores'][a]-v['scores'][b])/v['n'] for g,v in ledger.items()}
        e = context.partition.effects.effect(d,seed+i,audit)[0]
        m = previous.MARGIN
        val = (e['mean'],*e['deletion'],*e['range'])
        results[a+'-'+b] = e | dict(
            positive=min(e['mean'],e['deletion'][0])>m and e['range'][0]>0.,
            negative=max(e['mean'],e['deletion'][1])<-m and e['range'][1]<0.,
            equivalent=max(map(abs,val))<m)
    return results


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,frames = {},{}
    for view,src in entries.items():
        texts = previous.projection(src)
        assert all(len(s)>=3 and set(s)<=set(previous.ALPHABET) for s in texts.values())
        pages = defaultdict(list)
        for l,r in src.items():
            pages[r['page']].append(l)
        for members in pages.values():
            assert len({(src[l]['group'],src[l]['fold']) for l in members})==1
        changing = [l for ls in pages.values() if len(ls)>1 for l in ls]
        n_groups = len({src[l]['group'] for l in changing})
        support = dict(lines=len(src),pages=len(pages),multi_lines=len(changing),multi_groups=n_groups,
                       passes=len(changing)>=100 and n_groups>=25)
        views[view] = dict(support=support)
        frames[view] = (texts,pages)
        checkpoint(dict(view=view,stage='PAGE_SUPPORT',**support))
    prefix = 'SHARED_TWO_CONTEXT_BACKOFF_'
    if not all(r['support']['passes'] for r in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,pages = frames[view]
        rows, fits = defaultdict(list),{}
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fitted = [l for l,r in src.items() if r['fold']!=fold]
            fit_groups = {src[l]['group'] for l in fitted}
            fit = previous.counts([texts[l] for l in fitted],audit)
            query = {p:ls for p,ls in pages.items() if src[ls[0]]['fold']==fold}
            for p,ls in sorted(query.items()):
                budget()
                g = src[ls[0]]['group']
                assert g not in fit_groups
                lines = [texts[l] for l in sorted(ls)]
                s = page_scores(fit,lines,previous.ALPHABET,audit)
                if len(lines)==1:
                    assert abs(s['LINE_BACKOFF']-s['PAGE_BACKOFF'])<1e-11
                rows[g].append(dict(page=p,lines=len(ls),n=sum(map(len,lines)),
                    locus_sha=sha256(encode(sorted(ls))).hexdigest(),scores=s))
            info = dict(pages=len(query),lines=sum(map(len,query.values())),fit_groups=len(fit_groups),fit_events=fit.n)
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='HELD_PAGE_SCORES',fold=fold,**info))
        ledger = {g:dict(pages=rs,n=sum(r['n'] for r in rs),
                  scores={model:fsum(r['scores'][model] for r in rs) for model in MODELS}) for g,rs in rows.items()}
        views[view].update(ledger=ledger,fits=fits,comparison=compare(ledger,1919000+100*i,audit))
    passes = lambda c,k:all(v['comparison'][c][k] for v in views.values())
    if passes('PAGE_BACKOFF-LINE_BACKOFF','positive') and passes('PAGE_BACKOFF-STATIC_TWO','positive'):
        status = 'PAGE_WINS'
    elif passes('PAGE_BACKOFF-LINE_BACKOFF','negative') and passes('LINE_BACKOFF-STATIC_TWO','positive'):
        status = 'LINE_WINS'
    elif passes('PAGE_BACKOFF-STATIC_TWO','negative') and passes('LINE_BACKOFF-STATIC_TWO','negative'):
        status = 'STATIC_WINS'
    else:
        status = 'OPEN'
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=HARD_SECONDS:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in context.adjacent_fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert len(result['views'])==2 and all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['one-event means and one-line equality','binary normalization and permutation invariance',
                'exhaustive exact route probabilities','large 3500-sign page','full invented stage and independent audit']))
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
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
