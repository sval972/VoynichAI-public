"""Evaluate exact aligned pair and triple recurrence under finite half exchanges."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, factorial, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1941 as previous

bridge,half = previous.bridge,previous.half
base,page,encode = previous.base,previous.page,previous.encode
markers,partition = previous.markers,previous.partition
SOURCE = previous.SOURCE
OUT = "results/E1942"
REG = "data/metadata/E1942_registration.json"
PROTOCOL = "experiments/E1942_ALIGNED_MIDPOINT_TRIPLES_PROTOCOL.md"
CODE = "tools/E1942.py"
VIEWS,REPRESENTATIONS = previous.VIEWS,previous.REPRESENTATIONS
ORIENTATIONS,MODELS = previous.ORIENTATIONS,previous.MODELS


def role_moments(lines,sizes,audit):
    """All cross-line pairs, pair projections and triples by role multiset."""
    n=sum(sizes.values())
    ordinary,projected,triples=Counter(),Counter(),Counter()
    if audit:
        roles=sorted({r for b in lines.values() for r in b})
        totals={r:sum(b[r] for b in lines.values()) for r in roles}
        weighted={r:sum(sizes[l]*b[r] for l,b in lines.items()) for r in roles}
        shared={}
        for a,b in combinations_with_replacement(roles,2):
            div=1+(a==b)
            same=sum(z[a]*z[b] for z in lines.values())
            shared[a,b]=shared[b,a]=same
            together=sum(sizes[l]*z[a]*z[b] for l,z in lines.items())
            raw=totals[a]*totals[b]-same
            numerator=n*raw-weighted[a]*totals[b]-weighted[b]*totals[a]+2*together
            assert raw%div==numerator%div==0 and min(raw,numerator)>=0
            ordinary[a,b]=raw//div
            projected[a,b]=numerator//div
        for a,b,c in combinations_with_replacement(roles,3):
            div=prod(factorial(z) for z in Counter((a,b,c)).values())
            all_same=sum(p[a]*p[b]*p[c] for p in lines.values())
            raw=totals[a]*totals[b]*totals[c]-shared[a,b]*totals[c]-(
                shared[b,c]*totals[a])-shared[a,c]*totals[b]+2*all_same
            assert raw%div==0 and raw>=0
            triples[a,b,c]=raw//div
    else:
        seen,weighted=Counter(),Counter()
        for l,now in lines.items():
            for prior,k in ordinary.items():
                for r,m in now.items():
                    triples[tuple(sorted((*prior,r)))]+=k*m
            for a,k in now.items():
                for b,m in seen.items():
                    pair=tuple(sorted((a,b)))
                    ordinary[pair]+=k*m
                    value=k*((n-sizes[l])*m-weighted[b])
                    assert value>=0
                    projected[pair]+=value
            seen.update(now)
            weighted.update({r:k*sizes[l] for r,k in now.items()})
    return +ordinary,+projected,+triples


def transposition(lines,role=True):
    out=defaultdict(Counter)
    for x in lines:
        out[x.line][x.cell[1] if role else 0]+=1
    return out


def collisions(rows,sizes,audit):
    bins=defaultdict(list)
    for x in rows:
        bins[x.word].append(x)
    v=[0,0,0]
    for xs in bins.values():
        for i,k in enumerate(role_moments(transposition(xs,False),sizes,audit)):
            v[i]+=k.total()
    return tuple(v)


def finite(n,total,k,audit):
    if n<k:
        return Fraction()
    assert total>=n and total>=k and k>0
    if audit:
        return prod(Fraction(n-i,total-i) for i in range(k))
    return Fraction(comb(n,k),comb(total,k))


class PairingLaw:
    def __init__(self,rows,orientation,audit):
        self.audit=audit
        self.orient=orientation
        self.pool=defaultdict(Counter)
        self.label=defaultdict(Counter)
        self.labels=defaultdict(Counter)
        for x in rows:
            width,role,_=x.cell
            if width==1:
                continue
            a,b=bridge.fragments(x,orientation)
            u,v=bridge.fixed_sign(a,orientation),bridge.moving_sign(b,orientation)
            self.pool[width,role][b]+=1
            self.label[width,role,v][b]+=1
            self.labels[width,role,u][v]+=1

    def probability_with_stocks(self,populations,ambiguity):
        sets=[set(x) for x in populations]
        common=set.intersection(*sets)
        totals=[x.total() for x in populations]
        if not common or any(n<k for n,k in zip(totals,ambiguity,strict=True)):
            return Fraction()
        return sum((prod(finite(x[b],n,k,self.audit) for x,n,k in zip(
            populations,totals,ambiguity,strict=True)) for b in sorted(common)),Fraction())

    @cache
    def probabilities(self,width,edge,roles):
        use=Counter(roles)
        keys=list(use)
        counts=list(use.values())
        any_join=self.probability_with_stocks([self.pool[width,r] for r in keys],counts)
        label_pools=[self.labels[width,r,edge] for r in keys]
        n=[x.total() for x in label_pools]
        assert all(a>=b for a,b in zip(n,counts,strict=True))
        bridge_prob=Fraction()
        for label in sorted(set.intersection(*(set(x) for x in label_pools))):
            p=prod(finite(x[label],a,k,self.audit) for x,a,k in zip(label_pools,n,counts,strict=True))
            if p:
                bridge_prob+=p*self.probability_with_stocks([self.label[width,r,label] for r in keys],counts)
        assert 0<=any_join<=1 and 0<=bridge_prob<=1
        return any_join,bridge_prob


def predicted(rows,sizes,orientation,audit):
    one=[x for x in rows if x.cell[0]==1]
    fixed=collisions(one,sizes,audit)
    moments={k:[Fraction(n) for n in fixed] for k in MODELS}
    law=PairingLaw(rows,orientation,audit)
    bins=defaultdict(list)
    for x in rows:
        if x.cell[0]>1:
            a,_=bridge.fragments(x,orientation)
            bins[x.cell[0],a].append(x)
    for (width,fixed_half),xs in bins.items():
        tuples=role_moments(transposition(xs),sizes,audit)
        u=bridge.fixed_sign(fixed_half,orientation)
        for i,c in enumerate(tuples):
            for roles,n in c.items():
                for model,p in zip(MODELS,law.probabilities(width,u,roles),strict=True):
                    moments[model][i]+=n*p
    law.probabilities.cache_clear()
    return moments


def page_result(rows,audit):
    sizes=Counter(x.line for x in rows)
    n=tuple(k.total() for k in role_moments(transposition(rows,False),sizes,audit))
    o=collisions(rows,sizes,audit)
    q={r:predicted(rows,sizes,r,audit) for r in ORIENTATIONS}
    assert n[1]==3*n[2] and o[1]>=3*o[2]
    assert all(0<=x<=t for x,t in zip(o,n,strict=True))
    for a in q.values():
        for v in a.values():
            assert v[1]>=3*v[2] and all(0<=x<=t for x,t in zip(v,n,strict=True))
    return dict(opportunities=n,observed=o,
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest(),
                expected={r:{m:list(map(half.encode_fraction,v)) for m,v in a.items()} for r,a in q.items()})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    projections,views={},{}
    for v in VIEWS:
        check,frame=previous.rep_frames(entries[v],audit)
        views[v]=dict(identity=check)
        if frame is not None:
            projections[v]=frame
        checkpoint(dict(view=v,stage="TRIPLE_IDENTITY",identity=check))
    prefix="ALIGNED_MIDPOINT_"
    if len(projections)!=len(VIEWS):
        return dict(outcome=prefix+"UNASSESSABLE_IDENTITY",views=views,source_policy_counts=policy)
    for v,frame in projections.items():
        checks={}
        for rep,pages in frame.items():
            eligible={g:{p:x for p,x in ps.items() if len({r.line for r in x})>=3}
                      for g,ps in pages.items()}
            support=previous.support(eligible)
            opportunities={}
            for g,ps in eligible.items():
                budget()
                opportunities[g]=sum(role_moments(
                    transposition(rows,False),Counter(x.line for x in rows),audit)[2].total()
                    for rows in ps.values())
            n=sum(opportunities.values())
            groups=sum(x>0 for x in opportunities.values())
            checks[rep]=dict(by_orientation=support,triples=n,groups=groups,
                           passes=n>=2000 and groups>=25 and all(x["passes"] for x in support.values()))
            checkpoint(dict(view=v,representation=rep,stage="THREE_LINE_SUPPORT",details=checks[rep]))
        views[v]["support"]=checks
    if not all(z["passes"] for x in views.values() for z in x["support"].values()):
        return dict(outcome=prefix+"UNASSESSABLE_SUPPORT",views=views,source_policy_counts=policy)
    pair, tri = [],[]
    for vi,(v,frame) in enumerate(projections.items()):
        view={}
        for pi,(rep,groups) in enumerate(frame.items()):
            ledger={}
            for g,ps in groups.items():
                budget()
                ledger[g]={p:page_result(rows,audit) for p,rows in sorted(ps.items())}
                checkpoint(dict(view=v,group=g,representation=rep,stage="FINITE_TRIPLE_MOMENTS",pages=len(ps)))
            n={g:[sum(row["opportunities"][i] for row in z.values()) for i in range(3)]
               for g,z in ledger.items()}
            o={g:[sum(row["observed"][i] for row in z.values()) for i in range(3)]
               for g,z in ledger.items()}
            comparison={}
            for od,r in enumerate(ORIENTATIONS):
                value={}
                for md,k in enumerate(MODELS):
                    value[k]={}
                    for e,(i,metric,margin) in enumerate(((1,"PROJECTED_PAIR",1),(2,"TRIPLE",.05),(0,"ORDINARY_PAIR",1))):
                        actual={g:Fraction(1000*o[g][i],x[i]) for g,x in n.items() if x[i]}
                        rate={g:1000*sum(Fraction(*z["expected"][r][k][i]) for z in ledger[g].values())
                              /n[g][i] for g in actual}
                        diffs={g:float(x-rate[g]) for g,x in actual.items()}
                        s=partition.effects.effect(diffs,1942000+100*vi+20*pi+4*md+od+8*e,audit)[0]
                        limits=(s["mean"],*s["deletion"],*s["range"])
                        flags=dict(equivalent=max(map(abs,limits))<margin,
                               above=min(s["mean"],s["deletion"][0])>margin and s["range"][0]>0,
                               below=max(s["mean"],s["deletion"][1])<-margin and s["range"][1]<0)
                        value[k][metric]=s | flags | dict(
                            observed=float(sum(actual.values())/len(actual)),
                            expected=float(sum(rate.values())/len(rate)),groups=len(actual))
                        if k=="BRIDGE_COUNTS":
                            if e==0:
                                pair.append(flags["equivalent"])
                            if e==1:
                                tri.append(flags)
                comparison[r]=value
            view[rep]=dict(ledger=ledger,comparison=comparison)
        a,b=(view[r]["ledger"] for r in REPRESENTATIONS)
        assert a.keys()==b.keys()
        for g in a:
            assert a[g].keys()==b[g].keys()
            for p in a[g]:
                assert all(a[g][p][k]==b[g][p][k] for k in ("opportunities","observed"))
        views[v]["projections"]=view
    flag="OPEN"
    if all(pair):
        if all(q["equivalent"] for q in tri):
            flag="PAIR_TRIPLE_EQUIVALENT"
        elif any(all(q[k] for q in tri) for k in ("above","below")):
            flag="TRIPLE_RESIDUAL"
    return dict(outcome=prefix+flag,views=views,source_policy_counts=policy)


def direct_observed(rows):
    pairs,trips,projections=0,0,0
    for a,b in combinations(rows,2):
        pairs+=a.line!=b.line and a.word==b.word
    for a,b,c in combinations(rows,3):
        if len({a.line,b.line,c.line})==3:
            trips+=a.word==b.word==c.word
            projections+=sum(x.word==y.word for x,y in combinations((a,b,c),2))
    return pairs,projections,trips


def brute(rows,orientation,mode):
    cells=defaultdict(list)
    for i,x in enumerate(rows):
        cells[x.cell[:2]].append(i)
    original=[bridge.fragments(x,orientation) for x in rows]
    choices=[list(permutations(original[i][1] for i in indices)) for indices in cells.values()]
    obs=Counter((x.cell[:2],bridge.fixed_sign(a,orientation),bridge.moving_sign(b,orientation))
                for x,(a,b) in zip(rows,original,strict=True))
    n=0
    total=[0]*3
    for ws in product(*choices):
        fleet=[None]*len(rows)
        for perm,idx in zip(ws,cells.values(),strict=True):
            for b,i in zip(perm,idx,strict=True):
                x=rows[i]
                a=original[i][0]
                h,t=(a,b) if orientation=="HEAD_FIXED" else (b,a)
                z=(len(h+t),x.cell[1],h[-1]+t[0])
                fleet[i]=half.Slot(x.line,x.index,h,t,z)
        if mode=="BRIDGE_COUNTS":
            found=Counter((x.cell[:2],bridge.fixed_sign(a,orientation),bridge.moving_sign(b,orientation))
                          for x,(a,b) in ((x,bridge.fragments(x,orientation)) for x in fleet))
            if found!=obs:
                continue
        total=[a+b for a,b in zip(total,direct_observed(fleet),strict=True)]
        n+=1
    return [Fraction(x,n) for x in total]


def qualify():
    dataset=[("f1r.1",["aaabaa","aabaaa","aaabaa"]),("f1r.2",["aabaaa","aaabaa"]),
             ("f1r.3",["aaabaa","aabaaa","aaabaa","aaabaa"])]
    rows=[x for l,words in dataset for x in half.span(l,words)]
    a,b=[page_result(rows,m) for m in (False,True)]
    assert a==b and a["observed"]==direct_observed(rows)
    assert a["opportunities"]==(26,72,24)
    for r,z in a["expected"].items():
        for m,p in z.items():
            assert [Fraction(*v) for v in p]==brute(rows,r,m)
    assert sum(a["expected"]["HEAD_FIXED"]["STOCK"][2])>0


def fixture():
    yield from previous.fixture()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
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
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(s['passes'] for v in result['views'].values() for s in v['support'].values())
        assert all(s['triples']>2000 for v in result['views'].values() for s in v['support'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['all paired projections and exact three-line counts','small full permutation histories',
                'finite moment arithmetic across representations','both full-size invented phases']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
