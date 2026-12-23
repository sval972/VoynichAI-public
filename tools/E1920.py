"""Generate unspaced sign streams and test conditional word recurrence."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate,product
from math import fsum
from pathlib import Path
from random import Random
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1919 as model

lower,previous = model.lower,model.previous
context,markers = model.context,model.markers
base,page,encode = model.base,model.page,model.encode
free,partition,held = context.free,context.partition,context.held
SOURCE = model.SOURCE
OUT = 'results/E1920'
REG = 'data/metadata/E1920_registration.json'
PROTOCOL = 'experiments/E1920_GENERATED_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1920.py'
WEIGHTS = 'data/metadata/E1912_closure.json'
HARD_SECONDS = 1200
K = previous.STRENGTH
DRAWS = 3
MODELS = ('STATIC_TWO','PAGE_BACKOFF')
CONTRASTS = (('PAGE_BACKOFF','STATIC_TWO'),('PAGE_BACKOFF','observed'),('STATIC_TWO','observed'))


class TicketTable:
    def __init__(self,weights,audit):
        self.labels,self.weights = zip(*weights,strict=True)
        assert all(isinstance(w,int) and w>0 for w in self.weights)
        self.cumulative = tuple(accumulate(self.weights))
        self.total = self.cumulative[-1]
        self.audit = audit

    def pick(self,ticket):
        assert 0<=ticket<self.total
        if not self.audit:
            return self.labels[bisect_right(self.cumulative,ticket)]
        for symbol,w in zip(self.labels,self.weights,strict=True):
            if ticket<w:
                return symbol
            ticket -= w
        raise AssertionError('unassigned ticket')

    def draw(self,rng):
        return self.pick(rng.randrange(self.total))


class Generator:
    def __init__(self,fit,alphabet,audit):
        size = len(alphabet)
        self.fit = fit
        pair_weights = [(a+b,fit.starts[a+b]*size**2+1) for a,b in product(alphabet,repeat=2)]
        self.started = TicketTable(pair_weights,audit)
        assert self.started.total==(fit.starts.total()+1)*size**2
        self.fixed = {}
        for ab,n in fit.context.items():
            row = [(c,fit.triples[ab+c]) for c in alphabet if fit.triples[ab+c]]
            self.fixed[ab] = TicketTable(row,audit)
            assert self.fixed[ab].total==n
        self.backoff = {}
        amount = 2*fit.n+size
        for b in alphabet:
            denom = amount*(fit.middle[b]+K)
            if audit:
                counts = []
                for c in alphabet:
                    k = lower.mean_row(fit,b+c,size,True)*denom
                    assert k.denominator==1
                    counts.append((c,k.numerator))
            else:
                counts = [(c,amount*fit.next_pair[b+c]+K*(2*fit.final[c]+1)) for c in alphabet]
            self.backoff[b] = TicketTable(counts,audit)
            assert self.backoff[b].total==denom

    def line(self,n,rng,history):
        text = list(self.started.draw(rng))
        for _ in range(n-2):
            ab = ''.join(text[-2:])
            b = ab[-1]
            m = self.fit.context[ab]
            ticket = rng.randrange(m+K)
            if ticket<m:
                c = self.fixed[ab].pick(ticket)
            elif history is None:
                c = self.backoff[b].draw(rng)
            else:
                past = history[b]
                repeat = rng.randrange(K+len(past))
                c = past[repeat-K] if repeat>=K else self.backoff[b].draw(rng)
                past.append(c)
            text.append(c)
        assert len(text)==n
        return ''.join(text)


def generate(query,texts,factory,view,budget):
    records = {}
    for p,members in sorted(query.items()):
        cohort_histories = [defaultdict(list) for _ in range(DRAWS)]
        for l in sorted(members):
            budget()
            result = {}
            for name in MODELS:
                draws = []
                for i,h in enumerate(cohort_histories):
                    seed = int.from_bytes(sha256(encode(['E1920',view,l,i])).digest()[:8],'big')
                    z = factory.line(len(texts[l]),Random(seed),h if name=='PAGE_BACKOFF' else None)
                    draws.append(z)
                result[name] = draws
            assert all(a[:2]==b[:2] for a,b in zip(*result.values(),strict=True))
            records[l] = result
    return records


def contrast(ledger,seed,audit):
    differences = {}
    for i,(a,b) in enumerate(CONTRASTS):
        values = {}
        for j,(metric,margin) in enumerate(free.MARGINS.items()):
            points = {}
            for g,r in ledger.items():
                if r['ordered'][metric] is None:
                    continue
                x = [item[metric] for item in r[a]]
                y = [r[b][metric]]*DRAWS if b=='observed' else [item[metric] for item in r[b]]
                points[g] = [p-q for p,q in zip(x,y,strict=True)]
            d = {g:fsum(z)/DRAWS for g,z in points.items()}
            stats = partition.effects.effect(d,seed+10*i+j,audit)[0]
            cohort = [fsum(z[k] for z in points.values())/len(points) for k in range(DRAWS)]
            values[metric] = stats | dict(cohort=cohort,
                positive=min(stats['mean'],stats['deletion'][0],*cohort)>margin and stats['range'][0]>0.,
                negative=max(stats['mean'],stats['deletion'][1],*cohort)<-margin and stats['range'][1]<0.,
                equivalent=max(map(abs,(stats['mean'],*stats['deletion'],*stats['range'],*cohort)))<margin)
        differences[a+'-'+b] = values
    return differences


def group_summary(loci,src,generated,weights,law,stock,audit,budget):
    recorded,ordered = free.GroupMoments(),free.GroupMoments()
    synthetic = {name:[free.GroupMoments() for _ in range(DRAWS)] for name in MODELS}
    for l in loci:
        budget()
        words = src[l]['tokens']
        original = ''.join(words)
        recorded.add(Counter(words),stock)
        inferred = {original:context.prior_line(original,law,weights,audit,budget)}
        ordered.add(inferred[original],stock)
        for name,cohorts in synthetic.items():
            for z,m in zip(generated[l][name],cohorts,strict=True):
                if z not in inferred:
                    inferred[z] = context.prior_line(z,law,weights,audit,budget)
                m.add(inferred[z],stock)
    return dict(observed=recorded.summary(),ordered=ordered.summary(),
        **{name:[z.summary() for z in values] for name,values in synthetic.items()})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned,weights):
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
    prefix = 'GENERATED_RECURRENCE_'
    if not all(r['support']['passes'] for r in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,pages = frames[view]
        rows = markers.spelling.project(src,audit,budget)
        records,ledgers,fits,page_ids = {},{},{},{}
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fitting,law = held.fold_member(src,rows,fold,audit)
            fit_groups = {r['group'] for r in fitting.values()}
            fit = previous.counts([texts[l] for l in fitting],audit)
            factory = Generator(fit,previous.ALPHABET,audit)
            stock = {w for r in fitting.values() for w in r['tokens']}
            query = {p:ls for p,ls in pages.items() if src[ls[0]]['fold']==fold}
            emitted = generate(query,texts,factory,view,budget)
            assert set(emitted).isdisjoint(records)
            records.update({l:{name:[sha256(z.encode()).hexdigest() for z in seq]
                               for name,seq in d.items()} for l,d in emitted.items()})
            groups = defaultdict(list)
            for p,ls in query.items():
                page_ids[p] = dict(lines=len(ls),n=sum(len(texts[l]) for l in ls),
                                   locus_sha=sha256(encode(sorted(ls))).hexdigest())
                for l in ls:
                    groups[src[l]['group']].append(l)
            for g,ls in sorted(groups.items()):
                assert g not in fit_groups and g not in ledgers
                ledgers[g] = group_summary(ls,src,emitted,weights[str(fold)],law,stock,audit,budget)
            info = dict(pages=len(query),lines=len(emitted),groups=len(groups),
                        fit_groups=len(fit_groups),fit_events=fit.n)
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='GENERATED_GROUP_RATES',fold=fold,**info))
            law.log_symbol.cache_clear()
            del law
            gc.collect()
        views[view].update(ledger=ledgers,fits=fits,identities=records,geometry=page_ids,
                          comparison=contrast(ledgers,1920000+100*i,audit))
    key = 'PAGE_BACKOFF-STATIC_TWO'
    status = 'OPEN'
    for field,name in (('positive','PAGE_ADDS'),('negative','STATIC_ADDS'),('equivalent','SHARING_NEAR_EQUIVALENT')):
        if all(v['comparison'][key]['recurrence'][field] for v in views.values()):
            status = name
            break
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def qualify():
    alphabet = 'ab'
    training = ['bbbaaaba','aabbababa','aaaaabab']
    f = previous.counts(training,True)
    producer = Generator(previous.counts(training,False),alphabet,False)
    audit = Generator(f,alphabet,True)
    for ab in ('aa','ab','ba','bb'):
        for c in alphabet:
            bc = ab[1]+c
            row = audit.backoff[ab[1]]
            exact = Fraction(row.weights[row.labels.index(c)],row.total)
            assert exact==lower.mean_row(f,bc,2,True)
            q = (f.triples[ab+c]+K*exact)/(f.context[ab]+K)
            assert q==previous.base_probability(f,ab+c,2,True)
    for table,other in [(producer.started,audit.started)]+[
            (producer.backoff[b],audit.backoff[b]) for b in alphabet]:
        assert table.labels==other.labels and table.weights==other.weights
        assert table.pick(0)==other.pick(0) and table.pick(table.total-1)==other.pick(table.total-1)
        for ticket in table.cumulative[:-1]:
            assert table.pick(ticket-1)==other.pick(ticket-1) and table.pick(ticket)==other.pick(ticket)
    a,b = defaultdict(list),defaultdict(list)
    for seed,n in enumerate((33,43,82)):
        x = producer.line(n,Random(seed),a)
        y = audit.line(n,Random(seed),b)
        assert x==y and a==b
        assert producer.line(n,Random(seed),None)==audit.line(n,Random(seed),None)
    assert sum(map(len,a.values()))>0

def run_once(path,digest,split,folds,out,audit,freeze,weights,owned=False):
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
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned,weights)
        budget()
        assert len(encode(result))<=8*1024**2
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
        weights = {str(i):.5 for i in range(5)}
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,weights,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert len(result['views'])==2 and all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact routing and common initial probabilities','integer ticket boundaries','stateful replay',
                'full generated partition inference and independent audit']))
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
    weights = {k:v['before_probability'] for k,v in base.load(WEIGHTS)['learned_weights'].items()}
    assert set(weights)=={str(i) for i in range(5)} and all(0.<=w<=1. for w in weights.values())
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze,weights)))


if __name__=='__main__':
    main()
