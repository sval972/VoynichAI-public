"""Bound adjacent familiar-word events over a family of earlier-line laws."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1747 as earlier

matched = earlier.matched
base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
SOURCE = earlier.SOURCE
OUT = 'results/E1748'
REG = 'data/metadata/E1748_registration.json'
PROTOCOL = 'experiments/E1748_EARLIER_LINE_ADJACENCY_BOUND_PROTOCOL.md'
CODE = 'tools/E1748.py'
EVENTS = {'EDIT':.005,'EXACT':.002}


def inner(left,right):
    return fsum(p*right.get(w,0.) for w,p in left.items())


def neighbor_sum(distribution,neighbors):
    return {w:fsum(distribution.get(v,0.) for v in vs) for w,vs in neighbors.items() if vs}


def prepare(fit,audit,budget):
    stock = sorted(fit['stock'])
    graph = edits.model.edges({w:w for w in stock},audit,budget)
    neighbors = {w:[] for w in stock}
    for a,b in sorted(graph):
        neighbors[a].append(b)
        neighbors[b].append(a)
    fresh = {}
    for role in earlier.ROLES:
        for c in (0,1):
            words = fit['cells'][role][c]['words']
            dist = {w:matched.familiar.pair_probability(
                fit['base'][role],fit['clock'],w,matched.whole.typed(w,audit),audit)[c] for w in words}
            total = fsum(dist.values())
            assert total>0 and abs(total-fit['cells'][role][c]['known'][c])<1e-12
            fresh[role,c] = {w:p/total for w,p in dist.items()}
    mapped = {k:neighbor_sum(v,neighbors) for k,v in fresh.items()}
    bb = {(a,b):(inner(fresh[a],mapped[b]),inner(fresh[a],fresh[b])) for a in fresh for b in fresh}
    return fresh,mapped,bb,neighbors,dict(edges=len(graph),sha=sha256(encode(sorted(graph))).hexdigest())


def weighted_counts(words,default):
    if not words:
        return default
    n = len(words)
    return {w:k/n for w,k in sorted(Counter(words).items())}


def features(pair,a,b,fitdata,history,cache):
    fresh,mapped,bb,neighbors,_ = fitdata
    def context(k):
        if k not in cache:
            xs = history.get((*k,False),([],[]))
            assert len(xs[0])==len(xs[1])
            cache[k] = [fresh[k]]+[weighted_counts(x,fresh[k]) for x in xs],bool(xs[0])
        return cache[k]
    l,active_a = context(a)
    r,active_b = context(b)
    edit,exact = [],[]
    for i in range(3):
        for j in range(3):
            if i==j==0:
                e,x = bb[a,b]
            elif i==0:
                e,x = inner(r[j],mapped[a]),inner(r[j],fresh[a])
            elif j==0:
                e,x = inner(l[i],mapped[b]),inner(l[i],fresh[b])
            else:
                e = fsum(p*fsum(r[j].get(v,0.) for v in neighbors[w]) for w,p in l[i].items())
                x = inner(l[i],r[j])
            assert 0<=e<=1+1e-12 and 0<=x<=1+1e-12
            edit.append(e)
            exact.append(x)
    return dict(pair=pair,active=[active_a,active_b],matrices=[edit,exact])


def upper(m,t,audit):
    if t==0:
        return m[0]
    if audit:
        return max((1-x)*(1-y)*m[0]+x*(1-y)*m[i*3]+(1-x)*y*m[j]+x*y*m[i*3+j]
                   for i,x in enumerate((0,t,t)) for j,y in enumerate((0,t,t)))
    z = 1-t
    return max(m[0],z*m[0]+t*m[1],z*m[0]+t*m[2],z*m[0]+t*m[3],z*m[0]+t*m[6],
               *(z*z*m[0]+t*z*(m[i*3]+m[j])+t*t*m[i*3+j] for i in (1,2) for j in (1,2)))


def summarize(groups,index,seed,audit,budget):
    if not groups:
        return dict(support=False,pairs=0,groups=0,events=0)
    events = sum(r['observed'][index] for rs in groups.values() for r in rs)
    size = sum(map(len,groups.values()))
    values = [(g,[r['matrices'][index] for r in rs],sum(r['observed'][index] for r in rs))
              for g,rs in sorted(groups.items())]
    observed = fsum(x/len(ms) for _,ms,x in values)/len(values)
    def totals(t):
        return [(g,len(ms),fsum(upper(m,t,audit) for m in ms),x) for g,ms,x in values]
    def point(t):
        return fsum(u/n for _,n,u,_ in totals(t))/len(values)
    boot = base.reference_bootstrap if audit else base.bootstrap
    points = {}
    for t in (0.,.10,1.):
        q = totals(t)
        b = boot([dict(group=g,glyphs=n,gain_bits=x-u) for g,n,u,x in q],seed)['summary']
        points[str(t)] = dict(upper=fsum(u/n for _,n,u,_ in q)/len(q),gap=b)
    root = None
    if points['0.0']['upper']>=observed:
        root = 0.
    elif points['1.0']['upper']>=observed:
        lo,hi = 0.,1.
        for _ in range(38):
            budget()
            mid = (lo+hi)/2
            if point(mid)<observed:
                lo = mid
            else:
                hi = mid
        root = hi
    return dict(support=size>=500 and len(groups)>=20 and events>=20,pairs=size,groups=len(groups),
                events=events,observed=observed,points=points,point_minimum_cap=root)


def score(rows,fits,seed,audit,budget):
    data = {k:prepare(f,audit,budget) for k,f in fits.items()}
    past = defaultdict(lambda:defaultdict(lambda:[[],[]]))
    groups = defaultdict(list)
    ledger = []
    cursor = 0
    for slots,ranks in earlier.setup(rows):
        budget()
        line = rows[cursor:cursor+len(slots)]
        cursor += len(slots)
        f = fits[slots[0]['fold']]
        history = past[slots[0]['page']]
        cache = {}
        words = [r['word'] for r in line]
        cells = [(int(bool(r['kind'])),r['word'] not in f['stock']) for r in line]
        for j,(a,b) in enumerate(zip(cells,cells[1:])):
            if a[1] or b[1]:
                continue
            s,t = slots[j:j+2]
            assert t['i']==s['i']+1 and s['locus']==t['locus']
            r = features([s['locus'],s['i']],(s['role'],a[0]),(t['role'],b[0]),data[s['fold']],history,cache)
            u,v = words[j:j+2]
            r.update(group=s['group'],observed=[u!=v and edits.model.adjacent(u,v),u==v])
            groups[s['group']].append(r)
            ledger.append(r)
        earlier.add_line(history,slots,ranks,words,cells,audit)
    assert cursor==len(rows)
    return dict(graphs={str(k):v[-1] for k,v in data.items()},ledger=ledger,
                bounds={name:summarize(groups,i,seed+i,audit,budget) for i,name in enumerate(EVENTS)})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        fits,training = {},{}
        for k in sorted({r['fold'] for r in rows}):
            train = [r for r in rows if r['fold']!=k]
            assert not ({r['group'] for r in train}&{r['group'] for r in rows if r['fold']==k})
            fits[k],training[str(k)] = matched.prior.fit(train,audit,budget)
        z = score(rows,fits,1748000+100*i,audit,budget)
        views[v] = z | dict(training=training)
        checkpoint(dict(view=v,support={k:p['support'] for k,p in z['bounds'].items()},pairs=len(z['ledger'])))
    decisions = {}
    for event,margin in EVENTS.items():
        s = [z['bounds'][event] for z in views.values()]
        outcome = 'UNASSESSABLE'
        if all(q['support'] for q in s):
            outcome = 'UNRESOLVED'
            for t,label in (('0.1','FIXED_CAP_INADEQUATE'),('1.0','ENTIRE_FAMILY_INADEQUATE')):
                z = [q['points'][t]['gap'] for q in s]
                if all(q['mean']>margin and q['low']>1e-10 for q in z):
                    outcome = label
        decisions[event] = outcome
    return dict(outcome=decisions['EDIT'],decision=decisions,views=views,source_policy_counts=policy)


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    cycle = ('daiin','dain','dalo','dalo','delo','delo')
    for row,split,folds in matched.fixture():
        k = ((row['source_line_start']-1)//45)%len(cycle)
        words = [row['tokens'][0]]+[cycle[(i+k)%len(cycle)] for i in range(1,len(row['tokens']))]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def qualify():
    earlier.qualify()
    words = ['ab','aab','ac','bc','cd','dab','dabc']
    g = edits.model.edges({w:w for w in words})
    h = edits.model.edges({w:w for w in words},True)
    assert g==h
    assert ('aab','ab') in g and ('ab','ac') in g and ('ab','cd') not in g
    matrices = ([.12,.09,.1,.15,.24,.3,.04,.2,.1],[0.,0.,0.,0.,1.,0.,0.,0.,1.])
    for m in matrices:
        assert upper(m,0,False)==m[0] and upper(m,1,False)==max(m)
        a = [upper(m,x/20,False) for x in range(21)]
        assert a==sorted(a)
        assert all(abs(v-upper(m,x/20,True))<1e-14 for x,v in enumerate(a))
    q = [.02,.5,.2]
    assert upper([a*b for a in q for b in q],.1,False)<.01
    assert upper([a*b for a in q for b in q],1.,False)==.25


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
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(all(q['support'] for q in z['bounds'].values()) and z['graphs'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['independent edit graphs','bounded rectangle maximum and monotonicity','known count frontier','full fit, adjacency and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
