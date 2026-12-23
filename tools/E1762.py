"""Compare uniform and concentrated disjoint-link laws at identical pair rates."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1761 as learned

relaxed,previous,aligned_scope = learned.relaxed,learned.previous,learned.aligned_scope
bound,matched = learned.bound,learned.matched
base,page,edits,aligned,encode = learned.base,learned.page,learned.edits,learned.aligned,learned.encode
PARAMS = 'data/metadata/E1761_closure.json'
SOURCE = learned.SOURCE | {PARAMS:'684de050bcd192548381489b29000eae07568180210085e0a9ceb7f580576f7c'}
OUT = 'results/E1762'
REG = 'data/metadata/E1762_registration.json'
PROTOCOL = 'experiments/E1762_UNIFORM_COPY_LINK_FORECAST_PROTOCOL.md'
CODE = 'tools/E1762.py'
MODES = ('IID','DENSE','BALANCED','UNIFORM')


def rounds(size):
    n = size+size%2
    slots = list(range(n))
    for _ in range(n-1):
        yield [(i,j) for i,j in zip(slots[:n//2],reversed(slots[n//2:]),strict=True)
               if i<size and j<size]
        slots = [slots[0],slots[-1],*slots[1:-1]]


def uniform_policy(rows,probs,theta,n,h,t,p2,p3,m,audit):
    total = sum(r.total() for r in rows)
    slots = total-1 if total%2==0 else total
    rate = theta*m/n
    assert rate*slots<=1+1e-12
    if audit:
        gain = fsum(learned.pair_gain(a,b,probs,rate,True) for a,b in combinations(rows,2))
    else:
        hits = {w:previous.polynomial([r[w] for r in rows])[0] for w in sorted(set().union(*(set(r) for r in rows)))}
        assert sum(hits.values())==h
        gain = (n-h)*log2(1-rate)+fsum(k*log2(1-rate+rate/probs[w]) for w,k in hits.items())
    return dict(gain=gain,third=3*m*t/n,triples=p3*t+3*rate*(p2-p3)*t)


def parameters(path,digest,owned):
    b = (ROOT/path).read_bytes()
    assert len(b)<2*1024**2 and sha256(b).hexdigest()==digest
    r = json.loads(b)
    assert r['outcome']==('OWNED' if owned else 'UNRESOLVED') and r['audit']=='PASS' and r['protected_passes']==0
    assert all(p['qualified'] for p in r['parameters'].values())
    rates = {int(k):v['theta'] for k,v in r['parameters'].items()}
    assert set(rates)==set(range(5)) and all(0<=x<=.5 for x in rates.values())
    return dict(rates=rates,reference={v:z['group_table'] for v,z in r.get('views',{}).items()})


def evaluate(raw,params,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    scores = {v:{} for v in rows}
    training = {}
    for k,theta in sorted(params['rates'].items()):
        fits,training[str(k)] = {},{}
        for v,rs in rows.items():
            target = [r for r in rs if r['fold']==k]
            train = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in target}&{r['group'] for r in train})
            fits[v],training[str(k)][v] = matched.prior.fit(train,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        exact = []
        for v,rs in rows.items():
            p = learned.marginal(fits[v],stock,audit)
            z = combine(cohort([r for r in rs if r['fold']==k],sites[v],stock,p,theta,audit,budget),True)
            exact.append({g:r['counts'] for g,r in z.items()})
            assert not set(z)&set(scores[v])
            scores[v].update(z)
        assert exact[0]==exact[1]
        checkpoint(dict(outer=k,theta=theta))
    reference = params['reference']
    if not owned:
        for v,rs in scores.items():
            assert set(rs)==set(reference[v])
            for g,r in rs.items():
                q = reference[v][g]
                assert r['counts']==q['counts']
                assert max(abs(x-y) for x,y in zip(r['score'][:3],q['score'],strict=True))<1e-10
                assert max(abs(x-y) for x,y in zip(r['pair_gap'],q['pair_gap'],strict=True))<1e-10
    views = {v:summaries(z,1762000+i,audit) for i,(v,z) in enumerate(scores.items())}
    result,joint = 'UNASSESSABLE',[]
    if all(z['support'] for z in views.values()):
        result = 'UNIFORM_ADVANTAGE' if all(t['mean']>.001 and t['low']>1e-10 for v in views.values()
            for k in ('UNIFORM-IID','UNIFORM-DENSE','UNIFORM-BALANCED') for t in [v['contrasts'][k]]) else 'UNRESOLVED'
        for m in MODES:
            x = [(v['rates'][m][k],margin) for v in views.values()
                 for k,margin in (('pair_gap',.002),('triple_gap',.00025))]
            if all(max(abs(r[j]) for j in ('mean','minimum','maximum'))<=tol for r,tol in x):
                joint.append(m)
    return dict(outcome=result,decision=dict(uniform_forecast=result,joint_rates=joint),views=views,training=training,
                reproduced_reference=not owned,alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),
                source_policy_counts=policy)


def qualify():
    learned.qualify()
    for n in (4,5,9,12):
        r = list(rounds(n))
        assert all(len({i for pair in links for i in pair})==2*len(links) for links in r)
        assert Counter(tuple(sorted(x)) for links in r for x in links)==Counter(combinations(range(n),2))
    rows = [Counter(a=2,b=1),Counter(a=1,b=4),Counter(a=1)]
    p = {'a':.4,'b':.6}
    n,h,t,_ = previous.count_lines(rows,False)
    m = relaxed.geometry([r.total() for r in rows])[0]
    z = uniform_policy(rows,p,.2,n,h,t,.52,.28,m,False)
    q = uniform_policy(rows,p,.2,n,h,t,.52,.28,m,True)
    assert max(abs(z[k]-q[k]) for k in z)<1e-14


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
                us = [learned.constructive.choose_slots(sizes,m,False,audit)[1],learned.balanced(sizes,m)]
                for used in us:
                    pairs = learned.links(used,audit)
                    gain = fsum(learned.pair_gain(rs[i],rs[j],probs,theta*k/(sizes[i]*sizes[j]),audit)
                                for (i,j),k in sorted(pairs.items()))
                    third = sum(k*(sum(sizes)-sizes[i]-sizes[j]) for (i,j),k in pairs.items())
                    stats.append(dict(gain=gain,third=third,triples=p3*t+theta*(p2-p3)*third))
                stats.append(uniform_policy(rs,probs,theta,n,h,t,p2,p3,m,audit))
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
            z['score'] = [0.,*[fsum(r['policies'][i]['gain'] for r in rows) for i in (0,1,2)]]
            z['pair_gap'] = [(h-pair_base)/n,(h-fsum(r['pair_prediction'] for r in rows))/n]
            z['triple_gap'] = [(u-triple_base)/t,*[(u-fsum(r['policies'][i]['triples'] for r in rows))/t for i in (0,1,2)]]
            z['third_opportunities'] = [sum(r['policies'][i]['third'] for r in rows) for i in (0,1,2)]
            assert z['third_opportunities'][0]<=z['third_opportunities'][1]
        result[g] = z
    return result


def summaries(groups,seed,audit):
    q = {k:sum(r['counts'][i] for r in groups.values()) for i,k in enumerate(('pairs','pair_hits','triples','triple_hits'))}
    support = len(groups)>=20 and q['pairs']>=10000 and q['pair_hits']>=100 and q['triples']>=10000 and q['triple_hits']>=25
    contrasts,rates = {},{}
    if groups:
        boot = base.reference_bootstrap if audit else base.bootstrap
        for a,b in ((3,0),(3,1),(3,2),(1,0),(2,0),(2,1)):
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


def run_once(path,digest,param,param_digest,split,folds,out,audit,freeze,owned=False):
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
            base.write(f'{out}/{phase}_source_journal.json',dict(paths={param:param_digest,path:digest}))
            consumed.append(param)
            lam = parameters(param,param_digest,owned)
            checkpoint(dict(stage='FROZEN_PARAMETERS_READ',count=len(lam['rates'])))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),lam,split,folds,audit,budget,checkpoint,owned)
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
    param = out+'/invented_parameters.json'
    base.write(param,dict(outcome='OWNED',audit='PASS',protected_passes=0,
        parameters={str(k):dict(qualified=True,theta=.15) for k in range(5)}))
    for audit in (False,True):
        receipt = run_once(path,digest,param,base.sha(param),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['constructive round-robin exact uniformity','pair score by independent enumeration','matched rates and frozen weights','full invented aligned audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not set(reg['bindings'])&set(SOURCE)
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),PARAMS,SOURCE[PARAMS],split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
