"""Score held orientation of distinct one-edit words on ordinary line links."""
from collections import Counter, defaultdict
from fractions import Fraction as F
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
from tools import E1831 as earlier, E1829 as forecast, E1824 as distance

base,encode,edges = earlier.base,earlier.encode,earlier.edges
SOURCE,MODES = earlier.SOURCE,earlier.MODES
OUT = 'results/E1832'
REG = 'data/metadata/E1832_registration.json'
PROTOCOL = 'experiments/E1832_HELD_EDIT_ORIENTATION_PROTOCOL.md'
CODE = 'tools/E1832.py'
LAWS = ('FORWARD','REVERSE','MARGINAL')
COMPARISONS = tuple((a,b) for a in LAWS for b in (*LAWS,'BLIND') if a!=b)


def orientations(a,b,early,late,degree,audit):
    x,y = early[a]+1,early[b]+1
    u,v = late[a]+1,late[b]+1
    k,l = degree[a],degree[b]
    assert min(x,y,u,v,k,l)>0
    if audit:
        observed = F(x,k),F(v,l),F(x*v)
        swapped = F(y,l),F(u,k),F(y*u)
        return tuple(p/(p+q) for p,q in zip(observed,swapped,strict=True))
    return F(x*l,x*l+y*k),F(v*k,v*k+u*l),F(x*v,x*v+y*u)


def frame(records,pages,mode):
    grouped = earlier.page_words(records,pages)
    out = []
    for p,page in sorted(pages.items()):
        words = page['words'] if mode=='EVA' else grouped[p]
        rows = {l:tuple((k[0],k[1:3],words[i]) for i,k in z) for l,z in page['lines'].items()}
        folds = {records[l]['fold'] for l in rows}
        assert len(folds)==1 and all(records[l]['group']==page['group'] for l in rows)
        out.append(dict(page=p,group=page['group'],fold=next(iter(folds)),lines=rows,
                        edges=[(a,b) for a,b,c in page['edges'] if c=='ORDINARY']))
    return out


def fit(pages,audit,budget):
    counts,stock = [defaultdict(Counter),defaultdict(Counter)],defaultdict(set)
    for p in pages:
        budget()
        for z in p['lines'].values():
            for _,width,w in z:
                stock[width].add(w)
        for link in p['edges']:
            for end,l in enumerate(link):
                for role,width,w in p['lines'][l]:
                    counts[end][role,width][w] += 1
    graphs,degree = {},{}
    for width,words in sorted(stock.items()):
        budget()
        graph = distance.edits.model.edges({w:w for w in words},audit,budget)
        neighbors = distance.units.prior.neighbors(graph)
        graphs[width] = neighbors
        degree[width] = {w:len(z) for w,z in neighbors.items()}
    return counts,stock,graphs,degree


def events(p,fitted,audit):
    counts,stock,graphs,degrees = fitted
    rows = []
    for l,r in p['edges']:
        scope = Counter()
        observed = []
        digest = sha256()
        for i,((a,w,x),(b,v,y)) in enumerate(product(p['lines'][l],p['lines'][r])):
            scope['slot_pairs'] += 1
            if w!=v:
                continue
            scope['equal_width'] += 1
            if x not in stock.get(w,()) or y not in stock.get(w,()):
                continue
            scope['known_width'] += 1
            if x==y:
                scope['exact'] += 1
            elif y in graphs[w].get(x,()):
                q = orientations(x,y,counts[0].get((a,w),Counter()),counts[1].get((b,w),Counter()),degrees[w],audit)
                observed.append(q)
                digest.update(encode([i,[str(f) for f in q]]))
                scope['one_edit'] += 1
        rows.append(dict(line_pair=[l,r],coverage=dict(scope),probability_sha=digest.hexdigest(),values=observed))
    return rows


def interval(values,seed,audit):
    n = len(values)
    t = fsum(values.values())
    mean = t/n
    leave = [(t-x)/(n-1) for x in values.values()]
    boot = base.reference_bootstrap if audit else base.bootstrap
    r = boot([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in values.items()],seed)['summary']
    return dict(mean=mean,deletion=[min(leave),max(leave)],range=[r['low'],r['high']],passes=min(mean,*leave)>.01 and r['low']>0)


def summarize(groups,seed,audit):
    coverage = Counter()
    ledgers = {}
    odds = {}
    changed = [0,0]
    for g,z in sorted(groups.items()):
        a = [q for r in z for q in r['values']]
        if a:
            odds[g] = a
            changed[0] += sum(p!=q for p,q,_ in a)
            changed[1] += sum(p!=r or q!=r for p,q,r in a)
        for r in z:
            coverage.update(r['coverage'])
        ledgers[g] = [{k:v for k,v in r.items() if k!='values'} for r in z]
    n = len(odds)
    support = n>=15 and coverage['one_edit']>=100 and min(changed)>=25
    out = dict(groups=n,groups_with_links=len(groups),support=support,status='UNASSESSABLE',
               coverage=dict(coverage),changed=changed,ledger=ledgers)
    if not support:
        return out
    means,cals = {},{}
    for g,z in odds.items():
        means[g],cals[g] = {'BLIND':0.},{}
        for a,q in zip(LAWS,zip(*z,strict=True),strict=True):
            means[g][a] = fsum(log2(x.numerator)-log2(x.denominator)+1 for x in q)/len(q)
            cals[g][a] = sum(forecast.calibration(x) for x in q)/len(q)
    contrasts = {a+'_'+b:interval({g:z[a]-z[b] for g,z in means.items()},seed+j,audit)
                 for j,(a,b) in enumerate(COMPARISONS)}
    calibration = {}
    winner = 'OPEN'
    for a in LAWS:
        rows = [z[a] for z in cals.values()]
        t = sum(rows)
        leave = [(t-x)/(n-1) for x in rows]
        ok = max(abs(t/n),*map(abs,leave))<=F(1,10)
        calibration[a] = dict(gap=float(t/n),deletion=[float(min(leave)),float(max(leave))],passes=ok)
        if ok and all(contrasts[a+'_'+b]['passes'] for b in (*LAWS,'BLIND') if a!=b):
            assert winner=='OPEN'
            winner = a
    return out|dict(status=winner,contrasts=contrasts,calibration=calibration)


def evaluate(raw,zl,it,split,folds,audit,budget,checkpoint,owned):
    records,policy = edges.convert.parse_records(raw,split,folds,audit,budget,owned)
    frames,identities = {},{}
    for v,z in zip(edges.convert.VIEWS,(zl,it),strict=True):
        assert owned or sum(r['eligible'] for r in z)==edges.links.EDGE_COUNTS[v]
        pages,identity,table = edges.prepare(records[v],z,split,budget)
        frames[v] = {m:frame(records[v],pages,m) for m in MODES}
        identities[v] = dict(lines=len(identity),edge_sha=sha256(encode(table)).hexdigest(),
                             dispositions=dict(Counter(r['disposition'] for r in table.values())))
    helds = sorted({p['fold'] for q in frames.values() for p in q['EVA']})
    groups = {v:{m:defaultdict(list) for m in MODES} for v in frames}
    receipts = {}
    for held in helds:
        budget()
        receipts[str(held)] = {}
        for v,q in frames.items():
            receipts[str(held)][v] = {}
            for m,pages in q.items():
                train = [p for p in pages if p['fold']!=held]
                test = [p for p in pages if p['fold']==held and p['edges']]
                assert not ({p['group'] for p in train}&{p['group'] for p in test})
                fitted = fit(train,audit,budget)
                for p in test:
                    budget()
                    groups[v][m][p['group']].extend(events(p,fitted,audit))
                receipts[str(held)][v][m] = dict(train_pages=len(train),test_pages=len(test),stock=sum(map(len,fitted[1].values())))
        checkpoint(dict(fold=held,views=receipts[str(held)]))
    views = {v:{m:summarize(z,1832000+18*i+9*j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(groups.items())}
    statuses = {p['status'] for q in views.values() for p in q.values()}
    out = 'UNRESOLVED_EDIT_ORIENTATION'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_EDIT_ORIENTATION'
    elif len(statuses)==1 and next(iter(statuses)) in LAWS:
        out = 'EDIT_ORIENTATION_'+next(iter(statuses))
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipts,
                source_policy_counts=policy,identities=identities)


def qualify():
    early,late = Counter(a=4),Counter(a=1,b=6)
    degree = dict(a=2,b=3)
    for audit in (False,True):
        p = orientations('a','b',early,late,degree,audit)
        assert p==(F(15,17),F(7,10),F(35,37))
        assert tuple(1-q for q in p)==orientations('b','a',early,late,degree,audit)
        for j,winner in enumerate(LAWS):
            x = [F(1,2),F(2,5),F(2,5)]
            x[j] = F(9,10)
            row = dict(coverage={'one_edit':8},values=[x]*8)
            z = {f'G{i:02}':[row] for i in range(18)}
            assert summarize(z,1832000,audit)['status']==winner
        width = (1,1)
        p = dict(edges=[('l','r')],lines={'l':[('BODY',width,'a'),('BODY',width,'x')],
            'r':[('BODY',width,'b'),('BODY',(2,2),'b')]})
        fitted = ([{},{}],{width:{'a','b'}},{width:{'a':{'b'},'b':{'a'}}},{width:{'a':1,'b':1}})
        z = events(p,fitted,audit)[0]
        assert z['coverage']==dict(slot_pairs=4,equal_width=2,known_width=1,one_edit=1)
        assert z['values']==[(F(1,2),)*3]


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,edges.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for j,(path,h) in enumerate(sources.items()):
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='DERIVED_TRAIN')))
                journal.flush()
                consumed.append(path)
                inputs.append(edges.links.read_archive(path,h,j==0))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,split,folds,audit,budget,checkpoint,owned)
        budget()
        return edges.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        inputs,split,folds = earlier.fixture()
        sources = {}
        for j,raw in enumerate(inputs):
            path = f'{out}/invented_{j}.json.gz'
            with (ROOT/path).open('xb') as f:
                f.write(gzip.compress(raw,mtime=0))
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['folds'])>1 and all(p['coverage'].get('one_edit') for q in r['views'].values() for p in q.values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['known normalized orientation odds and swaps','stock, width, and exact exclusions','all three rivals can win',
                'held folds and both full invented phases']))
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
    role = edges.frame.prior.previous
    print(json.dumps(run_once(SOURCE,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],OUT,audit,freeze)))


if __name__=='__main__':
    main()
