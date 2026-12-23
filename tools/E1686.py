"""Forecast the page allocation of distinct unfamiliar spellings."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import comb, fsum, prod, log2
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1685 as previous

base,edits,encode,prior = previous.base,previous.edits,previous.encode,previous.prior
SOURCE = previous.SOURCE
OUT = 'results/E1686'
REG = 'data/metadata/E1686_registration.json'
PROTOCOL = 'experiments/E1686_SINGLETON_NOVELTY_ALLOCATION_PROTOCOL.md'
CODE = 'tools/E1686.py'
LAWS = ('EXCHANGEABLE','CLUSTER','BALANCE')
POWERS = (1,0,2)
GRID = tuple(Fraction(k,4) for k in range(5))
METRICS = ('WITHIN','ACROSS','ZERO_PAGE')
REPLICATES = 49


@lru_cache(maxsize=8192)
def partition(sizes,total,power,audit):
    if not 0<=total<=sum(sizes):
        return 0
    if len(sizes)==0:
        return int(total==0)
    if audit:
        n,*rest = sizes
        return sum(comb(n,k)**power*partition(tuple(rest),total-k,power,True)
                   for k in range(max(0,total-sum(rest)),min(total,n)+1))
    poly = [1]+[0]*total
    for n in sizes:
        row = [comb(n,k)**power for k in range(min(n,total)+1)]
        poly = [sum(a*poly[j-k] for k,a in enumerate(row[:j+1])) for j in range(total+1)]
    return poly[total]


def laws(sizes,observed,audit):
    k = sum(observed)
    multiplicity = prod(comb(n,x) for n,x in zip(sizes,observed,strict=True))
    z = [partition(sizes,k,p,audit) for p in POWERS]
    assert z[0]==comb(sum(sizes),k) and z[0]**2<=z[1]*z[2]
    ps = [Fraction(multiplicity**p,multiplicity*d) for p,d in zip(POWERS,z,strict=True)]
    return ps,z[0]**2<z[1]*z[2],z


def choose_counts(sizes,total,power,audit,rng):
    counts = []
    for i,n in enumerate(sizes):
        suffix = sizes[i+1:]
        low,high = max(0,total-sum(suffix)),min(total,n)
        weights = [comb(n,k)**power*partition(suffix,total-k,power,audit) for k in range(low,high+1)]
        assert all(weights)
        rank = rng.randrange(sum(weights))
        k = low+previous.page.generation.ticket(previous.page.generation.cumulative(weights),rank,audit)
        counts.append(k)
        total -= k
    assert total==0
    return counts


def prep(rows,audit,budget):
    witnesses,counts = defaultdict(set),Counter()
    for r in rows:
        w = r['word']
        witnesses[w].add(r['fold'])
        counts[r['group'],w] += 1
    by_group = defaultdict(Counter)
    by_fold = defaultdict(set)
    if audit:
        for r in rows:
            by_group[r['group']][r['word']] += 1
            by_fold[r['fold']].add(r['word'])
    outside = {f:set.union(*(v for k,v in by_fold.items() if f!=k)) for f in by_fold}
    frame = defaultdict(lambda:defaultdict(list))
    repeated = 0
    for r in rows:
        budget()
        w,g,p,f,role = (r[k] for k in ('word','group','page','fold','role'))
        count = by_group[g][w] if audit else counts[g,w]
        if count!=1:
            repeated += 1
            continue
        label = w not in outside[f] if audit else len(witnesses[w])==1
        key = g,f,role,prior.model.shape(w)
        frame[key][p].append([r['locus'],r['position'],edits.word_hash(w),label])
    cells = []
    for (g,f,role,shape),pages in sorted(frame.items()):
        p = sorted(pages)
        data = [pages[k] for k in p]
        sizes = tuple(map(len,data))
        observed = tuple(sum(x[3] for x in rs) for rs in data)
        ps,informative,z = laws(sizes,observed,audit)
        cells.append(dict(group=g,fold=f,role=role,shape=shape,pages=p,slots=data,sizes=sizes,
                          observed=observed,probabilities=ps,informative=informative,partition=z))
    assert sum(sum(c['sizes']) for c in cells)+repeated==len(rows)
    return cells,repeated


def support(cells):
    n = sum(sum(c['sizes']) for c in cells)
    return [n,len({c['group'] for c in cells})]


def fit(training,index):
    grouped = defaultdict(list)
    for c in training:
        grouped[c['group']].append(c)
    means = []
    for w in GRID:
        gains = []
        for group in grouped.values():
            g = []
            for c in group:
                q,p = c['probabilities'][0],c['probabilities'][index]
                ratio = (1-w)+w*p/q
                g.append(log2(ratio.numerator)-log2(ratio.denominator))
            gains.append(fsum(g)/sum(sum(c['sizes']) for c in group))
        means.append(fsum(gains)/len(gains))
    best = max(means)
    return next(w for w,v in zip(GRID,means,strict=True) if v>=best-1e-12),means


def score(cells,fits,audit,index):
    by_group = defaultdict(list)
    predictions = []
    for c in cells:
        q,a,b = c['probabilities']
        wa,wb = fits[c['fold']]
        exact = [q,(1-wa)*q+wa*a,(1-wb)*q+wb*b]
        predictions.append([str(p) for p in exact])
        by_group[c['group']].append((sum(c['sizes']),[log2(p.numerator)-log2(p.denominator) for p in exact]))
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for i,j in combinations(range(3),2):
        rows = [dict(group=g,glyphs=sum(n for n,_ in v),gain_bits=fsum(a[i]-a[j] for _,a in v))
                for g,v in sorted(by_group.items())]
        result = boot(rows,1686000+index)
        result['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in rows)
        contrasts[LAWS[i]+'-'+LAWS[j]] = result
    return contrasts,predictions


def indicators(sizes,counts):
    within = sum(comb(n,2) for n in sizes)
    local = sum(comb(k,2) for k in counts)
    return [within,local,comb(sum(sizes),2)-within,comb(sum(counts),2)-local,len(sizes),counts.count(0)]


def measure(cells,counts):
    groups = defaultdict(lambda:[0]*6)
    for c,k in zip(cells,counts,strict=True):
        for i,x in enumerate(indicators(c['sizes'],k)):
            groups[c['group']][i] += x
    details = dict(sorted(groups.items()))
    support = [[sum(v[i] for v in details.values()),sum(v[i]>0 for v in details.values())] for i in (0,2,4)]
    values = [[v[i+1]/v[i] for v in details.values() if v[i]] for i in (0,2,4)]
    return details,support,[1000*fsum(v)/len(v) if v else None for v in values]


def panel(cells,fits,audit,index,budget,checkpoint):
    counts,support,observed = measure(cells,[c['observed'] for c in cells])
    if any(n<100 or groups<12 for n,groups in support[:2]):
        return dict(support=support,observed=observed,observed_group_counts=counts,status='UNASSESSABLE_PANEL')
    models = {}
    for i,law in enumerate(LAWS):
        rows = []
        for rep in range(REPLICATES):
            budget()
            seed = 1686100+10000*index+100*i+rep
            rng = Random(seed)
            draws,assignments = [],[]
            for c in cells:
                power = 1
                if i:
                    w = fits[c['fold']][i-1]
                    if rng.randrange(w.denominator)<w.numerator:
                        power = POWERS[i]
                k = choose_counts(c['sizes'],sum(c['observed']),power,audit,rng)
                draws.append(k)
                assignments.append([sorted(rng.sample(range(n),x)) for n,x in zip(c['sizes'],k,strict=True)])
            details,_,values = measure(cells,draws)
            rows.append(dict(seed=seed,hash=sha256(encode(assignments)).hexdigest(),details=details,rates=values))
            if rep%10==9 or rep==REPLICATES-1:
                checkpoint(dict(view=index,law=law,replicates=rep+1,last_hash=rows[-1]['hash']))
        summary = {}
        for j,k in enumerate(METRICS):
            vals = [r['rates'][j] for r in rows]
            o,mean = observed[j],fsum(vals)/len(vals)
            low,high = min(vals),max(vals)
            summary[k] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=rows,summary=summary,passes=all(x['passes'] for x in summary.values()))
    return dict(support=support,observed=observed,observed_group_counts=counts,models=models,status='COMPLETE')


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        rows,identities,coverage = prior.previous.project(entries[v],budget)
        cells,repeated = prep(rows,audit,budget)
        informative = [c for c in cells if c['informative']]
        training = {f:[c for c in informative if c['fold']!=f] for f in sorted({r['fold'] for r in rows})}
        s = dict(words=len(rows),singleton=support(cells),informative=support(informative),repeated=repeated,
                 fitting={str(f):support(r) for f,r in training.items()})
        views[v] = dict(support=s,identities=identities,coverage=coverage,
                        cells=[c | dict(probabilities=list(map(str,c['probabilities']))) for c in cells])
        prepared[v] = informative,training
        checkpoint(dict(view=v,support=s))
    for v in views.values():
        s = v['support']
        n,g = s['informative']
        if n<200 or g<16 or any(a<100 or b<8 for a,b in s['fitting'].values()):
            return dict(outcome='UNASSESSABLE_SINGLETON_ALLOCATION',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        cells,training = prepared[v]
        estimates = {f:[fit(r,j) for j in (1,2)] for f,r in training.items()}
        fits = {f:[w for w,_ in pair] for f,pair in estimates.items()}
        contrasts,predictions = score(cells,fits,audit,i)
        views[v].update(contrasts=contrasts,predictions=predictions,
            fits={str(f):[[str(w),m] for w,m in pair] for f,pair in estimates.items()},
            panel=panel(cells,fits,audit,i,budget,checkpoint))
    def wins(a,b):
        forward = LAWS.index(a)<LAWS.index(b)
        k,sign = (a+'-'+b,1) if forward else (b+'-'+a,-1)
        return all(sign*v['contrasts'][k]['summary']['mean']>.02 and
                   sign*v['contrasts'][k]['summary']['low' if forward else 'high']>1e-10 for v in views.values())
    winners = [a for a in LAWS[1:] if all(wins(a,b) for b in LAWS if b!=a)]
    assert len(winners)<=1
    joint = {law:all(v['panel']['status']=='COMPLETE' and v['panel']['models'][law]['passes']
                     for v in views.values()) for law in LAWS}
    return dict(outcome=winners[0]+'_WINS_SINGLETON_ALLOCATION' if winners else 'UNRESOLVED_SINGLETON_ALLOCATION',
                joint=joint,views=views,source_policy_counts=policy)


def qualify():
    for sizes in ((1,1),(3,3),(2,3,4),(1,3,2,4)):
        for total in range(sum(sizes)+1):
            vectors = [k for k in product(*(range(n+1) for n in sizes)) if sum(k)==total]
            mass = [Fraction() for _ in POWERS]
            for k in vectors:
                ps,active,z = laws(sizes,k,False)
                assert (ps,active,z)==laws(sizes,k,True)
                labels = prod(comb(n,j) for n,j in zip(sizes,k,strict=True))
                mass = [a+labels*p for a,p in zip(mass,ps,strict=True)]
            assert mass==[1,1,1]
            for p in POWERS:
                for seed in range(5):
                    assert choose_counts(sizes,total,p,False,Random(seed))==choose_counts(sizes,total,p,True,Random(seed))
    edge,_,_ = laws((3,3),(0,3),True)
    middle,_,_ = laws((3,3),(1,2),True)
    assert edge[1]>edge[0]>edge[2] and middle[2]>middle[0]>middle[1]


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,previous.page.working_set())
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
        return previous.page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def fixture():
    alphabet = prior.model.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    width = len(alphabet)
    groups,overall = Counter(),Counter()
    for row,split,folds in previous.owned_source.fixture():
        source,g = row['source'],row['folio_group']
        opening = ((row['source_line_start']-1)//45)%2==0
        page = g+('r' if opening else 'v')
        locus = page+'.'+row['locus_id'].split('.',1)[1]
        split = {key:spec | dict(pages=[key+'r',key+'v']) for key,spec in split.items()}
        words = []
        for i in range(len(row['tokens'])):
            groups[source,g] += 1
            overall[source] += 1
            local = groups[source,g]
            novel = local%(4 if opening else 2)==0
            n = overall[source] if novel else local
            middle = ''.join(alphabet[n//(width**j)%width] for j in range(5))
            words.append('a'+('y' if novel else 'o')+middle+'d' if i!=1 else 'abbbbbbd')
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(locus_id=locus,tokens=words,units=units,spans=spans),split,folds


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    previous.layout_metadata()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(v['support']['words'] for v in r['views'].values())==17676
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive label normalization','independent exact partition and integer tickets','cluster and balance directions',
                'fold membership and singleton audit','native metadata loader','17,676 full-size words and 294 draws']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        previous.layout_metadata()
        qualify()
        print('LAYOUT_AND_FORMULAS_PASS')
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = previous.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
