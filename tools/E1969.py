"""Bound word-sharing laws with independent donor-membership categories."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1967 as previous
from tools import E1963 as capacity

full,parity,half=previous.full,previous.parity,previous.half
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
SOURCE,VIEWS=previous.SOURCE,previous.VIEWS
OUT="results/E1969"
REG="data/metadata/E1969_registration.json"
PROTOCOL="experiments/E1969_DONOR_MEMBERSHIP_CAPACITY_PROTOCOL.md"
CODE="tools/E1969.py"
QUANTA=10**10
ZERO,ONE=Fraction(0),Fraction(1)
CATEGORIES=("ABSENT","PRESENT")
BOX=((0,0),(1,0),(1,1),(0,1))


def enclosing(x):
    b=QUANTA*x
    lo=b.numerator//b.denominator
    hi=-((-b.numerator)//b.denominator)
    assert lo<=b<=hi and hi-lo<=1
    return lo,hi


def part(target,donors,fit,audit):
    den,repeat,ops=full.cross_counts(target,audit)
    donor_words={r.word for r in donors}
    absent=capacity.absent_matches(target,donor_words,audit)
    assert absent<=repeat
    source=defaultdict(Counter)
    for p in donors:
        source[p.cell[:2]][p.word]+=1
    priors={}
    for x in sorted({x for pair in ops for x in pair}):
        w,_=x
        order=tuple(sorted(fit.by_width[w]))
        known=tuple(p not in donor_words for p in order)
        q=full.blend(fit.fit(x,audit)[0],source[x],source[x].total(),audit)
        p_a=sum((q[k] for k,b in zip(order,known,strict=True) if b),ZERO)
        priors[x]=capacity.pack(q,order),known,(p_a,1-p_a)
    baseline=[ZERO,ZERO]
    increase=[ZERO,ZERO]
    support=[0,0]
    for (a,b),n in sorted(ops.items()):
        x,tag,mass=priors[a]
        y,y_tag,_=priors[b]
        assert tag==y_tag
        expected=capacity.pair_moments(x,y,tag,audit)[1:]
        for j,p in enumerate(expected):
            baseline[j]+=n*p
            if a==b:
                u=mass[j]**2-p
                assert u>=0
                if u:
                    support[j]+=n
                increase[j]+=n*u
    assert sum(baseline)+sum(increase)<=den
    return dict(pair_opportunities=den,observed=[absent,repeat-absent],
                baseline=[enclosing(x) for x in baseline],
                increase=[enclosing(x) for x in increase],support=support)


def forecast_page(rows,fit,audit):
    frame=parity.divide(rows,audit)
    stock=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    shape=dict(original_slots=len(rows),original_stock_sha=stock)
    if not frame:
        return shape | dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[r for r in h if r.word in fit.familiar] for h in frame]
    parts=[]
    for i,t in enumerate(known):
        info=part(t,known[1-i],fit,audit)
        parts.append(info | dict(known_sha256=sha256(encode([(r.line,r.index) for r in t])).hexdigest(),
                      familiar=len(t),slots=len(frame[i]),line_count=len({r.line for r in frame[i]})))
    return shape | dict(status="SCORED",parts=parts)


def group_box(parts):
    total=sum(r["pair_opportunities"] for r in parts)
    if not total:
        return None
    residual=[]
    cap=[]
    rate=Fraction(1000,total)
    base=Fraction(QUANTA)
    for i in range(2):
        observed=sum(r["observed"][i] for r in parts)
        lo,hi=[sum(r["baseline"][i][j] for r in parts)/base for j in range(2)]
        residual.append(((observed-hi)*rate,(observed-lo)*rate))
        cap.append(tuple(sum(r["increase"][i][j] for r in parts)*rate/base for j in range(2)))
    return residual,cap


def group_average(groups):
    def mean(k,i,j):
        return sum(r[k][i][j] for r in groups)/len(groups)
    return [[tuple(mean(k,i,j) for j in range(2)) for i in range(2)] for k in range(2)]


def constraints(block,tight):
    res,cap=block
    lower,upper=(1,0) if tight else (0,1)
    a,b=cap
    return ((-a[upper],ZERO,1-res[0][lower]),
            (a[lower],ZERO,1+res[0][upper]),
            (-a[upper],-b[upper],1-sum(r[lower] for r in res)),
            (a[lower],b[lower],1+sum(r[upper] for r in res)))


def snap(p,c):
    return c[0]*p[0]+c[1]*p[1]-c[2]


def clipped(rules):
    vertices=[tuple(map(Fraction,p)) for p in BOX]
    for rule in rules:
        if not vertices:
            break
        kept=[]
        for p,q in zip(vertices,vertices[1:]+vertices[:1],strict=True):
            a,b=snap(p,rule),snap(q,rule)
            if a<=0:
                kept.append(p)
            if a*b<0:
                f=a/(a-b)
                kept.append(tuple(x+f*(y-x) for x,y in zip(p,q,strict=True)))
        vertices=list(dict.fromkeys(kept))
    return sorted(vertices)


def boundary_vertices(rules):
    limits=((ONE,ZERO,ONE),(-ONE,ZERO,ZERO),(ZERO,ONE,ONE),(ZERO,-ONE,ZERO))
    all_rules=(*rules,*limits)
    out=set()
    for (a,b,c),(d,e,f) in combinations(all_rules,2):
        z=a*e-b*d
        if not z:
            continue
        p=((c*e-b*f)/z,(a*f-c*d)/z)
        if all(snap(p,r)<=0 for r in all_rules):
            out.add(p)
    return sorted(out)


def diagonal(rules):
    lo,hi=ZERO,ONE
    for a,b,c in rules:
        z=a+b
        if z<0:
            lo=max(lo,c/z)
        elif z>0:
            hi=min(hi,c/z)
        elif c<0:
            return None
    return (lo,hi) if lo<=hi else None


def display(vector):
    if vector is None:
        return None
    return [dict(exact=str(x),decimal=round(float(x),10)) for x in vector]


def assess(blocks,audit):
    r={}
    for tight,name in ((False,"outward"),(True,"inward")):
        rules=[rule for b in blocks for rule in constraints(b,tight)]
        poly=boundary_vertices(rules) if audit else clipped(rules)
        shared=diagonal(rules)
        if shared is not None:
            assert poly
        r[name]=dict(split_vertices=[display(p) for p in poly],common_interval=display(shared))
    if r["inward"]["common_interval"] is not None:
        result="COMMON_FEASIBLE"
    elif r["inward"]["split_vertices"] and r["outward"]["common_interval"] is None:
        result="SPLIT_ONLY"
    elif not r["outward"]["split_vertices"]:
        result="SPLIT_EXCLUDED"
    else:
        result="OPEN"
    return r | dict(decision=result)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    cohort={}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        led={}
        for f in sorted(set(fold_of.values())):
            fitting=[r for g,book in groups.items() if fold_of[g]!=f for rows in book.values() for r in rows]
            fit=full.JointFit(fitting)
            for g,book in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                budget()
                led[g]={p:forecast_page(rows,fit,audit) for p,rows in book.items()}
                checkpoint(dict(view=view,group=g,stage="DONOR_MEMBERSHIP_CAPACITY",pages=len(book)))
        flat={g:full.all_parts(b) for g,b in led.items()}
        category={}
        for i,name in enumerate(CATEGORIES):
            pairs=[sum(p["support"][i] for p in rows) for rows in flat.values()]
            n,g=sum(pairs),sum(x>0 for x in pairs)
            category[name]=dict(pairs=n,groups=g,passes=n>=200 and g>=25)
        views[view]=dict(ledger=led,support=category)
        cohort[view]={g:q for g,parts in flat.items() if (q:=group_box(parts)) is not None}
    prefix="DONOR_MEMBERSHIP_CAPACITY_"
    result=dict(views=views,source_policy_counts=policy,count_quanta=QUANTA)
    if not all(a["passes"] for b in views.values() for a in b["support"].values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    ref={v:group_average(list(b.values())) for v,b in cohort.items()}
    original=assess(list(ref.values()),audit)
    deletes={}
    for v,b in cohort.items():
        baseline=[x for k,x in ref.items() if k!=v]
        views[v]["full"]=assess([ref[v]],audit)
        deletes[v]={}
        for g in b:
            x=group_average([c for k,c in b.items() if k!=g])
            deletes[v][g]=dict(single=assess([x],audit),joint=assess(baseline+[x],audit))
            budget()
    label=original["decision"]
    stable=all(t["joint"]["decision"]==label for r in deletes.values() for t in r.values())
    return result | dict(outcome=prefix+label,original=original,deletions=deletes,
                         same_joint_decision_after_all_deletions=stable)


def qualify():
    previous.qualify()
    f=Fraction
    exact=lambda x:(f(x),f(x))
    x=([[f(1,2),f(1,2)],exact(f(11,2))],[exact(4),exact(6)])
    a=assess([x],False)
    assert a==assess([x],True) and a["decision"]=="SPLIT_ONLY"
    y=([exact(50),exact(15)],[exact(4),exact(6)])
    assert assess([y],False)==assess([y],True)
    assert assess([y],True)["decision"]=="SPLIT_EXCLUDED"
    assert enclosing(f(1,3))==(3333333333,3333333334)
    tie=((ONE,ONE,ONE),(-ONE,-ONE,-ONE))
    assert clipped(tie)==boundary_vertices(tie)==[(ZERO,ONE),(ONE,ZERO)]


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(parity.ALPHABET)}
    pairs=(("aabaaa","aabaac"),("babaab","babaad"))
    for row,split,folds in parity.fixture():
        ordinal=int(row["locus_id"].rsplit(".",1)[1])
        a,b=pairs[ordinal%2]
        words=[a]*11+[b]
        units=[["A"+code[c] for c in w] for w in words]
        spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=360:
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
        assert result['outcome']=='DONOR_MEMBERSHIP_CAPACITY_SPLIT_EXCLUDED'
        assert all(r['support']['ABSENT']['passes'] for r in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['conditional sharing bounds and exact coefficient enclosing',
                'independent rational polygon calculations','planted full cross-line prevalence',
                'both full-size invented phases']))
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
