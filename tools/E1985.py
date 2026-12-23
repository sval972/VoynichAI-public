"""Test a third-order centered equality implication of arbitrary isolated pairs."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1983 as prior
from tools import E1980 as bounds

base,page,encode,markers=prior.base,prior.page,prior.encode,prior.markers
ref=prior.ref
SOURCE,VIEWS=prior.SOURCE,prior.VIEWS
OUT="results/E1985"
REG="data/metadata/E1985_registration.json"
PROTOCOL="experiments/E1985_CENTERED_TRIPLE_PROTOCOL.md"
CODE="tools/E1985.py"
Q=10**12
PAIR_MARGIN=F(1,1000)
TRIPLE_MARGIN=F(1,4000)


def integer_law(prob,audit):
    assert sum(prob.values())==1
    parts={}
    for w,p in prob.items():
        if audit:
            whole,rest=divmod(p.numerator*Q,p.denominator)
            parts[w]=whole,F(rest,p.denominator)
        else:
            z=p*Q
            whole=z.numerator//z.denominator
            parts[w]=whole,z-whole
    missing=Q-sum(x[0] for x in parts.values())
    assert 0<=missing<=len(parts)
    order=sorted(parts,key=lambda w:(-parts[w][1],w))
    picked=set(order[:missing])
    result={w:n+(w in picked) for w,(n,_) in parts.items()}
    assert sum(result.values())==Q
    assert all(abs(F(result[w],Q)-p)<=F(1,Q) for w,p in prob.items())
    return result


def centers(values,counts,audit):
    n=sum(counts)
    if audit:
        first=second=third=weighted_first=projected=0
        for x,c in zip(values,counts,strict=True):
            projected+=x*((n-c)*first-weighted_first)
            third+=x*second
            second+=x*first
            first+=x
            weighted_first+=c*x
        return second,third,projected
    first=sum(values)
    squared=sum(x*x for x in values)
    cubic=sum(x*x*x for x in values)
    e2=(first*first-squared)//2
    e3=(first**3-3*first*squared+2*cubic)//6
    projecting=n*e2-sum(c*x*(first-x) for x,c in zip(values,counts,strict=True))
    return e2,e3,projecting


def anchor_terms(q):
    roles=list(q.values())
    common={w:min(x[w] for x in roles) for w in roles[0]}
    total=sum(common.values())
    if total==0:
        return 0,[[0,0],[0,0]]
    square=F(sum(v*v for v in common.values()),total**2)
    cube=F(sum(v*v*v for v in common.values()),total**3)
    a,b=1-square,1-3*square+2*cube
    assert 0<=a<=1 and 0<=b<=1 and 0<total<=Q
    return total,[list(ref.outward_unit(x)) for x in (a,b)]


def part(target,donors,fit,audit):
    roles,words=defaultdict(Counter),defaultdict(Counter)
    for row in target:
        roles[row.line][row.cell[1]]+=1
        words[row.line][row.word]+=1
    labels=sorted(words)
    stocks=[words[k] for k in labels]
    indexed=[roles[k] for k in labels]
    sizes=[x.total() for x in stocks]
    opportunities,triples,projections=centers(sizes,sizes,audit)
    assert opportunities>=0 and triples>=0 and projections==3*triples
    raw_pair=raw_triple=raw_projected=0
    for w in sorted({v for stock in stocks for v in stock}):
        counts=[s[w] for s in stocks]
        a,b,c=centers(counts,sizes,audit)
        raw_pair+=a
        raw_triple+=b
        raw_projected+=c
    assert 0<=raw_pair<=opportunities and 0<=raw_projected<=3*triples and 0<=raw_triple<=triples
    row=dict(familiar=len(target),line_count=len(labels),pair_opportunities=opportunities,
             triples=triples,raw_matches=[raw_pair,raw_projected,raw_triple],
             known_sha256=sha256(encode([(x.line,x.index) for x in target])).hexdigest())
    if not triples:
        return row|dict(status="NO_TRIPLE")
    observed_roles={r for x in indexed for r in x}
    laws=ref.local_profiles(donors,fit,observed_roles,audit)
    q={r:integer_law(pol,audit) for r,pol in sorted(laws.items())}
    total_triple=total_projected=0
    basis=sorted(fit.familiar)
    for w in basis:
        column=[word_counts[w]*Q-sum(n*q[r][w] for r,n in n_r.items())
                for word_counts,n_r in zip(stocks,indexed,strict=True)]
        _,tri,proj=centers(column,sizes,audit)
        total_triple+=tri
        total_projected+=proj
    mass,cap=anchor_terms(q)
    return row|dict(status="SCORED",projected_pair=total_projected,centered_triple=total_triple,
                    anchor_mass=mass,anchor_coefficients=cap,vocabulary=len(basis))


def page_result(rows,fit,audit):
    frame=ref.parity.divide(rows,audit)
    geometry=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    out=dict(original_slots=len(rows),original_stock_sha=geometry)
    if not frame:
        return out|dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[x for x in frame[i] if x.word in fit.familiar] for i in (0,1)]
    return out|dict(status="SCORED",parts=[part(x,known[1-i],fit,audit) for i,x in enumerate(known)])


def group_moments(parts):
    scored=[x for x in parts if x["triples"]]
    n=sum(x["triples"] for x in scored)
    if not n:
        return None
    pair=F(sum(x["projected_pair"] for x in scored),3*n*Q**2)
    triple=F(sum(x["centered_triple"] for x in scored),n*Q**3)
    coeff=[[F(sum(x["anchor_coefficients"][i][j]*x["triples"] for x in scored),n*Q)
            for j in (0,1)] for i in (0,1)]
    cap=F(min(x["anchor_mass"] for x in scored),Q)
    return dict(pair=pair,triple=triple,coeff=coeff,cap=cap)


def power_interval(target,coeff,margin,cap,tight):
    lo,hi=coeff if tight else coeff[::-1]
    lower,upper=target-margin,target+margin
    if upper<0 or (lower>0 and not lo):
        return None
    low=max(F(0),lower/lo) if lo else F(0)
    high=min(cap,upper/hi) if hi else cap
    return (low,high) if low<=high else None


def project(block,tight):
    cap=block["cap"]
    two=power_interval(block["pair"],block["coeff"][0],PAIR_MARGIN,cap**2,tight)
    three=power_interval(block["triple"],block["coeff"][1],TRIPLE_MARGIN,cap**3,tight)
    if two is None or three is None:
        return None
    lo=max(two[0]**3,three[0]**2)
    hi=min(two[1]**3,three[1]**2,cap**6)
    return (lo,hi) if lo<=hi else None


def packed_summary(outer,inner):
    def show(x):
        if x is None:
            return None
        return [dict(rho6=str(t),rho=round(float(t)**(1/6),10)) for t in x]
    if inner is not None:
        assert outer is not None and outer[0]<=inner[0]<=inner[1]<=outer[1]
    return dict(outward=show(outer), inward=show(inner),
                status="EXCLUDED" if outer is None else "CONSTRUCTIBLE" if inner is not None else "OPEN")


def anchor_panel(groups,audit):
    n=len(groups)
    mean=lambda a:sum(a)/n
    block=dict(pair=mean([g["pair"] for g in groups]),triple=mean([g["triple"] for g in groups]),
               coeff=[[mean([g["coeff"][i][j] for g in groups]) for j in (0,1)] for i in (0,1)],
               cap=min(g["cap"] for g in groups))
    outer,inner=[project(block,tight) for tight in (False,True)]
    if audit:
        target=(block["pair"],block["triple"])
        for k,x in ((False,outer),(True,inner)):
            if x is not None:
                lo,hi=x
                for i,(q,coeff,margin,power) in enumerate(zip(target,block["coeff"],(PAIR_MARGIN,TRIPLE_MARGIN),(3,2),strict=True)):
                    lower_scale,upper_scale=coeff if k else coeff[::-1]
                    assert q+margin>=0
                    assert lo*lower_scale**power>=max(F(0),q-margin)**power
                    assert hi*upper_scale**power<=(q+margin)**power
                assert 0<=lo<=hi<=block["cap"]**6
    return outer,inner


def overlap(panels):
    out=[]
    for subset in zip(*panels,strict=True):
        if any(x is None for x in subset):
            out.append(None)
        else:
            l=max(x[0] for x in subset)
            h=min(x[1] for x in subset)
            out.append((l,h) if l<=h else None)
    return packed_summary(*out)


def tally(ledger,v,owned):
    by_group={g:ref.full.all_parts(book) for g,book in ledger.items()}
    rows=[p for ps in by_group.values() for p in ps]
    counts=dict(parts=len(rows),familiar=sum(x["familiar"] for x in rows),
                pairs=sum(x["pair_opportunities"] for x in rows),
                triples=sum(x["triples"] for x in rows),raw=[sum(x["raw_matches"][i] for x in rows) for i in range(3)])
    if not owned:
        n,p,e,_=prior.EXPECTED[v]
        assert [counts["familiar"],counts["pairs"],counts["raw"][0]]==[n,p,e[0]]
    values={g:x for g,p in by_group.items() if (x:=group_moments(p)) is not None}
    support=dict(triples=counts["triples"],groups=len(values),passes=counts["triples"]>=2000 and len(values)>=25)
    maximum=max((p.get("vocabulary",0) for p in rows),default=0)
    return counts,values,support,maximum


def score_effect(values,seed,audit,key):
    mean=bounds.prior.inference.interval({g:float(v[key]) for g,v in values.items()},seed,audit,
        float(TRIPLE_MARGIN if key=="triple" else PAIR_MARGIN))
    mean.pop("passes")
    return mean


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,samples,estimates={},{},{}
    for idx,v in enumerate(VIEWS):
        groups=defaultdict(lambda:defaultdict(list))
        fv={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert fv.setdefault(g,f)==f
            groups[g][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        ledger={}
        for f in sorted(set(fv.values())):
            fit=ref.hidden.WidthFit([r for g,b in groups.items() if fv[g]!=f for x in b.values() for r in x])
            for g,x in sorted(groups.items()):
                if fv[g]==f:
                    ledger[g]={p:page_result(seq,fit,audit) for p,seq in x.items()}
                    budget()
                    checkpoint(dict(view=v,group=g,stage="CENTERED_TRIPLE",pages=len(x)))
        counts,values,support,n=tally(ledger,v,owned)
        summary=dict(ledger=ledger,total=counts,support=support,packing_error_bound=[str(F(k*n,Q)) for k in (2,3)])
        views[v]=summary
        if support["passes"]:
            seed=1985000+100*idx
            summary["triple"]=score_effect(values,seed,audit,"triple")
            summary["pair"]=score_effect(values,seed+1,audit,"pair")
            samples[v]=values
            estimates[v]=anchor_panel(list(values.values()),audit)
            summary["anchor"]=packed_summary(*estimates[v])
    result=dict(views=views,source_policy_counts=policy,protected_access=False,quanta=Q)
    if not owned:
        assert sum(len(book) for x in views.values() for book in x["ledger"].values())==183
        assert sum(x["total"]["parts"] for x in views.values())==252
    if len(samples)!=len(VIEWS):
        return result|dict(outcome="UNASSESSABLE")
    diagnostics=[x["triple"] for x in views.values()]
    choice="OPEN"
    for key,label in (("positive","POSITIVE"),("negative","NEGATIVE"),("equivalent","EQUIVALENT")):
        if all(x[key] for x in diagnostics):
            choice=label
    deletions={}
    for v,book in samples.items():
        other=[r for k,r in estimates.items() if k!=v]
        deletions[v]={}
        for g in book:
            r=anchor_panel([p for k,p in book.items() if k!=g],audit)
            deletions[v][g]=dict(one=packed_summary(*r),shared=overlap([r,*other]))
            budget()
    return result|dict(outcome=choice,anchor=overlap(list(estimates.values())),deletions=deletions)


def qualify():
    for values in product(range(-2,3),repeat=4):
        sizes=[3,4,5,6]
        ii=range(len(values))
        projected=sum(values[i]*values[j]*(sum(sizes)-sizes[i]-sizes[j])
                      for i in ii for j in range(i+1,len(values)))
        triple=sum(values[i]*values[j]*values[k] for i in ii
                   for j in range(i+1,len(values)) for k in range(j+1,len(values)))
        assert centers(values,sizes,False)==centers(values,sizes,True)
        assert centers(values,sizes,False)[1:]==(triple,projected)
    p={w:F(1,3) for w in ("a","b","c")}
    packed={r:integer_law(p,bool(r)) for r in range(2)}
    assert packed[0]==packed[1] and sum(packed[0].values())==Q
    def third(a,b,c):
        return sum(((a==w)-p[w])*((b==w)-p[w])*((c==w)-p[w]) for w in p)
    assert sum(third(a,a,b)*p[a]*p[b] for a,b in product(p,repeat=2))==0
    rho=F(1,4)
    value=sum(p[t]*third(a,b,c)*
              ((1-rho)*p[a]+rho*(a==t))*((1-rho)*p[b]+rho*(b==t))*((1-rho)*p[c]+rho*(c==t))
              for t,a,b,c in product(p,repeat=4))
    assert value==rho**3*(1-3*sum(x*x for x in p.values())+2*sum(x**3 for x in p.values()))
    two,three=F(2,3),F(2,9)
    m=dict(pair=rho**2*two,triple=rho**3*three,coeff=[[two,two],[three,three]],cap=F(1,3))
    assert all(x[0]<=rho**6<=x[1] for x in anchor_panel([m],True))
    assert anchor_panel([m|dict(triple=-F(1,10))],True)==(None,None)


def fixture():
    yield from prior.fixture()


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
    base.write(out+'/started.json', dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path, 'xb') as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, out, audit, '0'*40, True)
        assert receipt['status'] == 'AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v["support"]["passes"] and v["total"]["triples"]>0 for v in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['isolated-pair centered null', 'exact shared-anchor moments', 'independent projected pair and triple products',
                'exact null rank and centered integer archive', 'both complete invented phases']))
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
        print('PREFLIGHT_PASS', json.dumps(dict(phase_started=False)))
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
