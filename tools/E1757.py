"""Discriminate concentrated and distributed page anchors at matched pair rates."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import fsum, sqrt
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1756 as aligned_scope

anchor_model,bound,matched = aligned_scope.anchor_model,aligned_scope.bound,aligned_scope.matched
base,page,edits,aligned,encode = aligned_scope.base,aligned_scope.page,aligned_scope.edits,aligned_scope.aligned,aligned_scope.encode
SOURCE = aligned_scope.SOURCE
OUT = 'results/E1757'
REG = 'data/metadata/E1757_registration.json'
PROTOCOL = 'experiments/E1757_PAGE_ANCHOR_TRIPLES_PROTOCOL.md'
CODE = 'tools/E1757.py'
PAIR_MARGIN = .002
TRIPLE_MARGIN = .00025
GUARD = 1e-9
MODES = {'ONE':1,'FOUR':4}


def polynomial(values):
    n = sum(values)
    q = sum(x*x for x in values)
    c = sum(x*x*x for x in values)
    p,t = n*n-q,n*n*n-3*n*q+2*c
    assert p%2==0 and t%6==0
    return p//2,t//6


def count_lines(lines,audit):
    if audit:
        n,t = polynomial([x.total() for x in lines])
        words = set().union(*(set(x) for x in lines))
        hits = [polynomial([x[w] for x in lines]) for w in words]
        return n,sum(x[0] for x in hits),t,sum(x[1] for x in hits)
    n,h,t,u,previous,pairs = 0,0,0,0,0,0
    once,twice = Counter(),Counter()
    for row in lines:
        size = row.total()
        n += size*previous
        t += size*pairs
        h += sum(k*once[w] for w,k in row.items())
        u += sum(k*twice[w] for w,k in row.items())
        pairs += size*previous
        previous += size
        for w,k in row.items():
            twice[w] += k*once[w]
            once[w] += k
    return n,h,t,u


def moments(p,r,audit):
    v = {w:s*(1-s) for w,s in r.items()}
    p2,p3 = (fsum(z**n for z in p.values()) for n in (2,3))
    r2,r3 = (fsum(z**n for z in r.values()) for n in (2,3))
    c2 = 3*fsum(p[w]*v.get(w,0.) for w in p)
    c3 = fsum(s*(1-s)*(1-2*s) for s in r.values()) if audit else 1-3*r2+2*r3
    assert c3>=-1e-12
    return p2,1-r2,p3,c2,max(0.,c3)


def prepare(fits,stock,audit,budget):
    output = {}
    for k,f in fits.items():
        raw = bound.prepare(f,audit,budget)[0]
        roles = bound.earlier.ROLES
        cells,stats = {},{}
        for c in (0,1):
            p = {r:aligned_scope.restrict(raw[r,c],stock[k])[0] for r in roles}
            if not all(p.values()):
                return None
            cap,_,r = anchor_model.anchor(list(p.values()),audit)
            cells[str(c)] = dict(cap=cap,anchor_types=len(r))
            stats.update({(role,c):moments(d,r,audit) for role,d in p.items()})
        output[k] = cells,stats
    return output


def project(rows,stock,selected,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,l = r['page'],r['locus']
        assert identity.setdefault(p,(r['group'],r['fold']))==(r['group'],r['fold'])
        if (l,r['i']) in selected and r['word'] in stock[r['fold']]:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][r['word']] += 1
    groups = defaultdict(lambda:defaultdict(lambda:[0,0,0,0]))
    folds = {}
    for p,lines in pages.items():
        budget()
        g,f = identity[p]
        assert folds.setdefault(g,f)==f
        ks = set().union(*(set(x) for x in lines.values()))
        for k in sorted(ks):
            q = count_lines([l[k] for l in lines.values() if k in l],audit)
            if q[0]:
                for i,x in enumerate(q):
                    groups[g][k][i] += x
    return dict(groups),folds


def statistics(groups,folds,prepared):
    result = {}
    for g,values in sorted(groups.items()):
        counts = [sum(x) for x in zip(*values.values(),strict=True)]
        n,h,t,u = counts
        if not t:
            continue
        f = prepared[folds[g]][1]
        a,b = [fsum(r[0]*f[k][j] for k,r in sorted(values.items()))/n for j in (0,1)]
        c,d,e = [fsum(r[2]*f[k][j] for k,r in sorted(values.items()))/t for j in (2,3,4)]
        result[g] = dict(counts=counts,rate=[h/n,a,b,u/t,c,d,e])
    return result


def predict_triple(q,s2,k):
    return q[4]+q[5]*s2+q[6]*s2*sqrt(s2/k)


def region(q,cap,k,guard):
    pair = anchor_model.interval([q[:3]],cap*cap/k,PAIR_MARGIN+guard)
    if pair is None:
        return dict(pair=None,triple=None,status='PAIR_INADEQUATE')
    p = [predict_triple(q,s,k) for s in pair]
    margin = TRIPLE_MARGIN+guard
    status = 'TRIPLE_TOO_HIGH' if q[3]-margin>p[1] else 'TRIPLE_TOO_LOW' if q[3]+margin<p[0] else 'FEASIBLE'
    return dict(pair=pair,triple=p,status=status)


def evaluate_panels(groups,cap):
    n = len(groups)
    counts = [sum(r['counts'][i] for r in groups.values()) for i in range(4)]
    pairs,phits,triples,thits = counts
    support = n>=20 and pairs>=10000 and triples>=10000 and phits>=100 and thits>=25
    receipts = dict(groups=n,counts=counts,support=support,group_table=groups)
    if not support:
        return receipts
    sums = [fsum(x) for x in zip(*(r['rate'] for r in groups.values()),strict=True)]
    scopes = {'FULL':[x/n for x in sums]}
    scopes.update({g:[(x-y)/(n-1) for x,y in zip(sums,r['rate'],strict=True)] for g,r in groups.items()})
    trials = {}
    for mode,k in MODES.items():
        results = {}
        for label,q in scopes.items():
            narrow,nominal,wide = [region(q,cap,k,z) for z in (-GUARD,0.,GUARD)]
            results[label] = nominal | dict(stable=narrow['status']==wide['status'],observed=q[3],
                                            pair_observed=q[0])
        trials[mode] = results
    return receipts | dict(scenarios=trials)


def decide(views):
    if not all(v['support'] for v in views.values()):
        return dict(status='UNASSESSABLE',robust=[],point=[],triple_rejections=[])
    ok = all(r['stable'] for v in views.values() for s in v['scenarios'].values() for r in s.values())
    point = [k for k in MODES if all(v['scenarios'][k]['FULL']['status']=='FEASIBLE' for v in views.values())]
    robust = [k for k in MODES if all(r['status']=='FEASIBLE' for v in views.values() for r in v['scenarios'][k].values())]
    rejected = [k for k in MODES if all(v['scenarios'][k]['FULL']['status'].startswith('TRIPLE_') for v in views.values())]
    status = 'NUMERIC_BOUNDARY_UNRESOLVED'
    if ok:
        status = 'UNRESOLVED'
        if len(robust)==len(rejected)==1:
            status = robust[0]+'_ANCHOR_MODE_DISCRIMINATED'
        elif len(point)==1:
            status = point[0]+'_ANCHOR_POINT_SEPARATION'
        elif len(rejected)==2:
            status = 'BOTH_TRIPLE_INADEQUATE'
    return dict(status=status,robust=robust,point=point,triple_rejections=rejected)


def evaluate(raw,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fits,training = {},{}
    for v,rs in rows.items():
        fits[v],training[v] = {},{}
        for k in sorted({r['fold'] for r in rs}):
            train = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in rs if r['fold']==k}&{r['group'] for r in train})
            fits[v][k],training[v][str(k)] = matched.prior.fit(train,audit,budget)
    stock = {k:set.intersection(*(f[k]['stock'] for f in fits.values())) for k in next(iter(fits.values()))}
    raw_counts,views = [],{}
    for v,rs in rows.items():
        model = prepare(fits[v],stock,audit,budget)
        if model is None:
            return dict(outcome='UNASSESSABLE_COMMON_STOCK',decision=dict(status='UNASSESSABLE_COMMON_STOCK'),
                        views={},alignment=lineage,source_policy_counts=policy)
        cap = min(p['cap'] for cells,_ in model.values() for p in cells.values())
        g,f = project(rs,stock,sites[v],audit,budget)
        raw_counts.append(g)
        p = evaluate_panels(statistics(g,f,model),cap)
        views[v] = p | dict(anchor_cap=cap,training=training[v],anchors={str(k):z[0] for k,z in model.items()})
        checkpoint(dict(view=v,support=p['support'],counts=p.get('counts')))
    assert raw_counts[0]==raw_counts[1]
    result = decide(views)
    return dict(outcome=result['status'],decision=result,views=views,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    assert evaluate_panels({},.5)['counts']==[0,0,0,0]
    assert not evaluate_panels({},.5)['support']
    lines = [Counter(a=2,b=1),Counter(a=3),Counter(b=4),Counter(a=1,b=1)]
    assert count_lines(lines,False)==count_lines(lines,True)
    p = {'a':.2,'b':.3,'c':.5}
    r = {'a':.3,'b':.3,'c':.4}
    a,b,c,d,e = moments(p,r,False)
    assert max(abs(x-y) for x,y in zip((a,b,c,d,e),moments(p,r,True),strict=True))<1e-14
    s2 = .01
    for k in (1,4):
        rho = sqrt(k*s2)
        pairs,triples = [],[]
        for seeds in product(r,repeat=k):
            mass = 1.
            for w in seeds:
                mass *= r[w]
            q = {w:p[w]-rho*r[w]+rho*seeds.count(w)/k for w in p}
            assert min(q.values())>=0 and abs(fsum(q.values())-1)<1e-14
            pairs.append(mass*fsum(x*x for x in q.values()))
            triples.append(mass*fsum(x*x*x for x in q.values()))
        assert abs(fsum(pairs)-(a+b*s2))<1e-14
        assert abs(fsum(triples)-(c+d*s2+e*s2*sqrt(s2/k)))<1e-14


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
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact pair and triple counts','independent elementary-symmetric oracle','finite one- and four-anchor moment enumeration','full aligned invented audit']))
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
