"""Forecast complete held word-by-role tables and sample their placements."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import comb, factorial, fsum, gcd, log2, prod
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1836 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
matched,bound,SOURCE = earlier.matched,earlier.bound,earlier.SOURCE
OUT = 'results/E1837'
REG = 'data/metadata/E1837_registration.json'
PROTOCOL = 'experiments/E1837_HELD_ROLE_ALLOCATION_PROTOCOL.md'
CODE = 'tools/E1837.py'
LAWS = ('UNIFORM','MARKS','LEXICAL')
ROLES = ('SECOND','INTERIOR','LAST')
STEP = ((1,0),(0,0),(0,1))
DRAWS = 39
CAP = 25_000_000


def coefficients(weights,totals,audit,guard):
    s,i,t = totals
    rows = [{(0,0):1}]
    for size,w in enumerate(weights,1):
        previous = rows[-1]
        row = {}
        if audit:
            for a in range(min(s,size)+1):
                for b in range(max(0,size-a-i),min(t,size-a)+1):
                    q = sum(previous.get((a-u,b-v),0)*z for (u,v),z in zip(STEP,w,strict=True))
                    if q:
                        row[a,b] = q
        else:
            row = defaultdict(int)
            for (a,b),q in previous.items():
                for (u,v),z in zip(STEP,w,strict=True):
                    x,y = a+u,b+v
                    if x<=s and y<=t and size-x-y<=i:
                        row[x,y] += q*z
        guard(len(row))
        rows.append(row)
    assert rows[-1].keys()=={(s,t)}
    return rows


def table_weight(counts,weights,audit):
    value = 1
    for w,a in sorted(counts.items()):
        n = a.total()
        if audit:
            ways = factorial(n)//prod(factorial(a[j]) for j in range(3))
        else:
            ways = comb(n,a[0])*comb(n-a[0],a[1])
        value *= ways*prod(k**a[j] for j,k in enumerate(weights[w]))
    return value


def backward_parts(dp,weights,j,a,b):
    return [dp[j].get((a-u,b-v),0)*w for (u,v),w in zip(STEP,weights[j],strict=True)]


def draw(words,weights,totals,dp,rng):
    roles = [[],[],[]]
    a,_,b = totals
    for j in range(len(words)-1,-1,-1):
        counts = backward_parts(dp,weights,j,a,b)
        total = sum(counts)
        assert total==dp[j+1][a,b] and total>0
        r = rng.randrange(total)
        for k,n in enumerate(counts):
            if r<n:
                break
            r -= n
        roles[k].append(words[j])
        u,v = STEP[k]
        a,b = a-u,b-v
    assert (a,b)==(0,0) and tuple(map(len,roles))==totals
    return roles


def line_slots(rows,entries):
    pages = defaultdict(list)
    identity = {}
    for r in rows:
        l,i,w,p,g,f = (r[k] for k in ('locus','i','word','page','group','fold'))
        assert entries[l]['tokens'][i]==w
        shape = (len(w),len(entries[l]['units'][i]),int(bool(r['kind'])))
        assert identity.setdefault(p,(g,f))==(g,f)
        pages[p].append((l,ROLES.index(r['role']),shape,w))
    return [(p,*identity[p],z) for p,z in sorted(pages.items())]


def marks(w):
    return w.startswith('q'),w.endswith('y')


def fit(pages):
    by_mark,by_word = defaultdict(Counter),defaultdict(Counter)
    for _,_,_,rows in pages:
        for _,r,s,w in rows:
            by_mark[s,marks(w)][r] += 1
            by_word[s,w][r] += 1
    return by_mark,by_word


def weights(shape,w,model,fitted):
    if model=='UNIFORM':
        return (1,1,1)
    by_mark,by_word = fitted
    mark_counts = by_mark.get((shape,marks(w)),{})
    q = tuple(mark_counts.get(r,0)+1 for r in range(3))
    if model=='LEXICAL':
        word_counts = by_word.get((shape,w),{})
        total = sum(q)
        q = tuple(total*word_counts.get(r,0)+25*n for r,n in enumerate(q))
    scale = gcd(*q)
    return tuple(n//scale for n in q)


def collisions(rows,words,audit):
    if audit:
        past = defaultdict(Counter)
        lines = defaultdict(list)
        for (l,r,s,_),w in zip(rows,words,strict=True):
            lines[l].append((r,(s[2],w)))
        total = 0
        for line in lines.values():
            for r,key in line:
                counts = past[key]
                total += counts.total()-counts[r]
            for r,key in line:
                past[key][r] += 1
        return total
    whole,within = defaultdict(lambda:[0,0,0]),defaultdict(lambda:[0,0,0])
    for (l,r,s,_),w in zip(rows,words,strict=True):
        whole[s[2],w][r] += 1
        within[l,s[2],w][r] += 1
    def pairs(table):
        return sum(a*b+a*c+b*c for a,b,c in table.values())
    return pairs(whole)-pairs(within)


def page_allocation(view,p,rows,fitted,audit,budget,guard):
    actual = [w for _,_,_,w in rows]
    n = len(rows)
    observed = collisions(rows,actual,audit)
    opp = collisions(rows,['*']*n,audit)
    cells = defaultdict(list)
    for i,(_,_,s,_) in enumerate(rows):
        cells[s].append(i)
    losses,draws,hashes,exact = {},{},{},{}
    support = [0,0]
    for model in LAWS:
        seed = [int.from_bytes(sha256(encode(['E1837',view,p,model,j])).digest()[:16],'big') for j in range(DRAWS)]
        rngs = [Random(z) for z in seed]
        page_draws = [[None]*n for _ in rngs]
        logs = []
        normalizers = sha256()
        for s,ix in sorted(cells.items()):
            budget()
            slots = [[] for _ in ROLES]
            counts = defaultdict(Counter)
            for i in ix:
                _,r,_,w = rows[i]
                slots[r].append(i)
                counts[w][r] += 1
            totals = tuple(map(len,slots))
            informative = len(counts)>1 and sum(k>0 for k in totals)>1
            words = sorted(actual[i] for i in ix)
            if informative:
                if model==LAWS[0]:
                    support[0] += 1
                    support[1] += len(ix)
                w = {u:weights(s,u,model,fitted) for u in counts}
                sequence = [w[u] for u in words]
                dp = coefficients(sequence,totals,audit,guard)
                mass = table_weight(counts,w,audit)
                normalizer = dp[-1][totals[0],totals[2]]
                assert 0<mass<=normalizer
                normalizers.update(encode([s,str(mass),str(normalizer)]))
                logs.append(log2(normalizer)-log2(mass))
            else:
                assigned = [[actual[i] for i in k] for k in slots]
            for rng,record in zip(rngs,page_draws,strict=True):
                simulated = draw(words,sequence,totals,dp,rng) if informative else assigned
                for src,dest in zip(simulated,slots,strict=True):
                    values = sorted(src)
                    rng.shuffle(values)
                    for i,w in zip(dest,values,strict=True):
                        assert record[i] is None
                        record[i] = w
        losses[model] = fsum(logs)
        draws[model] = [collisions(rows,q,audit) for q in page_draws]
        hashes[model] = sha256(encode(page_draws)).hexdigest()
        exact[model] = normalizers.hexdigest()
    return dict(page=p,words=n,cell_count=len(cells),informative=support,observed=observed,opportunities=opp,
                loss=losses,generated=draws,placements_sha=hashes,probability_sha=exact)


def summarize(groups,seed,audit):
    counts = [sum(r['informative'][j] for z in groups.values() for r in z) for j in range(2)]
    informative_groups = sum(any(r['informative'][0] for r in z) for z in groups.values())
    n = len(groups)
    support = informative_groups>=20 and counts[0]>=100 and counts[1]>=1000
    out = dict(groups=n,words=sum(r['words'] for z in groups.values() for r in z),informative=counts,
               informative_groups=informative_groups,support=support,pages=sum(map(len,groups.values())),
               status='UNASSESSABLE',ledger=groups)
    if not support:
        return out
    means = {g:{m:fsum(r['loss'][m] for r in z)/sum(r['words'] for r in z) for m in LAWS} for g,z in groups.items()}
    comparisons = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for j,(a,b) in enumerate((a,b) for a,b in product(LAWS,repeat=2) if a!=b):
        d = {g:z[b]-z[a] for g,z in means.items()}
        total = fsum(d.values())
        mean = total/n
        deletion = [(total-x)/(n-1) for x in d.values()]
        r = boot([dict(group=g,glyphs=1,gain_bits=x) for g,x in d.items()],seed+j)['summary']
        comparisons[a+'_'+b] = dict(mean=mean,range=[r['low'],r['high']],deletion=[min(deletion),max(deletion)],
                                    passes=min(mean,*deletion)>.015 and r['low']>0)
    seen = {g:sum(r['opportunities'] for r in z) for g,z in groups.items()}
    active = {g:z for g,z in groups.items() if seen[g]}
    observed = sum(F(sum(r['observed'] for r in z),seen[g]) for g,z in active.items())/len(active)
    generation = {}
    for m in LAWS:
        values = [sum(F(sum(r['generated'][m][j] for r in z),seen[g]) for g,z in active.items())/len(active)
                  for j in range(DRAWS)]
        ordered = sorted(values)
        low,mid,high = ordered[1],ordered[DRAWS//2],ordered[-2]
        generation[m] = dict(median=float(mid),range=[float(low),float(high)],values=list(map(str,values)),
                              passes=low<=observed<=high and abs(mid-observed)<=F(1,500))
    preferred = [m for m in LAWS if all(comparisons[m+'_'+k]['passes'] for k in LAWS if k!=m)]
    assert len(preferred)<=1
    winner = preferred[0] if preferred and generation[preferred[0]]['passes'] else 'OPEN'
    return out|dict(status=winner,predictive_winner=preferred,comparisons=comparisons,generation=generation,
                    observed=float(observed),recurrence_groups=len(active))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    states = 0
    def guard(n):
        nonlocal states
        states += n
        assert states<=CAP
    for k,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        pages = line_slots(rows,recs)
        groups = defaultdict(list)
        for held in sorted({f for _,_,f,_ in pages}):
            train = [z for z in pages if z[2]!=held]
            test = [z for z in pages if z[2]==held]
            assert not ({z[1] for z in train}&{z[1] for z in test})
            fitted = fit(train)
            for p,g,_,z in test:
                budget()
                groups[g].append(page_allocation(v,p,z,fitted,audit,budget,guard))
            checkpoint(dict(view=v,fold=held,pages=len(test),coefficient_states=states))
        views[v] = summarize(groups,1837000+6*k,audit)
    statuses = {r['status'] for r in views.values()}
    out = 'UNRESOLVED_HELD_ROLE_ALLOCATION'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_HELD_ROLE_ALLOCATION'
    elif len(statuses)==1 and next(iter(statuses)) in LAWS:
        out = 'HELD_ROLE_ALLOCATION_'+next(iter(statuses))
    return dict(outcome=out,decision=dict(status=out),views=views,source_policy_counts=policy,coefficient_states=states)


def qualify():
    words = ('a','a','b')
    by_word = {'a':(2,1,1),'b':(1,3,1)}
    totals = (1,1,1)
    seq = [by_word[w] for w in words]
    ways = defaultdict(int)
    for labels in product(range(3),repeat=3):
        if tuple(labels.count(i) for i in range(3))==totals:
            ways[labels[2]] += prod(w[r] for w,r in zip(seq,labels,strict=True))
    for audit in (False,True):
        dp = coefficients(seq,totals,audit,lambda n:None)
        assert dp[-1][1,1]==sum(ways.values())
        for b in range(3):
            counts = {'a':Counter(set(range(3))-{b}),'b':Counter([b])}
            assert table_weight(counts,by_word,audit)==ways[b]
        for j in range(40):
            drawn = draw(words,seq,totals,dp,Random(j))
            assert tuple(map(len,drawn))==totals and Counter(sum(drawn,[]))==Counter(words)
        s = (2,2,0)
        rows = [('l',0,s,'aa'),('l',2,s,'aa'),('r',2,s,'aa'),('r',1,(2,2,1),'aa')]
        assert collisions(rows,['aa']*4,audit)==1
        mark = {(s,(False,False)):Counter({0:2,1:4})}
        assert weights(s,'aa','MARKS',(mark,{}))==weights(s,'aa','LEXICAL',(mark,{}))
        template = dict(informative=[8,75],words=100,opportunities=1000,observed=20,
            loss=dict(UNIFORM=20.,MARKS=15.,LEXICAL=5.),generated={m:[20]*DRAWS for m in LAWS})
        groups = {f'G{i:02}':[template] for i in range(20)}
        assert summarize(groups,1837000,audit)['status']=='LEXICAL'
        bad = template|dict(generated=template['generated']|{'LEXICAL':[50]*DRAWS})
        result = summarize({g:[bad] for g in groups},1837000,audit)
        assert result['status']=='OPEN' and result['predictive_winner']==['LEXICAL']


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        j = (row['source_line_start']-1)//45
        words = list(row['tokens'])
        for i in range(1,len(words)):
            k = (j+i)%5
            word = ('d','q','o')[(j+2*i)%3]+('a','e','o')[(j+i//2)%3]+'l'*k
            words[i] = word+('y' if (j+i)%3==0 else 'o')
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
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
        assert len(r['views'])==2 and all(p['support'] and p['generation'] for p in r['views'].values())
        assert sum(p['words'] for p in r['views'].values())>=17676
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive table probabilities and duplicate mass','independent coefficient traversal','exact conditional sampling',
                'recurrence identity and unseen fallback','both full invented phases at manuscript scale']))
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
