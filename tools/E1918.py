"""Test exchangeable short-continuation probabilities shared by a page."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1916 as previous

base, page, encode = previous.base, previous.page, previous.encode
context, markers = previous.context, previous.markers
SOURCE = context.held.SOURCE
OUT = 'results/E1918'
REG = 'data/metadata/E1918_registration.json'
PROTOCOL = 'experiments/E1918_PAGE_CONTINUATION_SHARING_PROTOCOL.md'
CODE = 'tools/E1918.py'
HARD_SECONDS = 300
K = previous.STRENGTH
MODELS = ('FIXED_ONE','LINE','PAGE','FIXED_TWO')
CONTRASTS = (('PAGE','LINE'),('PAGE','FIXED_ONE'),('LINE','FIXED_ONE'),
             ('PAGE','FIXED_TWO'),('LINE','FIXED_TWO'))


def mean_row(fit, bc, size, audit):
    b,c = bc
    u = Fraction(2*fit.final[c]+1,2*fit.n+size) if audit else (fit.final[c]+.5)/(fit.n+.5*size)
    return (fit.next_pair[bc]+K*u)/(fit.middle[b]+K)


def sequential(fit, lines, prior, size):
    shared,shared_totals = Counter(),Counter()
    fixed1,fixed2,linewise,paged = [],[],[],[]
    for text in lines:
        local,local_totals = Counter(),Counter()
        for a,b,c in zip(text,text[1:],text[2:]):
            bc = b+c
            q = prior[bc]
            fixed1.append(log2(q))
            fixed2.append(log2(previous.base_probability(fit,a+b+c,size,False)))
            linewise.append(log2((K*q+local[bc])/(K+local_totals[b])))
            paged.append(log2((K*q+shared[bc])/(K+shared_totals[b])))
            local[bc] += 1
            shared[bc] += 1
            local_totals[b] += 1
            shared_totals[b] += 1
    return tuple(fsum(z) for z in (fixed1,linewise,paged,fixed2))


def rising_log(value, count):
    return fsum(log2(value+n) for n in range(count))


def collapsed(fit, lines, prior, size):
    parts = [previous.counts([text],True) for text in lines]
    full = previous.counts(lines,True)
    def urn(numerators,denominators):
        a = fsum(rising_log(K*prior[bc],n) for bc,n in sorted(numerators.items()))
        b = fsum(rising_log(K,n) for n in denominators.values())
        return a-b
    fixed1 = fsum(n*log2(prior[bc]) for bc,n in sorted(full.next_pair.items()))
    fixed2 = fsum(n*log2(previous.base_probability(fit,abc,size,True)) for abc,n in sorted(full.triples.items()))
    separate = fsum(urn(x.next_pair,x.middle) for x in parts)
    return fixed1,separate,urn(full.next_pair,full.middle),fixed2


def page_scores(fit, lines, alphabet, audit):
    size = len(alphabet)
    prior = {b+c:mean_row(fit,b+c,size,audit) for b,c in product(alphabet,repeat=2)}
    starts = fsum(log2((fit.starts[text[:2]]+1/size**2)/(fit.starts.total()+1)) for text in lines)
    continuation = collapsed if audit else sequential
    parts = continuation(fit,lines,prior,size)
    return dict(zip(MODELS,(x+starts for x in parts),strict=True))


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
    prefix = 'PAGE_CONTINUATION_SHARING_'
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
                    assert abs(s['LINE']-s['PAGE'])<1e-11
                rows[g].append(dict(page=p,lines=len(ls),n=sum(map(len,lines)),
                    locus_sha=sha256(encode(sorted(ls))).hexdigest(),scores=s))
            info = dict(pages=len(query),lines=sum(map(len,query.values())),fit_groups=len(fit_groups),fit_events=fit.n)
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='HELD_PAGE_SCORES',fold=fold,**info))
        ledger = {g:dict(pages=rs,n=sum(r['n'] for r in rs),
                  scores={model:fsum(r['scores'][model] for r in rs) for model in MODELS}) for g,rs in rows.items()}
        views[view].update(ledger=ledger,fits=fits,comparison=compare(ledger,1918000+100*i,audit))
    passes = lambda c,k:all(v['comparison'][c][k] for v in views.values())
    if passes('PAGE-LINE','positive') and passes('PAGE-FIXED_ONE','positive'):
        status = 'PAGE_WINS'
    elif passes('PAGE-LINE','negative') and passes('LINE-FIXED_ONE','positive'):
        status = 'LINE_WINS'
    elif passes('PAGE-FIXED_ONE','negative') and passes('LINE-FIXED_ONE','negative'):
        status = 'FIXED_ONE_WINS'
    else:
        status = 'OPEN'
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def qualify():
    alphabet = 'ab'
    stock = ['abababab','aaaaaaaa','abbbabab']
    pfit,afit = (previous.counts(stock,audit) for audit in (False,True))
    repeated = ['a'*14,'a'*15,'a'*16]
    disagreeing = ['a'*16,'ab'*8,'a'*16,'ab'*8]
    for lines in (repeated,disagreeing,['aba'],['abaaabb','ababa']):
        a = page_scores(pfit,lines,alphabet,False)
        b = page_scores(afit,lines,alphabet,True)
        rev = page_scores(pfit,list(reversed(lines)),alphabet,False)
        assert max(abs(a[k]-b[k]) for k in MODELS)<1e-10
        assert max(abs(a[k]-rev[k]) for k in MODELS)<1e-10
    same = page_scores(pfit,['aba'],alphabet,False)
    assert same['LINE']==same['PAGE']
    supportive = page_scores(pfit,repeated,alphabet,False)
    assert supportive['PAGE']>supportive['LINE']
    mixed = page_scores(pfit,disagreeing,alphabet,False)
    assert mixed['LINE']>mixed['PAGE']
    texts = [''.join(w) for w in product(alphabet,repeat=3)]
    density = [page_scores(pfit,[a,b],alphabet,False) for a,b in product(texts,repeat=2)]
    assert all(abs(fsum(2.**r[k] for r in density)-1.)<1e-12 for k in MODELS)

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
        checks=['binary normalization','donor-free shared versus independent forecasts',
                'one-line equality and permutation invariance','both full-size invented phases']))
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
