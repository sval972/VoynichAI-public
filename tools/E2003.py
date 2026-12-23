"""Bound a fixed width contrast over intact pairs of recorded line alternatives."""

from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2000 as contrast
from tools import E2002 as paired
from tools import E1986 as roles

ref,base,page,encode,markers=roles.ref,roles.base,roles.page,roles.encode,roles.markers
SOURCE,VIEWS,Q=contrast.SOURCE,contrast.VIEWS,contrast.Q
DIRECTIONS,PARENT=paired.DIRECTIONS,paired.PARENT
OUT="results/E2003"
REG="data/metadata/E2003_registration.json"
PROTOCOL="experiments/E2003_LINE_WIDTH_CHOICE_BOUNDS_PROTOCOL.md"
CODE="tools/E2003.py"
EXACT_CAP=16


def cross(a,b):
    return sum(a)*sum(b)-sum(x*y for x,y in zip(a,b,strict=True))


def total_rows(rows):
    return tuple(map(sum,zip(*rows,strict=True))) if rows else (0,0,0)


def score(rows):
    value=cross(total_rows(rows),total_rows(rows))-sum(cross(a,a) for a in rows)
    assert value%2==0
    return value//2


def enumerate_gray(fixed,variable):
    all_zl=fixed+[a for a,_ in variable]
    combined=list(total_rows(all_zl))
    self_sum=sum(cross(a,a) for a in all_zl)
    best=worst=score(all_zl)
    previous=0
    delta=[(tuple(b-a for a,b in zip(x,y,strict=True)),cross(y,y)-cross(x,x)) for x,y in variable]
    for i in range(1,1<<len(variable)):
        mask=i^(i>>1)
        bit=mask^previous
        d,f=delta[bit.bit_length()-1]
        direction=1 if mask&bit else -1
        for k in range(3):
            combined[k]+=direction*d[k]
        self_sum+=direction*f
        z=cross(combined,combined)-self_sum
        assert z%2==0
        v=z//2
        best=min(best,v)
        worst=max(worst,v)
        previous=mask
    return best,worst


def enumerate_prefix(fixed,variable):
    def walk(i,subtotal,energy):
        if i==len(variable):
            return energy,energy
        small,large=[],[]
        for row in variable[i]:
            updated=tuple(a+b for a,b in zip(row,subtotal,strict=True))
            v,w=walk(i+1,updated,energy+cross(subtotal,row))
            small.append(v)
            large.append(w)
        return min(small),max(large)
    return walk(0,total_rows(fixed),sum(cross(a,b) for a,b in combinations(fixed,2)))


def bounds(options,audit):
    fixed=[a for a,b in options if a==b]
    variable=[(a,b) for a,b in options if a!=b]
    exact=len(variable)<=EXACT_CAP
    if exact:
        compute=enumerate_prefix if audit else enumerate_gray
        lo,hi=compute(fixed,variable)
    else:
        edges=[[cross(a,b) for a,b in product(left,right)] for left,right in combinations(options,2)]
        lo,hi=sum(map(min,edges)),sum(map(max,edges))
    endpoints=[score([x[i] for x in options]) for i in (0,1)]
    assert lo<=min(endpoints)<=max(endpoints)<=hi
    return dict(low=lo,high=hi,pure=endpoints,exact=exact,variable=len(variable))


def records(a,b,fit_a,fit_b,audit):
    aa,bb=paired.line_book(a),paired.line_book(b)
    common=sorted(set(aa)&set(bb))
    counts=dict(zl_only=len(set(aa)-set(bb)),it_only=len(set(bb)-set(aa)),count_mismatch=0,
                slots_filtered=0,unselected_lines=0)
    result=[]
    for n in common:
        x,y=aa[n],bb[n]
        if len(x)!=len(y):
            counts["count_mismatch"]+=1
            continue
        matches=[]
        if audit:
            assert [q.cell[1] for q in x]==[q.cell[1] for q in y]
            assert [q.index for q in x]==[q.index for q in y]
        for s,t in zip(x,y,strict=True):
            assert (s.index,s.cell[1])==(t.index,t.cell[1])
            if s.word not in fit_a.familiar or t.word not in fit_b.familiar:
                counts["slots_filtered"]+=1
                continue
            matches.append([s.index,s.cell[1],len(s.word),len(t.word)])
        if matches:
            result.append([n,matches])
        else:
            counts["unselected_lines"]+=1
    return result,counts


def choice_part(rec,laws,direction,audit):
    rolesizes=[tuple(sum(s[1]==r for s in slots) for r in range(3)) for _,slots in rec]
    n=score(rolesizes)
    if audit:
        assert n==sum(sum(a[r]*b[s] for r,s in product(range(3),repeat=2) if r!=s)
                      for a,b in combinations(rolesizes,2))
    centres={v:{r:sum(p*t for p,t in zip(q,direction,strict=True))
                for r,q in law.items()} for v,law in laws.items()}
    rows={}
    for v in VIEWS:
        pool=[]
        for _,slots in rec:
            m=[[0]*3 for k in range(2)]
            for _,r,z,i in slots:
                centre=centres[v][r]
                m[0][r]+=Q*direction[contrast.category(z)]-centre
                m[1][r]+=Q*direction[contrast.category(i)]-centre
            pool.append(tuple(map(tuple,m)))
        rows[v]=bounds(pool,audit)
    variable=sum(any(x!=y for _,_,x,y in slots) for _,slots in rec)
    return dict(pairs=n,slots=sum(len(s) for _,s in rec),width_variable_lines=variable,
                readings=rec,centres=centres,bounds=rows)


def group(books,fits,direction,audit,budget):
    led={}
    for p in sorted(set().union(*(set(b) for b in books.values()))):
        frames={v:ref.parity.divide(books[v][p],audit) if p in books[v] else () for v in VIEWS}
        page_info=led[p]=dict(original={v:[int(p in books[v]),len(frames[v])] for v in VIEWS},parts=[])
        if not all(frames.values()):
            continue
        for k in (0,1):
            known={v:[x for x in frames[v][k] if x.word in fits[v].familiar] for v in VIEWS}
            q={v:contrast.width_profiles(known[v],frames[v][1-k],fits[v],audit) for v in VIEWS}
            a,b=VIEWS
            obs,disposition=records(frames[a][k],frames[b][k],fits[a],fits[b],audit)
            row=choice_part(obs,q,direction,audit)|dict(dispositions=disposition)
            page_info["parts"].append(row)
            budget()
    return led


def summarise(groups,directions,audit):
    totals={}
    for g,x in groups.items():
        parts=[r for p in x["pages"].values() for r in p["parts"] if r["pairs"]]
        n=sum(r["pairs"] for r in parts)
        if not n:
            continue
        u=directions[str(x["fold"])]
        scale=F(1000,n*Q*Q*sum(t*t for t in u))
        moments={}
        for v in VIEWS:
            raw=[p["bounds"][v] for p in parts]
            b=[str(scale*sum(r[k] for r in raw)) for k in ("low","high")]
            p=[str(scale*sum(r["pure"][j] for r in raw)) for j in (0,1)]
            moments[v]=dict(bounds=b,pure=p,relaxed=sum(not r["exact"] for r in raw))
        totals[g]=dict(pairs=n,parts=len(parts),slots=sum(p["slots"] for p in parts),
                       width_variable_lines=sum(p["width_variable_lines"] for p in parts),models=moments)
    support={k:sum(x[k] for x in totals.values()) for k in ("pairs","parts","slots","width_variable_lines")}
    support |= dict(groups=len(totals),width_variable_groups=sum(x["width_variable_lines"]>0 for x in totals.values()))
    support["passes"]=(support["pairs"]>=5000 and support["groups"]>=20 and
                        support["width_variable_lines"]>=50 and support["width_variable_groups"]>=15)
    result=dict(summary=totals,support=support)
    if not support["passes"]:
        return result|dict(outcome="UNASSESSABLE")
    evaluations={}
    for j,v in enumerate(VIEWS):
        values={}
        for g,x in totals.items():
            b=x["models"][v]
            values[g]=[*map(F,b["bounds"]),*map(F,b["pure"])]
        stats={}
        for k,label in enumerate(("LOWER","UPPER","PURE_ZL","PURE_IT")):
            stats[label]=roles.statistic({g:[t[k]]*2 for g,t in values.items()},2003000+10*j+k,audit,F(1,5))
        evaluations[v]=dict(effects=stats,common_excluded=stats["UPPER"]["negative"],
                            relaxed=sum(x["models"][v]["relaxed"] for x in totals.values()))
    count=sum(x["common_excluded"] for x in evaluations.values())
    return result|dict(outcome=("OPEN","ONE_LAW_EXCLUDES","BOTH_LAWS_EXCLUDE")[count],
                       evaluations=evaluations)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned,directions):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    sources={v:defaultdict(lambda:defaultdict(list)) for v in VIEWS}
    of={}
    for v in VIEWS:
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert of.setdefault(g,f)==f
            sources[v][g][r["page"]].extend(ref.half.span(locus,r["tokens"]))
    assert sorted(directions)==sorted(str(f) for f in set(of.values()))
    groups={}
    for f in sorted(set(of.values())):
        fits={v:ref.hidden.WidthFit([x for g,b in book.items() if of[g]!=f for a in b.values() for x in a])
              for v,book in sources.items()}
        for g in sorted(k for k,i in of.items() if i==f):
            books={v:b.get(g,{}) for v,b in sources.items()}
            groups[g]=dict(fold=f,pages=group(books,fits,directions[str(f)],audit,budget))
            checkpoint(dict(group=g,fold=f,stage="WHOLE_LINE_WIDTH_BOUNDS"))
            budget()
    if not owned:
        p=[row for g in groups.values() for row in g["pages"].values()]
        assert sum(x["original"][v][0] for x in p for v in VIEWS)==183
        assert sum(x["original"][v][1] for x in p for v in VIEWS)==252
    return summarise(groups,directions,audit)|dict(ledger=groups,quanta=Q,protected_access=False,
                                                     source_policy_counts=policy)


def qualify():
    small=[((1,2,3),(1,-3,2)),((2,2,3),(-2,1,2)),((2,-1,0),(2,-1,0)),
           ((0,3,-3),(3,2,-3)),((-1,1,4),(1,1,0))]
    real=[sum(cross(a,b) for a,b in combinations(x,2)) for x in product(*small)]
    for audit in (False,True):
        x=bounds(small,audit)
        assert x["exact"] and (x["low"],x["high"])==(min(real),max(real))
        assert x["pure"]==[real[0],real[-1]]
    many=[((1,1,0),(2,2,0))]*(EXACT_CAP+1)
    for audit in (False,True):
        z=bounds(many,audit)
        n=len(many)*(len(many)-1)//2
        assert not z["exact"] and z["low"]==2*n and z["high"]==8*n
    stress=[((-1,2,3),(1,-2,3))]*EXACT_CAP
    assert bounds(stress,True)==bounds(stress,False)


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ref.hidden.parity.ALPHABET)}
    for row,split,folds in paired.fixture():
        words=list(row["tokens"])
        i=int(row["locus_id"].rsplit(".",1)[1])
        if row["source"]=="IT" and i%3:
            words[1]="add" if len(words[1])==4 else "oddy"
        units=[["A"+code[c] for c in t] for t in words]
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
            if owned:
                directions={str(f):[0,0,1,-1]+[0]*(contrast.DIM-4) for f in range(5)}
            else:
                frozen=base.load(DIRECTIONS)
                assert frozen["source_sha256"]==PARENT
                directions=frozen["directions"]
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned,directions)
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
        assert result["outcome"] != "UNASSESSABLE" and result["support"]["passes"]

    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['explicit and independent whole-line extrema', 'large case outer containment',
                'native-size 16-alternative search', 'complete paired invented data']))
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
