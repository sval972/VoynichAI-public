"""Compare opposite width parity under shared and opposing role shifts."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1986 as roles
from tools import E1995 as openings

ref,base,page,encode,markers = roles.ref,roles.base,roles.page,roles.encode,roles.markers
SOURCE,VIEWS,Q=roles.SOURCE,roles.VIEWS,ref.Q
OUT="results/E1999"
REG="data/metadata/E1999_registration.json"
PROTOCOL="experiments/E1999_CROSS_ROLE_WIDTH_PARITY_PROTOCOL.md"
CODE="tools/E1999.py"
MODELS=("BROAD","LOCAL")
MOMENTS=("INDEPENDENT","COMMON_CAP","OPPOSING_CAP")
PRIOR_COUNTS={"ZL_EVA":(3732,99015,30633),"IT_EVA":(11104,730204,220169)}


def parity_product(a,b):
    return a.total()*b.total(),a[0]*b[1]+a[1]*b[0]


def observed(target,audit):
    lines=defaultdict(lambda:defaultdict(Counter))
    for r in target:
        lines[r.line][r.cell[1]][len(r.word)%2]+=1
    if audit:
        counts=defaultdict(lambda:[0,0])
        for x,y in combinations(lines.values(),2):
            for r,s in product(x,y):
                entry=counts[tuple(sorted((r,s)))]
                a,b=parity_product(x[r],y[s])
                entry[0]+=a
                entry[1]+=b
        return {k:tuple(x) for k,x in counts.items()}
    totals=defaultdict(Counter)
    for book in lines.values():
        for r,sizes in book.items():
            totals[r].update(sizes)
    counts={}
    nothing=Counter()
    for r,s in combinations_with_replacement(sorted(totals),2):
        n,o=parity_product(totals[r],totals[s])
        for a in lines.values():
            same_line_n,same_line_o=parity_product(a.get(r,nothing),a.get(s,nothing))
            n-=same_line_n
            o-=same_line_o
        if r==s:
            assert n%2==0 and o%2==0
            n,o=n//2,o//2
        assert 0<=o<=n
        if n:
            counts[r,s]=(n,o)
    return counts


def independence(p,q):
    return p*(1-q)+q*(1-p)


def minimum_mass(laws,parity):
    return sum((min(a[w] for a in laws) for w in laws[0] if w%2==parity),F(0))


def cap_opposing(p,q):
    return 2*min(p,1-q)*min(1-p,q)


def model_terms(laws,cross,audit):
    odd={r:sum((p for w,p in a.items() if w%2),F(0)) for r,a in laws.items()}
    both=list(laws.values())
    c=2*minimum_mass(both,0)*minimum_mass(both,1) if both else F(0)
    assert 0<=c<=F(1,2)
    totals=[[0,0] for _ in MOMENTS]
    for (r,s),(n,_) in cross.items():
        p,q=odd[r],odd[s]
        o=cap_opposing(p,q)/len(cross)
        for row,term in zip(totals,(independence(p,q),c,o),strict=True):
            lo,hi=openings.bound_units(term,audit)
            row[0]+=n*lo
            row[1]+=n*hi
    return totals


def part(target,donors,fit,audit):
    members=[r for r in target if r.word in fit.familiar]
    known=[r for r in donors if r.word in fit.familiar]
    local=defaultdict(Counter)
    for r in known:
        local[r.cell[1]][len(r.word)]+=1
    arms=[{},{}]
    for r in sorted({x.cell[1] for x in members}):
        for a,q in zip(arms,fit.width_laws(r,local[r],audit),strict=True):
            assert sum(q.values())==1 and min(q.values())>0
            a[r]=q
    n=observed(members,audit)
    check=ref.hidden.role_pairs(members,audit)
    assert {k:q[0] for k,q in n.items()}==dict(check)
    cross={k:p for k,p in n.items() if k[0]!=k[1]}
    width_score=[]
    for model in arms:
        width_score.append(round(fsum(log2(model[x.cell[1]][len(x.word)]) for x in members),12))
    return dict(familiar=len(members),all_pairs=sum(v[0] for v in n.values()),
                cross_pairs=sum(x[0] for x in cross.values()),opposite=sum(x[1] for x in cross.values()),
                width_scores=width_score, expectation=[model_terms(q,cross,audit) for q in arms],
                geometry_sha256=sha256(encode([(x.line,x.index) for x in members])).hexdigest())


def group_table(parts):
    return dict(familiar=sum(r["familiar"] for r in parts),all_pairs=sum(r["all_pairs"] for r in parts),
                cross_pairs=sum(r["cross_pairs"] for r in parts),opposite=sum(r["opposite"] for r in parts),
                width_scores=[round(fsum(r["width_scores"][k] for r in parts),12) for k in range(2)],
                expectation=[[[sum(r["expectation"][k][j][i] for r in parts) for i in (0,1)]
                              for j in range(len(MOMENTS))] for k in range(2)])


def describe(book,seed,audit):
    present={g:a for g,a in book.items() if a["cross_pairs"]}
    n=sum(p["cross_pairs"] for p in present.values())
    support=dict(pairs=n,groups=len(present),passes=n>=5000 and len(present)>=25)
    if not support["passes"]:
        return dict(support=support)
    result={}
    for k,name in enumerate(MODELS):
        contrast,too_low,too_high={},{},{}
        values=[[],[],[],[]]
        for g,t in present.items():
            u=F(1000,t["cross_pairs"]*Q)
            a,c,d=t["expectation"][k]
            raw=t["opposite"]*Q
            contrast[g]=[u*(raw-a[1]),u*(raw-a[0])]
            too_low[g]=[u*(a[0]-raw-c[1]),u*(a[1]-raw-c[0])]
            too_high[g]=[u*(raw-a[1]-d[1]),u*(raw-a[0]-d[0])]
            vals=(raw,F(sum(a),2),c[1],d[1])
            for v,n0 in zip(values,vals,strict=True):
                v.append(u*n0)
        stats={label:roles.statistic(q,seed+10*k+i,audit,1) for i,(label,q) in enumerate(
            (("LIFT",contrast),("TOO_LOW_COMMON",too_low),("TOO_HIGH_OPPOSING",too_high)))}
        state=next((code for k,code in (("positive","POSITIVE"),("negative","NEGATIVE"),
            ("equivalent","EQUIVALENT")) if stats["LIFT"][k]),"OPEN")
        common_excluded=stats["LIFT"]["positive"] or stats["TOO_LOW_COMMON"]["positive"]
        opposing_excluded=stats["LIFT"]["negative"] or stats["TOO_HIGH_OPPOSING"]["positive"]
        result[name]=dict(decision=state,effects=stats,
                          exclusions=dict(common=common_excluded,opposing=opposing_excluded),
                          means={nm:float(sum(x)/len(x)) for nm,x in zip(
                              ("observed","independent","common_cap","opposing_cap"),values,strict=True)})
    score=roles.inference.interval({g:(t["width_scores"][1]-t["width_scores"][0])/t["familiar"]
            for g,t in book.items() if t["familiar"]},seed+30,audit,.02)
    score.pop("passes")
    return dict(support=support,models=result,width_score=score)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,v in enumerate(VIEWS):
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            groups[g][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        ledger={}
        for f in sorted(set(fold_of.values())):
            fit=ref.hidden.WidthFit([x for g,b in groups.items() if fold_of[g]!=f for seq in b.values() for x in seq])
            for g,b in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                pages=ledger[g]={}
                for p,seq in b.items():
                    halves=ref.parity.divide(seq,audit)
                    pages[p]=dict(parts=[part(x,halves[1-i],fit,audit) for i,x in enumerate(halves)])
                    budget()
                checkpoint(dict(view=v,group=g,stage="CROSS_ROLE_PARITY",pages=len(b)))
        flat={g:ref.full.all_parts(b) for g,b in ledger.items()}
        tables={g:group_table(x) for g,x in flat.items()}
        counts={key:sum(r[key] for r in tables.values()) for key in ("familiar","all_pairs","cross_pairs","opposite")}
        counts["parts"]=sum(len(x) for x in flat.values())
        if not owned:
            assert tuple(counts[k] for k in ("familiar","all_pairs","cross_pairs"))==PRIOR_COUNTS[v]
        views[v]=dict(ledger=ledger,by_group=tables,counts=counts)|describe(tables,1999000+100*i,audit)
    if not owned:
        assert sum(len(b) for z in views.values() for b in z["ledger"].values())==183
        assert sum(z["counts"]["parts"] for z in views.values())==252
    result=dict(views=views,source_policy_counts=policy,protected_access=False,quanta=Q)
    if not all(z["support"]["passes"] for z in views.values()):
        return result|dict(outcome="UNASSESSABLE")
    decisions={}
    for mode in MODELS:
        samples=[z["models"][mode] for z in views.values()]
        a,b=[x["decision"] for x in samples]
        decisions[mode]=dict(lift=a if a==b else "OPEN",
                            common_excluded=all(x["exclusions"]["common"] for x in samples),
                            opposing_excluded=all(x["exclusions"]["opposing"] for x in samples))
    return result|dict(outcome=decisions["LOCAL"]["lift"],decisions=decisions)


def qualify():
    p=[F(2,5),F(7,10)]
    lo=min(p)
    hi=min(1-q for q in p)
    assert (lo,hi)==(F(2,5),F(3,10))
    for sign in (1,-1):
        if sign==-1:
            lo,hi=min(p[0],1-p[1]),min(1-p[0],p[1])
        cases=[(-lo,hi/(lo+hi)),(hi,lo/(lo+hi))]
        assert sum(z*q for z,q in cases)==0
        assert all(0<=p[0]+z<=1 and 0<=p[1]+sign*z<=1 for z,q in cases)
        assert sum(z*z*q for z,q in cases)==lo*hi
        got=sum(q*independence(p[0]+z,p[1]+sign*z) for z,q in cases)-independence(*p)
        assert got==-2*sign*lo*hi
        if sign==-1:
            assert got==cap_opposing(*p)
    q0={1:F(1,10),2:F(1,5),3:F(3,10),4:F(2,5)}
    q1={1:F(3,10),2:F(1,10),3:F(1,5),4:F(2,5)}
    assert minimum_mass([q0,q1],1)==F(3,10)
    assert minimum_mass([q0,q1],0)==F(1,2)
    for audit in (False,True):
        pair=model_terms({0:q0,1:q1},{(0,1):(12,5)},audit)
        assert pair==[[6*Q,6*Q],[18*Q//5,18*Q//5],[24*Q//5,24*Q//5]]
        even={2:F(1,3),4:F(2,3)}
        assert model_terms({0:even,1:even},{(0,1):(12,0)},audit)==[[0,0]]*3
    rows=[x for i,ws in enumerate((["aaa","aa","ccc"],["aa","aaaa","aaa"],["a","aaaa"])) for x in
          ref.half.span("owned."+str(i),ws)]
    truth={}
    for a,b in combinations(rows,2):
        if a.line==b.line:
            continue
        key=tuple(sorted((a.cell[1],b.cell[1])))
        n,c=truth.get(key,(0,0))
        truth[key]=n+1,c+(len(a.word)%2!=len(b.word)%2)
    assert observed(rows,False)==observed(rows,True)==truth


def fixture():
    yield from ref.hidden.fixture()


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
        assert result["outcome"] != "UNASSESSABLE"
        assert all(x["support"]["passes"] for x in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['valid common and opposing conditional laws', 'exact bounds and signed predictions',
                'independent parity counting and supported full invented phases']))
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
