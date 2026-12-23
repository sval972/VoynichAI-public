"""Compare same- and different-role recurrence at an unknown-width local marginal."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1983 as prior
from tools import E1938 as inference

base,page,encode,markers=prior.base,prior.page,prior.encode,prior.markers
ref=prior.ref
SOURCE,VIEWS=prior.SOURCE,prior.VIEWS
OUT="results/E1986"
REG="data/metadata/E1986_registration.json"
PROTOCOL="experiments/E1986_ROLE_LIFT_PROTOCOL.md"
CODE="tools/E1986.py"
AREA=prior.AREA
EVENTS=("EXACT","SUBSTITUTION","INDEL","COMBINED")


def directed_mass(left,right,graph):
    exact=sum(n*right[w] for w,n in left.items())
    near=[sum(n*sum(right[v] for v in edges.get(w,())) for w,n in left.items()) for edges in graph.neighbors]
    return [left.total()*right.total(),exact,*near]


def role_counts(target,graph,audit):
    lines=defaultdict(lambda:defaultdict(Counter))
    for x in target:
        lines[x.line][x.cell[1]][x.word]+=1
    counts=defaultdict(lambda:[0,0,0,0])
    if audit:
        for a,b in combinations(lines.values(),2):
            for r,s in product(a,b):
                key=tuple(sorted((r,s)))
                mass=directed_mass(a[r],b[s],graph)
                for i,n in enumerate(mass):
                    counts[key][i]+=n
    else:
        total=defaultdict(Counter)
        for book in lines.values():
            for r,stock in book.items():
                total[r].update(stock)
        empty=Counter()
        for r,s in combinations_with_replacement(sorted(total),2):
            x=directed_mass(total[r],total[s],graph)
            for book in lines.values():
                sub=directed_mass(book.get(r,empty),book.get(s,empty),graph)
                x=[a-b for a,b in zip(x,sub,strict=True)]
            if r==s:
                assert all(a%2==0 for a in x)
                x=[a//2 for a in x]
            if x[0]:
                counts[r,s]=x
    assert all(0<=sum(x[1:])<=x[0] for x in counts.values())
    return dict(sorted(counts.items()))


def part(target,donors,fit,graph,audit):
    observed=role_counts(target,graph,audit)
    valid=ref.hidden.role_pairs(target,audit)
    assert {k:v[0] for k,v in observed.items()}==dict(valid)
    profiles=prior.enclosure(ref.local_profiles(donors,fit,{r for c in observed for r in c},audit)) if observed else {}
    ledger=[]
    for (r,s),(n,*matches) in observed.items():
        terms=prior.relations(profiles[r],profiles[s],graph,audit)
        ledger.append(dict(roles=[r,s],pairs=n,observed=matches,
            independent=[[x*n,y*n] for x,y in terms]))
    return dict(familiar=len(target),cells=ledger,
                known_sha256=sha256(encode([(p.line,p.index) for p in target])).hexdigest())


def page_result(rows,fit,graph,audit):
    frame=ref.parity.divide(rows,audit)
    info=dict(original_slots=len(rows),original_stock_sha=sha256(encode(
        [[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())
    if not frame:
        return info|dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[x for x in a if x.word in fit.familiar] for a in frame]
    return info|dict(status="SCORED",parts=[part(seq,known[1-i],fit,graph,audit) for i,seq in enumerate(known)])


def combined(rows):
    n=sum(x["pairs"] for x in rows)
    observed=[sum(x["observed"][i] for x in rows) for i in range(3)]
    expect=[[sum(x["independent"][i][j] for x in rows) for j in (0,1)] for i in range(3)]
    return n,observed+[sum(observed)],expect+[[sum(x[j] for x in expect) for j in (0,1)]]


def residual(rows):
    n,obs,exp=combined(rows)
    if not n:
        return None
    scale=F(1000,n)
    return [[scale*(n-F(hi,AREA)),scale*(n-F(lo,AREA))] for n,(lo,hi) in zip(obs,exp,strict=True)]


def group_result(parts):
    same=[x for p in parts for x in p["cells"] if x["roles"][0]==x["roles"][1]]
    cross=[x for p in parts for x in p["cells"] if x["roles"][0]!=x["roles"][1]]
    diff=combined(cross)
    equal=combined(same)
    contrasts=[]
    for part in parts:
        a=[x for x in part["cells"] if x["roles"][0]==x["roles"][1]]
        b=[x for x in part["cells"] if x["roles"][0]!=x["roles"][1]]
        w=min(sum(x["pairs"] for x in a),sum(x["pairs"] for x in b))
        if w:
            ra,rb=residual(a),residual(b)
            contrasts.append((w,[[x[0]-y[1],x[1]-y[0]] for x,y in zip(ra,rb,strict=True)]))
    mass=sum(w for w,_ in contrasts)
    same_minus_cross=[[sum(w*x[i][j] for w,x in contrasts)/mass for j in (0,1)] for i in range(4)] if mass else None
    return dict(cross_pairs=diff[0],same_pairs=equal[0],overlap=mass,
                cross=residual(cross),same_minus_cross=same_minus_cross,
                whole=[equal[0]+diff[0],[a+b for a,b in zip(equal[1],diff[1],strict=True)],
                       [[a+b for a,b in zip(x,y,strict=True)] for x,y in zip(equal[2],diff[2],strict=True)]])


def aggregate_extremes(values):
    n=len(values)
    pl,ph=[sum(x[i] for x in values) for i in (0,1)]
    least=min((pl-x[0])/(n-1) for x in values)
    greatest=max((ph-x[1])/(n-1) for x in values)
    return [pl/n,ph/n,least,greatest]


def statistic(values,seed,audit,margin):
    endpoints=aggregate_extremes(list(values.values()))
    midpoint={g:float((a+b)/2) for g,(a,b) in values.items()}
    ans=inference.interval(midpoint,seed,audit,float(margin))
    ans.pop("passes")
    quant=max((b-a)/2 for a,b in values.values())
    lo,hi=ans["range"]
    return ans|dict(
        positive=min(endpoints[0],endpoints[2])>margin and lo>float(quant),
        negative=max(endpoints[1],endpoints[3])<-margin and hi<-float(quant),
        equivalent=max(map(abs,endpoints))<margin and max(abs(lo),abs(hi))+float(quant)<margin,
        conservative_bounds=[str(t) for t in endpoints],packing_guard=str(quant))


def describe(ledger,v,seed,audit,owned):
    parts={g:ref.full.all_parts(b) for g,b in ledger.items()}
    groups={g:group_result(p) for g,p in parts.items()}
    total=dict(familiar=sum(p["familiar"] for x in parts.values() for p in x),
               parts=sum(map(len,parts.values())),pairs=sum(z["whole"][0] for z in groups.values()),
               observed=[sum(z["whole"][1][j] for z in groups.values()) for j in range(3)])
    if not owned:
        expected=prior.EXPECTED[v]
        assert (total["familiar"],total["pairs"],total["observed"])==expected[:3]
        eligible=[z["whole"] for z in groups.values() if z["whole"][0]]
        for j,k in enumerate(expected[3]):
            gap=sum(F(1000,n)*(o[j]-F(e[j][1],AREA)) for n,o,e in eligible)/len(eligible)
            assert abs(float(gap)-k)<.0011
    supports={}
    stats={}
    for i,(key,count,floor_count) in enumerate((("cross","cross_pairs",5000),("same_minus_cross","overlap",2000))):
        positions={g:x[key] for g,x in groups.items() if x[count]}
        support=dict(opportunities=sum(x[count] for x in groups.values()),groups=len(positions))
        support["passes"]=support["opportunities"]>=floor_count and support["groups"]>=25
        supports[key]=support
        if support["passes"]:
            stats[key]={e:statistic({g:vals[j] for g,vals in positions.items()},seed+10*i+j,audit,3 if j==3 else 1)
                        for j,e in enumerate(EVENTS)}
    return dict(ledger=ledger,total=total,support=supports,statistics=stats)


def homogeneous(views,key):
    if not all(x["support"][key]["passes"] for x in views.values()):
        return "UNASSESSABLE"
    panels=[x["statistics"][key]["COMBINED"] for x in views.values()]
    return next((label for k,label in (("positive","POSITIVE"),("negative","NEGATIVE"),("equivalent","EQUIVALENT"))
                 if all(p[k] for p in panels)),"OPEN")


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,v in enumerate(VIEWS):
        groups=defaultdict(lambda:defaultdict(list))
        fv={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert fv.setdefault(g,f)==f
            groups[g][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        ledger={}
        for f in sorted(set(fv.values())):
            fit=ref.hidden.WidthFit([r for g,b in groups.items() if fv[g]!=f for x in b.values() for r in x])
            graph=ref.Graph(fit.familiar,audit)
            for g,x in sorted(groups.items()):
                if fv[g]==f:
                    ledger[g]={p:page_result(seq,fit,graph,audit) for p,seq in x.items()}
                    budget()
                    checkpoint(dict(view=v,group=g,stage="ROLE_PAIR_LIFT",pages=len(x)))
        views[v]=describe(ledger,v,1986000+100*i,audit,owned)
    if not owned:
        assert sum(len(book) for x in views.values() for book in x["ledger"].values())==183
        assert sum(x["total"]["parts"] for x in views.values())==252
    cross=homogeneous(views,"cross")
    difference=homogeneous(views,"same_minus_cross")
    return dict(outcome="CROSS_"+cross+"_ROLE_DIFFERENCE_"+difference,
        isolated_roles_excluded=cross in ("POSITIVE","NEGATIVE"),
        common_shift_excluded=difference in ("POSITIVE","NEGATIVE"),
        source_policy_counts=policy,protected_access=False,views=views,quanta=AREA)


def qualify():
    words=("aaa","aab","aaab")
    graph=ref.Graph(set(words),False)
    input_rows=[]
    for i in range(6):
        for j in range(5):
            input_rows.append(ref.half.Slot(str(i),j,"",words[(i+j*j)%3],(0,(i+j)%3,"")))
    assert role_counts(input_rows,graph,False)==role_counts(input_rows,graph,True)
    W=list(words)
    q=[dict(zip(W,x,strict=True)) for x in ((F(1,3),)*3,(F(1,2),F(1,3),F(1,6)))]
    v=dict(zip(W,(F(1,12),-F(1,12),F(0)),strict=True))
    indicators=[lambda a,b:a==b,*[lambda a,b,e=set(x):(a,b) in e or (b,a) in e for x in graph.edges]]
    for rel in indicators:
        def moment(a,b):
            return sum(a[x]*b[y] for x,y in product(W,repeat=2) if rel(x,y))
        delta=moment(v,v)
        for a,b in combinations_with_replacement(q,2):
            sign_models=[({w:a[w]+s*v[w] for w in W},{w:b[w]+s*v[w] for w in W}) for s in (-1,1)]
            assert sum(moment(x,y) for x,y in sign_models)/2-moment(a,b)==delta
            separate=sum(moment(x,z) for (x,_),(_,z) in product(sign_models,repeat=2))/4
            assert separate==moment(a,b)
    toy=[dict(cells=[dict(roles=[1,2],pairs=100,observed=[2,3,5],independent=[[0,0]]*3),
                      dict(roles=[1,1],pairs=200,observed=[4,6,10],independent=[[0,0]]*3)])]
    assert group_result(toy)["same_minus_cross"]==[[F(0),F(0)]]*4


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
        assert all(v["support"]["cross"]["passes"] and v["support"]["same_minus_cross"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['independent role-pair enumeration', 'balanced shared-shift identity', 'opportunity matched role lifts',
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
