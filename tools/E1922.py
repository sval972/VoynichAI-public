"""Compare page and line sharing of full two-context continuation rows."""
from collections import Counter, defaultdict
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
sys.path.insert(0,str(ROOT))
from tools import E1918 as lower

previous = lower.previous
base,page,encode = lower.base,lower.page,lower.encode
context,markers = lower.context,lower.markers
SOURCE = lower.SOURCE
OUT = 'results/E1922'
REG = 'data/metadata/E1922_registration.json'
PROTOCOL = 'experiments/E1922_WHOLE_TRANSITION_ROW_SHARING_PROTOCOL.md'
CODE = 'tools/E1922.py'
HARD_SECONDS = 300
K = previous.STRENGTH
MODELS = ('STATIC_TWO','LINE_ROW','PAGE_ROW')
CONTRASTS = (('PAGE_ROW','LINE_ROW'),('PAGE_ROW','STATIC_TWO'),('LINE_ROW','STATIC_TWO'))


def sequential(lines, prior):
    group_counts,group_totals = Counter(),Counter()
    terms = [[],[],[]]
    for s in lines:
        counts,totals = Counter(),Counter()
        for a,b,c in zip(s,s[1:],s[2:]):
            key,ctx = a+b+c,a+b
            q = prior(key)
            terms[0].append(log2(q))
            terms[1].append(log2((K*q+counts[key])/(K+totals[ctx])))
            terms[2].append(log2((K*q+group_counts[key])/(K+group_totals[ctx])))
            counts[key] += 1
            group_counts[key] += 1
            totals[ctx] += 1
            group_totals[ctx] += 1
    return tuple(fsum(t) for t in terms)


def collapsed(lines,prior):
    individual = [previous.counts([s],True) for s in lines]
    pooled = previous.counts(lines,True)
    def conditional(frequency):
        terms = fsum(lower.rising_log(K*prior(k),n) for k,n in sorted(frequency.triples.items()))
        norm = fsum(lower.rising_log(K,n) for n in frequency.context.values())
        return terms-norm
    static = fsum(n*log2(prior(k)) for k,n in sorted(pooled.triples.items()))
    return static, fsum(conditional(c) for c in individual), conditional(pooled)


def page_scores(fit,lines,alphabet,audit):
    size = len(alphabet)
    means = {}
    def prior(k):
        if k not in means:
            means[k] = previous.base_probability(fit,k,size,audit)
        return means[k]
    starts = fsum(log2((fit.starts[s[:2]]+1/size**2)/(fit.starts.total()+1)) for s in lines)
    score = collapsed if audit else sequential
    return dict(zip(MODELS,(starts+x for x in score(lines,prior)),strict=True))


def qualify():
    alphabet = 'ab'
    pfit,afit = (previous.counts(['abababaab','bbaaaaa'],audit) for audit in (False,True))
    for lines in (['aba'],['aababababba','bbabbaaa'],['abababababab','abababababab']):
        a = page_scores(pfit,lines,alphabet,False)
        b = page_scores(afit,lines,alphabet,True)
        flip = page_scores(afit,lines[::-1],alphabet,True)
        assert max(abs(a[k]-b[k]) for k in MODELS)<1e-10
        assert max(abs(a[k]-flip[k]) for k in MODELS)<1e-10
    same = page_scores(afit,['aba'],alphabet,True)
    assert max(same.values())-min(same.values())<1e-12
    neutral = previous.counts([],True)
    shared = page_scores(neutral,['a'*16,'a'*16,'a'*16],alphabet,True)
    mixed = page_scores(neutral,['a'*16,'aab'*5+'a'],alphabet,True)
    assert shared['PAGE_ROW']>shared['LINE_ROW'] and mixed['LINE_ROW']>mixed['PAGE_ROW']
    texts = [''.join(x) for x in product(alphabet,repeat=4)]
    probabilities = [page_scores(pfit,[a,b],alphabet,False) for a,b in product(texts,repeat=2)]
    assert all(abs(fsum(2.**r[k] for r in probabilities)-1.)<1e-12 for k in MODELS)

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
    prefix = 'WHOLE_TRANSITION_ROW_SHARING_'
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
                    assert abs(s['LINE_ROW']-s['PAGE_ROW'])<1e-11
                rows[g].append(dict(page=p,lines=len(ls),n=sum(map(len,lines)),
                    locus_sha=sha256(encode(sorted(ls))).hexdigest(),scores=s))
            info = dict(pages=len(query),lines=sum(map(len,query.values())),fit_groups=len(fit_groups),fit_events=fit.n)
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='HELD_PAGE_SCORES',fold=fold,**info))
        ledger = {g:dict(pages=rs,n=sum(r['n'] for r in rs),
                  scores={model:fsum(r['scores'][model] for r in rs) for model in MODELS}) for g,rs in rows.items()}
        views[view].update(ledger=ledger,fits=fits,comparison=compare(ledger,1922000+100*i,audit))
    passes = lambda c,k:all(v['comparison'][c][k] for v in views.values())
    if passes('PAGE_ROW-LINE_ROW','positive') and passes('PAGE_ROW-STATIC_TWO','positive'):
        status = 'PAGE_WINS'
    elif passes('PAGE_ROW-LINE_ROW','negative') and passes('LINE_ROW-STATIC_TWO','positive'):
        status = 'LINE_WINS'
    elif passes('PAGE_ROW-STATIC_TWO','negative') and passes('LINE_ROW-STATIC_TWO','negative'):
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
        checks=['exact conditional normalization','supportive and conflicting row fixtures',
                'one-line equality and page permutation invariance','both full-size invented phases']))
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
