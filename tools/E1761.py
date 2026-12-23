"""Compare two geometry-only disjoint-link predictions at a learned copy rate."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1760 as constructive

relaxed,previous,aligned_scope = constructive.relaxed,constructive.previous,constructive.aligned_scope
bound,matched = constructive.bound,constructive.matched
base,page,edits,aligned,encode = constructive.base,constructive.page,constructive.edits,constructive.aligned,constructive.encode
SOURCE = constructive.SOURCE
OUT = 'results/E1761'
REG = 'data/metadata/E1761_registration.json'
PROTOCOL = 'experiments/E1761_NESTED_DISJOINT_COPY_FORECAST_PROTOCOL.md'
CODE = 'tools/E1761.py'
MODES = ('IID','DENSE','BALANCED')
CAP = .95


def balanced(sizes,k):
    used = [0]*len(sizes)
    remaining = 2*k
    while remaining:
        before = remaining
        for i,n in enumerate(sizes):
            if remaining and used[i]<min(n,k):
                used[i] += 1
                remaining -= 1
        assert remaining<before
    return used


def links(used,audit):
    k = sum(used)//2
    assert sum(used)==2*k and max(used)<=k
    if audit:
        ends = list(accumulate(used,initial=0))
        counts = {}
        for i,j in combinations(range(len(used)),2):
            n = min(k,ends[i+1],ends[j+1]-k)-max(0,ends[i],ends[j]-k)
            if n>0:
                counts[i,j] = n
    else:
        slots = [i for i,n in enumerate(used) for _ in range(n)]
        counts = dict(Counter(zip(slots[:k],slots[k:],strict=True)))
    assert sum(counts.values())==k and all(i<j for i,j in counts)
    return counts


def marginal(fit,stock,audit):
    result = {}
    for role in bound.earlier.ROLES:
        for c in (0,1):
            mass = {w:matched.familiar.pair_probability(fit['base'][role],fit['clock'],w,
                    matched.whole.typed(w,audit),audit)[c] for w in fit['cells'][role][c]['words'] if w in stock}
            s = fsum(mass.values())
            result[role,c] = {w:p/s for w,p in mass.items()}
    return result


def pair_gain(a,b,p,rate,audit):
    n,h = a.total()*b.total(),sum(x*b[w] for w,x in a.items())
    if audit:
        z = [a[w]*b[w]*log2(1-rate+rate/p[w]) for w in a.keys()&b.keys()]
    else:
        z = [x*b[w]*log2(1-rate+rate/p[w]) for w,x in a.items() if b[w]]
    return (n-h)*log2(1-rate)+fsum(z)


def cohort(rows,sites,stock,law,theta,audit,budget):
    pages,groups = defaultdict(dict),{}
    for r in rows:
        w,l,p,g = (r[k] for k in ('word','locus','page','group'))
        assert groups.setdefault(p,g)==g
        if (l,r['i']) in sites and w in stock:
            row = pages[p].setdefault(l,defaultdict(Counter))
            row[r['role'],int(bool(r['kind']))][w] += 1
    result = defaultdict(list)
    for p,lines in pages.items():
        budget()
        cells = set().union(*(set(x) for x in lines.values()))
        for c in sorted(cells):
            rs = [r[c] for _,r in sorted(lines.items()) if c in r]
            n,h,t,u = previous.count_lines(rs,audit)
            if not n:
                continue
            sizes = [x.total() for x in rs]
            m = relaxed.geometry(sizes)[0]
            probs = law[c]
            p2,p3 = [fsum(z**i for z in probs.values()) for i in (2,3)]
            item = dict(counts=[n,h,t,u],pair_base=p2*n,pair_capacity=m*(1-p2),triple_base=p3*t)
            if theta is not None:
                stats = []
                us = [constructive.choose_slots(sizes,m,False,audit)[1],balanced(sizes,m)]
                for used in us:
                    pairs = links(used,audit)
                    gain = fsum(pair_gain(rs[i],rs[j],probs,theta*k/(sizes[i]*sizes[j]),audit)
                                for (i,j),k in sorted(pairs.items()))
                    third = sum(k*(sum(sizes)-sizes[i]-sizes[j]) for (i,j),k in pairs.items())
                    stats.append(dict(gain=gain,third=third,triples=p3*t+theta*(p2-p3)*third))
                item['policies'] = stats
                item['pair_prediction'] = p2*n+theta*item['pair_capacity']
            result[groups[p]].append(item)
    return {g:rs for g,rs in sorted(result.items()) if any(r['counts'][2] for r in rs)}


def combine(groups,scored):
    result = {}
    for g,rows in groups.items():
        n,h,t,u = [sum(r['counts'][j] for r in rows) for j in range(4)]
        pair_base,pair_capacity,triple_base = [fsum(r[k] for r in rows) for k in ('pair_base','pair_capacity','triple_base')]
        z = dict(counts=[n,h,t,u],pair_residual=(h-pair_base)/n,pair_capacity=pair_capacity/n)
        if scored:
            z['score'] = [0.,*[fsum(r['policies'][i]['gain'] for r in rows) for i in (0,1)]]
            z['pair_gap'] = [(h-pair_base)/n,(h-fsum(r['pair_prediction'] for r in rows))/n]
            z['triple_gap'] = [(u-triple_base)/t,*[(u-fsum(r['policies'][i]['triples'] for r in rows))/t for i in (0,1)]]
            z['third_opportunities'] = [sum(r['policies'][i]['third'] for r in rows) for i in (0,1)]
            assert z['third_opportunities'][0]<=z['third_opportunities'][1]
        result[g] = z
    return result


def weights(views):
    counts = {v:[len(rs),*[sum(r['counts'][j] for r in rs.values()) for j in range(4)]] for v,rs in views.items()}
    qualified = all(q[0]>=20 and q[1]>=10000 and q[2]>=100 for q in counts.values())
    if qualified:
        a,b = [fsum(fsum(r[k] for r in rs.values())/len(rs) for rs in views.values()) for k in ('pair_residual','pair_capacity')]
        theta = min(CAP,max(0.,a/b)) if b else 0.
    else:
        theta = 0.
    return dict(qualified=qualified,theta=theta,counts=counts)


def summaries(groups,seed,audit):
    q = {k:sum(r['counts'][i] for r in groups.values()) for i,k in enumerate(('pairs','pair_hits','triples','triple_hits'))}
    support = len(groups)>=20 and q['pairs']>=10000 and q['pair_hits']>=100 and q['triples']>=10000 and q['triple_hits']>=25
    contrasts,rates = {},{}
    if groups:
        boot = base.reference_bootstrap if audit else base.bootstrap
        for a,b in ((1,0),(2,0),(1,2),(2,1)):
            x = [dict(group=g,glyphs=r['counts'][0],gain_bits=r['score'][a]-r['score'][b]) for g,r in sorted(groups.items())]
            contrasts[MODES[a]+'-'+MODES[b]] = boot(x,seed)['summary']
        for i,m in enumerate(MODES):
            rates[m] = {}
            for k,j in (('pair_gap',min(i,1)),('triple_gap',i)):
                x = [r[k][j] for r in groups.values()]
                total = fsum(x)
                leave = [(total-u)/(len(x)-1) for u in x] if len(x)>1 else x
                rates[m][k] = dict(mean=total/len(x),minimum=min(leave),maximum=max(leave))
    return dict(support=support,counts=q,groups=len(groups),contrasts=contrasts,rates=rates,group_table=groups)


def evaluate(raw,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    physical = {}
    for rs in rows.values():
        for r in rs:
            assert physical.setdefault(r['group'],r['fold'])==r['fold']
    folds = sorted(set(physical.values()))
    assert len(folds)==5
    pseudo = {f:{v:{} for v in rows} for f in folds}
    training = {}
    def models(exclusions):
        fits,receipt = {},{}
        for v,rs in rows.items():
            build = [r for r in rs if r['fold'] not in exclusions]
            assert all(physical[r['group']] not in exclusions for r in build)
            fits[v],receipt[v] = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(r['stock'] for r in fits.values()))
        probs = {v:marginal(f,stock,audit) for v,f in fits.items()}
        return probs,stock,receipt
    def collect(f,probs,stock,theta):
        result = {v:combine(cohort([r for r in rs if r['fold']==f],sites[v],stock,probs[v],theta,audit,budget),
                            theta is not None) for v,rs in rows.items()}
        a,b = [{g:r['counts'] for g,r in rs.items()} for rs in result.values()]
        assert a==b
        return result
    for a,b in combinations(folds,2):
        probs,stock,t = models((a,b))
        training[f'{a}/{b}'] = t
        for outer,cal in ((a,b),(b,a)):
            z = collect(cal,probs,stock,None)
            for v,rs in z.items():
                assert not (set(pseudo[outer][v])&set(rs))
                pseudo[outer][v].update(rs)
        checkpoint(dict(calibration_pair=[a,b]))
    params = {k:weights(r) for k,r in pseudo.items()}
    scores = {v:{} for v in rows}
    for k in folds:
        probs,stock,t = models((k,))
        training[str(k)] = t
        for v,rs in collect(k,probs,stock,params[k]['theta']).items():
            assert not (set(scores[v])&set(rs))
            scores[v].update(rs)
        checkpoint(dict(outer=k,theta=params[k]['theta']))
    views = {v:summaries(rs,1761000+i,audit) for i,(v,rs) in enumerate(scores.items())}
    result,joint = 'UNASSESSABLE',[]
    if all(z['support'] for z in views.values()) and sum(p['qualified'] for p in params.values())>=4:
        result = 'UNRESOLVED'
        for m,rival in (('DENSE','BALANCED'),('BALANCED','DENSE')):
            if all(t['mean']>.001 and t['low']>1e-10 for v in views.values()
                   for k in (m+'-IID',m+'-'+rival) for t in [v['contrasts'][k]]):
                result = m+'_ADVANTAGE'
        for m in MODES:
            x = [(v['rates'][m][k],margin) for v in views.values()
                 for k,margin in (('pair_gap',.002),('triple_gap',.00025))]
            if all(max(abs(r[j]) for j in ('mean','minimum','maximum'))<=tol for r,tol in x):
                joint.append(m)
    return dict(outcome=result,decision=dict(pair_forecast=result,joint_rates=joint),views=views,
                parameters={str(k):p for k,p in params.items()},training=training,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    constructive.qualify()
    for sizes in ([2,3,5],[1,4,5,2],[1,1,1,1,8]):
        m = relaxed.geometry(sizes)[0]
        for used in (balanced(sizes,m),constructive.choose_slots(sizes,m,False,True)[1]):
            assert links(used,False)==links(used,True)
    p = {'a':.4,'b':.6}
    a,b = Counter(a=2,b=1),Counter(a=1,b=4)
    x = pair_gain(a,b,p,.2,False)
    y = fsum(log2(.8+.2*(u==v)/p[u]) for u in a.elements() for v in b.elements())
    assert abs(x-y)<1e-14 and abs(x-pair_gain(a,b,p,.2,True))<1e-14


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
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
    assert all(z['support'] for z in r['views'].values()) and all(t['qualified'] for t in r['parameters'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact link exposure and independent interval oracle','complete pair scores by direct enumeration','matched pair rates and nested training roles','full invented aligned forecast and audit']))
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
