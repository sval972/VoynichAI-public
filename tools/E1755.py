"""Bound shared versus role-specific page anchors at fixed slot marginals."""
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
from tools import E1754 as previous

bound,matched = previous.bound,previous.matched
base,page,edits,aligned,encode = previous.base,previous.page,previous.edits,previous.aligned,previous.encode
SOURCE = previous.SOURCE
OUT = 'results/E1755'
REG = 'data/metadata/E1755_registration.json'
PROTOCOL = 'experiments/E1755_SHARED_PAGE_ANCHOR_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1755.py'
MODES = ('INDEPENDENT','ROLE_ONLY','SHARED_ONLY','MIXED')
PANELS = ('CROSS','SAME')
GUARD = 1e-9
MARGIN = .002


def anchor(marginals,audit):
    if audit:
        keys = sorted(set.union(*(set(p) for p in marginals)))
        common = {w:min(p.get(w,0.) for p in marginals) for w in keys}
    else:
        common = {w:min(p.get(w,0.) for p in marginals) for w in marginals[0]}
    beta = fsum(common.values())
    assert 0<beta<=1+1e-12
    r = {w:v/beta for w,v in common.items() if v}
    return min(1.,beta),1-fsum(v*v for v in r.values()),r


def prepare(fit,audit,budget):
    fresh = bound.prepare(fit,audit,budget)[0]
    keys = bound.earlier.ROLES
    params,probs = {},{}
    for c in (0,1):
        beta,gamma,r = anchor([fresh[k,c] for k in keys],audit)
        params[c] = dict(cap=beta,dispersion=gamma,anchor_types=len(r),
                         anchor_sha=sha256(encode(sorted(r))).hexdigest())
        for a,b in product(keys,repeat=2):
            if a<=b:
                probs[c,a,b] = previous.matched_probabilities(fresh[a,c],fresh[b,c],audit)[0]
    return params,probs


def score(rows,fits,audit,budget):
    ready = {k:prepare(f,audit,budget) for k,f in fits.items()}
    pages,identities = defaultdict(dict),{}
    for r in rows:
        p,l = r['page'],r['locus']
        assert identities.setdefault(p,(r['group'],r['fold']))==(r['group'],r['fold'])
        line = pages[p].setdefault(l,defaultdict(Counter))
        if r['word'] in fits[r['fold']]['stock']:
            line[r['role'],int(bool(r['kind']))][r['word']] += 1
    groups = defaultdict(lambda:defaultdict(lambda:[0,0]))
    folds = {}
    for p,lines in pages.items():
        g,k = identities[p]
        assert folds.setdefault(g,k)==k
        for c,(n,h) in previous.collision_counts(list(lines.values()),audit,budget).items():
            groups[g][c][0] += n
            groups[g][c][1] += h
    result = {panel:{} for panel in PANELS}
    for g,values in sorted(groups.items()):
        model,probs = ready[folds[g]]
        for panel in PANELS:
            rows = [(k,n,h) for k,(n,h) in sorted(values.items()) if (k[1]==k[2])==(panel=='SAME') and n]
            if not rows:
                continue
            n,h = [sum(r[j] for r in rows) for j in (1,2)]
            baseline = fsum(probs[k]*p for k,p,_ in rows)
            slope = fsum(model[k[0]]['dispersion']*p for k,p,_ in rows)
            result[panel][g] = dict(pairs=n,hits=h,observed=h/n,base=baseline/n,slope=slope/n)
    return result,{str(k):p for k,(p,_) in ready.items()}


def scenarios(groups,include_leave):
    fields = ('observed','base','slope')
    n = len(groups)
    totals = [fsum(r[k] for r in groups.values()) for k in fields]
    pts = [[x/n for x in totals]]
    if include_leave:
        pts.extend([(x-r[k])/(n-1) for k,x in zip(fields,totals,strict=True)] for r in groups.values())
    return pts


def interval(values,cap,margin):
    lo,hi = 0.,cap
    for observed,base,slope in values:
        delta = observed-base
        if slope<=1e-14:
            if abs(delta)>margin:
                return None
            continue
        lo = max(lo,(delta-margin)/slope)
        hi = min(hi,(delta+margin)/slope)
    return [lo,hi] if lo<=hi else None


def solve(x,y,mode,audit):
    if x is None or y is None:
        return None
    xl,xh = x
    yl,yh = y
    if mode=='INDEPENDENT':
        return [[0.,0.],[0.,0.]] if xl==0. and yl==0. else None
    if mode=='ROLE_ONLY':
        return [[0.,0.],y] if xl==0. else None
    lo,hi = max(xl,yl),min(xh,yh)
    if mode=='SHARED_ONLY':
        return [[lo,hi],[lo,hi]] if lo<=hi else None
    if audit:
        points = [(a,b) for a,b in product(x,y) if a<=b]
        if lo<=hi:
            points.extend(((lo,lo),(hi,hi)))
        return [[min(z),max(z)] for z in zip(*points,strict=True)] if points else None
    return [[xl,min(xh,yh)],[max(yl,xl),yh]] if xl<=yh else None


def regions(scopes,cap,audit,budget):
    results = {}
    for name,rs in scopes.items():
        budget()
        intervals = [[interval(rs[k],cap,MARGIN+g) for k in PANELS] for g in (-GUARD,0.,GUARD)]
        modes = {}
        for m in MODES:
            a = [solve(x,y,m,audit) for x,y in intervals]
            flags = [r is not None for r in a]
            assert flags==sorted(flags)
            modes[m] = dict(feasible=flags[1],stable=flags[0]==flags[2],ranges=a[1],
                anchor_rate=[sqrt(t) for t in a[1][1]] if flags[1] else None)
        results[name] = modes
    return results


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for v,recs in entries.items():
        rows = matched.whole.project(recs,audit,budget)
        fits,training = {},{}
        for k in sorted({r['fold'] for r in rows}):
            train = [r for r in rows if r['fold']!=k]
            assert not ({r['group'] for r in rows if r['fold']==k}&{r['group'] for r in train})
            fits[k],training[str(k)] = matched.prior.fit(train,audit,budget)
        stats,anchors = score(rows,fits,audit,budget)
        counts = {k:dict(pairs=sum(r['pairs'] for r in rs.values()),groups=len(rs),hits=sum(r['hits'] for r in rs.values()))
                  for k,rs in stats.items()}
        support = all(x['pairs']>=5000 and x['groups']>=20 and x['hits']>=50 for x in counts.values())
        views[v] = dict(support=support,counts=counts,group_table=stats,training=training,anchors=anchors)
        checkpoint(dict(view=v,support=support,counts=counts))
    result,answer = 'UNASSESSABLE',{}
    cap = min(z['cap'] for v in views.values() for rs in v['anchors'].values() for z in rs.values())
    if all(v['support'] for v in views.values()):
        names = list(views)
        scopes = {v:{k:scenarios(rs,False) for k,rs in d['group_table'].items()} for v,d in views.items()}
        for v,d in views.items():
            scopes[v+'_LOO'] = {k:scenarios(rs,True) for k,rs in d['group_table'].items()}
        scopes['COMMON'] = {k:[r for v in names for r in scopes[v][k]] for k in PANELS}
        scopes['COMMON_LOO'] = {k:[r for v in names for r in scopes[v+'_LOO'][k]] for k in PANELS}
        answer = regions(scopes,cap**2,audit,budget)
        if not all(r['stable'] for v in answer.values() for r in v.values()):
            result = 'NUMERIC_BOUNDARY_UNRESOLVED'
        elif answer['COMMON_LOO']['SHARED_ONLY']['feasible']:
            result = 'COMMON_SHARED_ANCHOR_ROBUST'
        elif answer['COMMON_LOO']['MIXED']['feasible']:
            result = 'COMMON_MIXED_ANCHOR_ROBUST'
        elif answer['COMMON']['MIXED']['feasible']:
            result = 'COMMON_POINT_ONLY'
        elif all(answer[k]['MIXED']['feasible'] for k in names):
            result = 'SEPARATE_VIEWS_ONLY'
        else:
            result = 'ANCHOR_FAMILY_INADEQUATE'
    return dict(outcome=result,decision=dict(anchor_capacity=result),views=views,regions=answer,
                global_anchor_cap=cap,source_policy_counts=policy)


def qualify():
    previous.qualify()
    p,q = {'a':.8,'b':.2},{'a':.3,'b':.7}
    beta,d,r = anchor([p,q],False)
    assert (beta,d,r)==anchor([p,q],True)
    w = .25
    a,b = [{k:(z-w*r.get(k,0.))/(1-w) for k,z in f.items()} for f in (p,q)]
    def shifted(row,x,y):
        return (1-w)*row[y]+w*(x==y)
    assert all(abs(fsum(r[x]*shifted(a,x,y) for x in r)-p[y])<1e-14 for y in p)
    exact = fsum(r[x]*shifted(a,x,y)*shifted(b,x,y) for x in r for y in p)
    assert abs(exact-(bound.inner(p,q)+w*w*d))<1e-14
    for audit in (False,True):
        assert solve([.01,.02],[.04,.05],'MIXED',audit)==[[.01,.02],[.04,.05]]
        assert solve([.01,.02],[.04,.05],'SHARED_ONLY',audit) is None
        assert solve([.06,.07],[.04,.05],'MIXED',audit) is None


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
        checks=['explicit marginal and collision identity','shared versus mixed feasible interval','independent feasible-vertex audit','full invented cross-line count and audit']))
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
