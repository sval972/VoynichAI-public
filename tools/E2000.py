"""Learn a width contrast away from held groups and test a shared-state sign."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1985 as packing
from tools import E1986 as roles

ref,base,page,encode,markers = roles.ref,roles.base,roles.page,roles.encode,roles.markers
SOURCE,VIEWS,Q = roles.SOURCE,roles.VIEWS,packing.Q
OUT = "results/E2000"
REG = "data/metadata/E2000_registration.json"
PROTOCOL = "experiments/E2000_HELD_WIDTH_CONTRAST_PROTOCOL.md"
CODE = "tools/E2000.py"
DIM = 13
UPPER = tuple((i,j) for i in range(DIM) for j in range(i,DIM))
DIRECTIONS = 10**8
EXPECTED = {"ZL_EVA":(3732,30633,100),"IT_EVA":(11104,220169,152)}


def category(width):
    return min(DIM,width)-1


def width_profiles(members,donors,fit,audit):
    widths = defaultdict(Counter)
    for x in donors:
        if x.word in fit.familiar:
            widths[x.cell[1]][len(x.word)] += 1
    result={}
    for r in sorted({x.cell[1] for x in members}):
        _,q=fit.width_laws(r,widths[r],audit)
        grouped={i:F(0) for i in range(DIM)}
        for w,n in q.items():
            grouped[category(w)] += n
        p=packing.integer_law(grouped,audit)
        result[r]=tuple(p[i] for i in range(DIM))
    return result


def add_matrix(total,left,right,sign):
    for j,(i,k) in enumerate(UPPER):
        total[j] += sign*(left[i]*right[k]+left[k]*right[i])


def center(c,law):
    n=c.total()
    return [Q*c[i]-n*p for i,p in enumerate(law)]


def moment(target,laws,audit):
    lines=defaultdict(lambda:defaultdict(Counter))
    for x in target:
        lines[x.line][x.cell[1]][category(len(x.word))]+=1
    numbers=[0]*len(UPPER)
    n=0
    if audit:
        for a,b in combinations(lines.values(),2):
            for r,s in product(a,b):
                if r!=s:
                    add_matrix(numbers,center(a[r],laws[r]),center(b[s],laws[s]),1)
                    n+=a[r].total()*b[s].total()
    else:
        pooled=defaultdict(Counter)
        for a in lines.values():
            for r,c in a.items():
                pooled[r].update(c)
        for r,s in combinations(sorted(pooled),2):
            add_matrix(numbers,center(pooled[r],laws[r]),center(pooled[s],laws[s]),1)
            n += pooled[r].total()*pooled[s].total()
            for a in lines.values():
                if r in a and s in a:
                    add_matrix(numbers,center(a[r],laws[r]),center(a[s],laws[s]),-1)
                    n -= a[r].total()*a[s].total()
    assert n==sum(v for (r,s),v in ref.hidden.role_pairs(target,audit).items() if r!=s)
    return n,numbers


def measure(book,fit,audit):
    n,slots,parts=0,0,0
    numbers=[0]*len(UPPER)
    for rows in book.values():
        sides=ref.parity.divide(rows,audit)
        parts+=len(sides)
        for i,a in enumerate(sides):
            target=[x for x in a if x.word in fit.familiar]
            laws=width_profiles(target,sides[1-i],fit,audit)
            m,vec=moment(target,laws,audit)
            slots+=len(target)
            n+=m
            numbers=[x+y for x,y in zip(numbers,vec,strict=True)]
    total=[0]*DIM
    for (i,j),z in zip(UPPER,numbers,strict=True):
        total[i]+=z
        if i!=j:
            total[j]+=z
    assert not any(total)
    return dict(cross=n,familiar=slots,pages=len(book),parts=parts,matrix=numbers)


def frames(entries,v,audit,budget,checkpoint):
    groups=defaultdict(lambda:defaultdict(list))
    fold={}
    for locus,x in sorted(entries.items()):
        g,f=x["group"],x["fold"]
        assert fold.setdefault(g,f)==f
        groups[g][x["page"]].extend(ref.half.span(locus,x["tokens"]))
    folds=sorted(set(fold.values()))
    held,cal={}, {f:{} for f in folds}
    for exclude in [(f,) for f in folds]+list(combinations(folds,2)):
        train=[x for g,b in groups.items() if fold[g] not in exclude for seq in b.values() for x in seq]
        fit=ref.hidden.WidthFit(train)
        for g,b in sorted(groups.items()):
            f=fold[g]
            if f not in exclude:
                continue
            row=measure(b,fit,audit)|dict(fold=f,excluded=list(exclude))
            if len(exclude)==1:
                held[g]=row
            else:
                other,=set(exclude)-{f}
                cal[other][g]=row
            checkpoint(dict(view=v,group=g,excluded=list(exclude),rows=len(b),stage="HELD_WIDTH_MOMENT"))
            budget()
    assert len(held)==len(groups)
    assert all(set(cal[f])=={g for g in groups if fold[g]!=f} for f in folds)
    return dict(held=held,calibration=cal)


def helmert():
    h=np.zeros((DIM,DIM-1))
    for j in range(1,DIM):
        h[:j,j-1]=1/np.sqrt(j*(j+1))
        h[j,j-1]=-j/np.sqrt(j*(j+1))
    assert np.max(np.abs(h.T@h-np.eye(DIM-1)))<1e-12
    assert np.max(np.abs(h.sum(axis=0)))<1e-12
    return h


def choose(matrix,audit):
    h=helmert()
    reduced=h.T@matrix@h
    lam,columns=np.linalg.eigh(reduced)
    gap=float(lam[1]-lam[0])
    direction=columns[:,0]
    if audit:
        shift=1+np.linalg.norm(reduced,ord=np.inf)
        _,v,r=np.linalg.svd(reduced+shift*np.eye(DIM-1))
        assert abs(v[-1]-shift-lam[0])<1e-11
        assert abs((v[-2]-v[-1])-gap)<1e-11
        if gap>1e-5:
            assert abs(abs(r[-1]@direction)-1)<1e-8
    receipt=dict(value=round(float(lam[0]),12),gap=round(gap,12),qualified=gap>1e-5)
    if not receipt["qualified"]:
        return receipt
    u=h@direction
    if u[np.argmax(np.abs(u))]<0:
        u=-u
    integer=[int(np.rint(z*DIRECTIONS)) for z in u[:-1]]
    integer.append(-sum(integer))
    assert sum(integer)==0 and any(integer)
    assert np.max(np.abs(np.array(integer)/DIRECTIONS-u))<1e-7
    return receipt|dict(direction=integer)


def fit(calibration,audit):
    use={v:[z for z in book.values() if z["cross"]] for v,book in calibration.items()}
    supports={v:dict(groups=len(seq),pairs=sum(x["cross"] for x in seq)) for v,seq in use.items()}
    if not all(z["groups"]>=15 and z["pairs"]>=5000 for z in supports.values()):
        return dict(qualified=False,support=supports)
    matrix=np.zeros((DIM,DIM))
    for i,(a,b) in enumerate(UPPER):
        v=sum(sum(F(z["matrix"][i],2*Q**2*z["cross"]) for z in seq)/len(seq) for seq in use.values())/len(use)
        matrix[a,b]=matrix[b,a]=float(v)
    assert np.max(np.abs(matrix.sum(axis=0)))<1e-12
    return choose(matrix,audit)|dict(support=supports)


def projected(row,u):
    tiles=sum(n*u[i]*u[j]*(1+(i!=j)) for n,(i,j) in zip(row["matrix"],UPPER,strict=True))
    return F(1000*tiles,2*Q**2*row["cross"]*sum(q*q for q in u))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={v:frames(entries[v],v,audit,budget,checkpoint) for v in VIEWS}
    fold_ids=sorted(next(iter(views.values()))["calibration"])
    fits={str(f):fit({v:x["calibration"][f] for v,x in views.items()},audit) for f in fold_ids}
    if not owned:
        assert len(fold_ids)==5
        assert sum(sum(z["pages"] for z in x["held"].values()) for x in views.values())==183
    for i,(v,x) in enumerate(views.items()):
        total=[sum(z[k] for z in x["held"].values()) for k in ("familiar","cross","parts")]
        if not owned:
            assert tuple(total)==EXPECTED[v]
        groups={g:z for g,z in x["held"].items() if z["cross"]}
        n=sum(z["cross"] for z in groups.values())
        x["support"]=dict(groups=len(groups),pairs=n,passes=len(groups)>=25 and n>=5000)
        if x["support"]["passes"] and all(z["qualified"] for z in fits.values()):
            values={g:projected(z,fits[str(z["fold"])]["direction"]) for g,z in groups.items()}
            x["effects"]=roles.statistic({g:[t,t] for g,t in values.items()},2000000+100*i,audit,F(1,5))
            x["projection"]={g:str(t) for g,t in values.items()}
    result=dict(views=views,fits=fits,protected_access=False,source_policy_counts=policy,quanta=Q)
    if not all("effects" in x for x in views.values()):
        return result|dict(outcome="UNASSESSABLE")
    return result|dict(outcome="COMMON_EXCLUDED" if all(x["effects"]["negative"] for x in views.values()) else "OPEN")


def qualify():
    p=tuple([Q//2,Q//2]+[0]*(DIM-2))
    rows=list(ref.half.span("owned.1",["a"]))+list(ref.half.span("owned.3",["d","aa"]))
    laws={j:p for j in range(3)}
    n_count,actual=moment(rows,laws,False)
    assert (n_count,actual)==moment(rows,laws,True)
    into=[0]*len(UPPER)
    n=0
    for a,b in combinations(rows,2):
        if a.line==b.line or a.cell[1]==b.cell[1]:
            continue
        n+=1
        x=[Q*int(category(len(a.word))==i)-p[i] for i in range(DIM)]
        y=[Q*int(category(len(b.word))==i)-p[i] for i in range(DIM)]
        for j,(i,k) in enumerate(UPPER):
            into[j]+=x[i]*y[k]+x[k]*y[i]
    assert n==n_count and into==actual
    contrast=np.array([1.0,-1.0]+[0.0]*(DIM-2))/np.sqrt(2)
    m=-np.outer(contrast,contrast)*.01
    x,y=[choose(m,k) for k in (False,True)]
    assert x==y and x["qualified"] and abs(x["value"]+.01)<1e-10
    assert x["direction"][0]==-x["direction"][1] and not any(x["direction"][2:])
    assert not choose(np.zeros((DIM,DIM)),True)["qualified"]


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ref.hidden.parity.ALPHABET)}
    for row,split,folds in ref.hidden.fixture():
        page,n=row["locus_id"].rsplit(".",1)
        physical=sum(map(ord,page))%2
        sign=(int(n)+physical)%2
        words=["add" if sign else "oddy"]
        size=len(row["tokens"])
        words += [("ada","oaay")[(i+int(n))%2] for i in range(size-2)]
        words += ["oddy" if sign else "add"]
        units=[["A"+code[c] for c in w] for w in words]
        spans=[[dict(start=j,end=j+1,code=c,rule_line=1) for j,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=600:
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
        assert result["outcome"] != "UNASSESSABLE" and all(x["qualified"] for x in result["fits"].values())
        assert all(x["support"]["passes"] for x in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['independent integer cross-role widths', 'constant-free eigen and shifted SVD check',
                'separate nested and held folds', 'complete supported planted full phases']))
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
