"""Certify maximum one-edit mass in the residual of maximal equality links."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import lcm
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1782 as role

capacity,prior = role.capacity,role.prior
base,page,edits,aligned,encode = role.base,role.page,role.edits,role.aligned,role.encode
matched,aligned_scope,bound,learned = role.matched,role.aligned_scope,role.bound,role.learned
SOURCE = role.SOURCE
OUT = 'results/E1783'
REG = 'data/metadata/E1783_registration.json'
PROTOCOL = 'experiments/E1783_MAXIMAL_EQUALITY_RESIDUAL_EDIT_PROTOCOL.md'
CODE = 'tools/E1783.py'
ROLES,GUARD = role.ROLES,role.GUARD


def residual_edit(p,q,edges,audit):
    words = sorted(p.keys()|q.keys())
    shared = {w:min(p.get(w,0),q.get(w,0)) for w in words}
    residuals = [{w:z[w]-shared[w] for w in z if z[w]>shared[w]} for z in (p,q)]
    a,b = residuals
    assert not a.keys()&b.keys()
    mass = sum(a.values())
    assert mass==sum(b.values())==1-sum(shared.values())
    if not mass:
        return F(0),dict(residual='0')
    scale = lcm(*(x.denominator for r in residuals for x in r.values()))
    weights = {w:int(x*scale) for r in residuals for w,x in r.items()}
    assert all(F(weights[w],scale)==x for r in residuals for w,x in r.items())
    graph = {(u,v) for u,v in edges if (u in a and v in b) or (u in b and v in a)}
    upper,cert = capacity.edit_transport(weights,graph,audit)
    a_ids,b_ids = [{edits.word_hash(w):weights[w] for w in r} for r in residuals]
    assert not a_ids.keys()&b_ids.keys()
    forward,reverse = [],[]
    for u,v,x in cert['flow']:
        if u in a_ids:
            assert v in b_ids
            forward.append((u,v,x))
        else:
            assert u in b_ids and v in a_ids
            reverse.append((u,v,x))
    n = sum(z[2] for z in forward)
    assert n==sum(z[2] for z in reverse) and F(n,scale)==upper*mass
    used_a,used_b = Counter(),Counter()
    for u,v,x in forward:
        used_a[u] += x
        used_b[v] += x
    left,right = [{w:x-used[w] for w,x in c.items()} for c,used in ((a_ids,used_a),(b_ids,used_b))]
    assert all(min(c.values())>=0 for c in (left,right))
    assert sum(left.values())==sum(right.values())==mass*scale-n
    for u,v in graph:
        x,y = (u,v) if u in a else (v,u)
        assert not (left[edits.word_hash(x)] and right[edits.word_hash(y)])
    receipt = dict(residual=str(mass),scale=scale,directional_flow=forward,unused_source=left,unused_target=right,
                   transport=cert,maximum=str(F(n,scale)))
    return F(n,scale),receipt


def panel(groups,audit,guard,witness):
    n = len(groups)
    observed = [F(0),F(0)]
    baseline = [F(0),F(0)]
    construct,outer = {},{}
    for rows in groups:
        den = sum(r[0][0] for r in rows.values())*n
        for key,((pairs,h,e,m),(p0,e0,p1,e1,e2)) in rows.items():
            observed[0] += F(h,den)
            observed[1] += F(e,den)
            baseline[0] += p0*F(pairs,den)
            baseline[1] += e0*F(pairs,den)
            w = F(m,den)
            x = w*(p1-p0)
            assert key not in construct and x>=0 and 0<=e1<=e2<=1-p1
            construct[key] = [(F(0),F(0),'EMPTY'),(x,w*(e1-e0),'INDEPENDENT_RESIDUAL'),
                              (x,w*(e2-e0),'MAX_EDIT_RESIDUAL')]
            outer[key] = [(F(0),F(0),'EMPTY'),(x,-w*e0,'ZERO_EDIT_RESIDUAL'),
                          (x,w*(e2-e0),'MAX_EDIT_RESIDUAL')]
    a = capacity.band(construct,observed,baseline,audit,guard,witness)
    b = capacity.band(outer,observed,baseline,audit,guard,False)
    if 'edit_range' in a:
        lo,hi = map(F,a['edit_range'])
        q,r = map(F,b['edit_range'])
        assert q<=lo<=hi==r
    return dict(constructive=a,outer=b,observed=list(map(str,observed)),baseline=list(map(str,baseline)))


def summarize(groups,audit,budget):
    n,h,e = [sum(r[0][i] for rows in groups.values() for r in rows.values()) for i in range(3)]
    support = len(groups)>=20 and n>=10000 and h>=100 and e>=100
    panels = {}
    if support:
        for omit in (None,*groups):
            budget()
            rows = [r for g,r in groups.items() if g!=omit]
            a,b,c = [panel(rows,audit,guard,omit is None and not guard) for guard in (-GUARD,F(0),GUARD)]
            keys = [tuple(z[k]['status'] for k in ('constructive','outer')) for z in (a,b,c)]
            panels[omit or 'FULL'] = b | dict(stable=keys[0]==keys[1]==keys[2])
    return dict(support=support,groups=len(groups),counts=[n,h,e],panels=panels)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    data,training = {v:{} for v in rows},{}
    certs = {v:{} for v in rows}
    for k in fold_numbers:
        fits = {}
        for v,rs in rows.items():
            fitting = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in fitting}&{r['group'] for r in rs if r['fold']==k})
            fits[v],_ = matched.prior.fit(fitting,audit,budget)
        stock = set.intersection(*(q['stock'] for q in fits.values()))
        edges = edits.model.edges({w:w for w in stock},audit,budget)
        adjacency = prior.neighbors(edges)
        training[str(k)] = dict(stock=len(stock),edges=len(edges),graph_sha=sha256(encode(sorted(edges))).hexdigest())
        for v,rs in rows.items():
            p = {c:role.marginal(q) for c,q in learned.marginal(fits[v],stock,audit).items()}
            statistics,certs[v][str(k)] = {},{}
            for c in (0,1):
                for a,b in combinations(ROLES,2):
                    budget()
                    u,q = p[a,c],p[b,c]
                    x = role.law_stats(u,q,edges,adjacency,audit)
                    y,r = residual_edit(u,q,edges,audit)
                    assert x[3]<=y<=1-x[2]
                    key = c,a,b
                    statistics[key] = (*x,y)
                    certs[v][str(k)][str(key)] = r
            groups = role.project([r for r in rs if r['fold']==k],sites[v],stock,statistics,adjacency,audit,budget)
            assert not data[v].keys()&groups.keys()
            data[v].update(groups)
        checkpoint(dict(fold=k,role_pair_certificates=12))
    observed = [{g:{k:r[0] for k,r in rows.items()} for g,rows in groups.items()} for groups in data.values()]
    assert observed[0]==observed[1]
    views = {v:summarize(z,audit,budget) | dict(ledger=dict(transport=certs[v],
                 cells={g:[[list(k),list(q),list(map(str,m))] for k,(q,m) in rs.items()] for g,rs in z.items()}))
             for v,z in data.items()}
    result = 'UNASSESSABLE'
    if all(z['support'] for z in views.values()):
        panels = [p for z in views.values() for p in z['panels'].values()]
        result = 'UNRESOLVED'
        if all(p['stable'] for p in panels):
            if all(p['constructive']['status']=='OPEN' for p in panels):
                result = 'RESIDUAL_EDIT_CONSTRUCTIBLE'
            elif all(p['outer']['status']=='EXCESS' for p in panels):
                result = 'ROBUST_MAXIMAL_EQUALITY_EDIT_EXCESS'
    return dict(outcome=result,decision=dict(status=result),views=views,training=training,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    role.qualify()
    p = {'aa':F(2,5),'ba':F(2,5),'ab':F(1,10),'bb':F(1,10)}
    q = {'aa':F(1,10),'ba':F(1,10),'ab':F(2,5),'bb':F(2,5)}
    edges = {('aa','ab'),('ba','bb')}
    a,b = [residual_edit(p,q,edges,audit) for audit in (False,True)]
    assert a==b and a[0]==F(3,5)
    assert residual_edit(p,p,edges,True)[0]==0
    assert residual_edit(p,q,set(),True)[0]==0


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
    assert all(v['support'] and v['panels'] for v in r['views'].values())
    assert len(r['training'])==5
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['maximum residual transport and min-cut certificate','both directional maxima and unused residual products','signed exact hull and role-pair geometry','full invented residual edit audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
