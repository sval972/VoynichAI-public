"""Compare closer and farther pairings of four fixed line-role word slots."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1986 as roles

ref,base,page,encode,markers = roles.ref,roles.base,roles.page,roles.encode,roles.markers
SOURCE,VIEWS = roles.SOURCE,roles.VIEWS
OUT = "results/E1998"
REG = "data/metadata/E1998_registration.json"
PROTOCOL = "experiments/E1998_MATCHED_LINE_SEPARATION_PROTOCOL.md"
CODE = "tools/E1998.py"
PANELS = ("FULL","MATCHED_WIDTH")
EVENTS = ("COMBINED","EXACT","SUBSTITUTION","INDEL")


def add_vector(row,counts,weight,distance):
    for i,x in enumerate(counts):
        row[i] += x*weight
    row[4] += counts[0]*weight*distance


def prefix_stocks(stocks):
    result=[Counter()]
    for c in stocks:
        result.append(result[-1]+c)
    return result


def from_middle(r,s,ordinal,graph):
    """Combine all possible outer choices after fixing the two middle lines."""
    n=len(r)
    before=prefix_stocks(r)
    after=prefix_stocks(list(reversed(r)))[::-1]
    dist=list(accumulate((i*x.total() for i,x in zip(ordinal,r,strict=True)),initial=0))
    near,far=[0]*5,[0]*5
    for j,k in combinations(range(1,n-1),2):
        a,b,c,d=before[j],s[j],s[k],after[k+1]
        if not all((a,b,c,d)):
            continue
        na,nb,nc,nd=[x.total() for x in (a,b,c,d)]
        add_vector(near,roles.directed_mass(a,b,graph),nc*nd,0)
        add_vector(near,roles.directed_mass(d,c,graph),na*nb,0)
        add_vector(far,roles.directed_mass(a,c,graph),nb*nd,0)
        add_vector(far,roles.directed_mass(d,b,graph),na*nc,0)
        smaller=(ordinal[j]*na-dist[j])*nd+(dist[-1]-dist[k+1]-ordinal[k]*nd)*na
        distance=nb*nc*smaller
        near[4]+=distance
        far[4]+=distance+2*na*nb*nc*nd*(ordinal[k]-ordinal[j])
    return near,far


def from_edges(r,s,ordinal,graph):
    """Count possible partner slots for an outer-to-inner edge directly."""
    a=list(accumulate((x.total() for x in r),initial=0))
    b=list(accumulate((x.total() for x in s),initial=0))
    size=len(r)
    left=list(accumulate((s[j].total()*a[j] for j in range(size)),initial=0))
    right=list(accumulate((s[j].total()*(a[-1]-a[j+1]) for j in range(size)),initial=0))
    near,far=[0]*5,[0]*5
    for i,j in product(range(size),repeat=2):
        if i==j or not (r[i] and s[j]):
            continue
        if i<j:
            closer=right[-1]-right[j+1]
            farther=(b[j]-b[i+1])*(a[-1]-a[j+1])
        else:
            closer=left[j]
            farther=(b[i]-b[j+1])*a[j]
        if closer or farther:
            cells=roles.directed_mass(r[i],s[j],graph)
            distance=abs(ordinal[i]-ordinal[j])
            add_vector(near,cells,closer,distance)
            add_vector(far,cells,farther,distance)
    return near,far


def part(raw,graph,audit):
    stocks=defaultdict(lambda:defaultdict(Counter))
    for x in raw:
        n=int(x.line.rsplit(".",1)[1])
        stocks[n][x.cell[1],None][x.word]+=1
        stocks[n][x.cell[1],len(x.word)][x.word]+=1
    ordinals=sorted(stocks)
    assert len(ordinals)==len({x.line for x in raw})
    empty=Counter()
    keys=sorted({k for a in stocks.values() for k in a},key=lambda k:(k[0],k[1] or 0))
    prepared={}
    for k in keys:
        seq=[stocks[i].get(k,empty) for i in ordinals]
        if sum(bool(x) for x in seq)>=2:
            prepared[k]=seq
    summaries={mode:[[0]*5,[0]*5] for mode in PANELS}
    calculate=from_edges if audit else from_middle
    for a,b in product(prepared,repeat=2):
        if a[0]==b[0] or (a[1] is None)!=(b[1] is None):
            continue
        key=PANELS[a[1] is not None]
        for target,values in zip(summaries[key],calculate(prepared[a],prepared[b],ordinals,graph),strict=True):
            for i,x in enumerate(values):
                target[i]+=x
    for near,far in summaries.values():
        assert near[0]==far[0] and sum(near[1:4])<=near[0] and sum(far[1:4])<=far[0]
        assert near[0]%2==0 and (not near[0] or 0<near[4]<far[4])
    assert summaries["FULL"][0][0]>=summaries["MATCHED_WIDTH"][0][0]
    return dict(lines=len(ordinals),original_slots=len(raw),moments=summaries,
                geometry_sha256=sha256(encode([(r.line,r.index,r.cell[:2]) for r in raw])).hexdigest())


def add_parts(book):
    parts=[p for row in book.values() for p in row.get("parts",())]
    return {key:[[sum(row["moments"][key][a][j] for row in parts) for j in range(5)]
                 for a in (0,1)] for key in PANELS}


def describe(group_tables,seed,audit):
    result={}
    for i,panel in enumerate(PANELS):
        positive={g:v[panel] for g,v in group_tables.items() if v[panel][0][0]}
        support=dict(groups=len(positive),pairs=sum(x[0][0] for x in positive.values()))
        support["passes"]=support["groups"]>=20 and support["pairs"]>=5000
        result[panel]=dict(support=support)
        if not support["passes"]:
            continue
        values=[{}, {}, {}, {}]
        distances=[[],[]]
        near,far=[0]*3,[0]*3
        for g,(a,b) in positive.items():
            n=a[0]
            assert n==b[0] and a[4]<b[4]
            delta=[a[j]-b[j] for j in (1,2,3)]
            for j,z in enumerate([sum(delta),*delta]):
                t=F(1000*z,n)
                values[j][g]=[t,t]
            distances[0].append(F(a[4],n))
            distances[1].append(F(b[4],n))
            for j in range(3):
                near[j]+=a[j+1]
                far[j]+=b[j+1]
        stats={k:roles.statistic(d,seed+20*i+j,audit,1)
               for j,(k,d) in enumerate(zip(EVENTS,values,strict=True))}
        main=stats["COMBINED"]
        decision=next((label for cond,label in (("positive","CLOSER"),("negative","FARTHER"),
            ("equivalent","EQUIVALENT")) if main[cond]),"OPEN")
        result[panel] |= dict(decision=decision,effects=stats,observed=[near,far],
                              mean_distances=[float(sum(x)/len(x)) for x in distances])
    return result


def assess(views,key):
    book=[q["panels"][key] for q in views.values()]
    if not all(z["support"]["passes"] for z in book):
        return "UNASSESSABLE"
    a,b=[z["decision"] for z in book]
    return a if a==b else "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,v in enumerate(VIEWS):
        bygroup=defaultdict(lambda:defaultdict(list))
        vocab=set()
        for locus,row in sorted(entries[v].items()):
            bygroup[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
            vocab.update(row["tokens"])
        graph=ref.Graph(vocab,audit)
        ledger={}
        for g,b in sorted(bygroup.items()):
            pages=ledger[g]={}
            for p,seq in sorted(b.items()):
                halves=ref.parity.divide(seq,audit)
                pages[p]=dict(original_slots=len(seq),parts=[part(x,graph,audit) for x in halves])
                budget()
            checkpoint(dict(view=v,group=g,stage="MATCHED_LINE_SEPARATION",pages=len(b)))
        bygroup={g:add_parts(b) for g,b in ledger.items()}
        views[v]=dict(ledger=ledger,bygroup=bygroup,panels=describe(bygroup,1998000+100*i,audit),
                      vocabulary_size=len(vocab))
    if not owned:
        assert sum(len(b) for z in views.values() for b in z["ledger"].values())==183
        assert sum(len(p["parts"]) for z in views.values() for b in z["ledger"].values() for p in b.values())==252
    return dict(outcome=assess(views,"FULL"),width_matched=assess(views,"MATCHED_WIDTH"),
                views=views,source_policy_counts=policy,protected_access=False)


def direct(r,s,indices,graph):
    near,far=[0]*5,[0]*5
    for a,b,c,d in combinations(range(len(r)),4):
        for x,y,z,w in product(r[a].elements(),s[b].elements(),s[c].elements(),r[d].elements()):
            for row,edges in ((near,((x,y,a,b),(w,z,d,c))),(far,((x,z,a,c),(w,y,d,b)))):
                for u,v,i,j in edges:
                    row[0]+=1
                    row[1]+=u==v
                    row[2]+=v in graph.neighbors[0].get(u,())
                    row[3]+=v in graph.neighbors[1].get(u,())
                    row[4]+=abs(indices[i]-indices[j])
    return near,far


def qualify():
    n=[1,3,7,9]
    r=[Counter({"aaaa":1}),Counter(),Counter(),Counter({"cccc":1})]
    s=[Counter(),Counter({"aaaa":1}),Counter({"cccc":1}),Counter()]
    graph=ref.Graph({"aaaa","cccc"},False)
    known=([2,2,0,0,4],[2,0,0,0,12])
    assert direct(r,s,n,graph)==from_middle(r,s,n,graph)==from_edges(r,s,n,graph)==known
    assert from_middle(r,list(reversed(s)),n,graph)==([2,0,0,0,4],[2,2,0,0,12])
    ordinals=[1,3,5,9,13,15]
    items=["aa","ab","aab","ac","ccc"]
    graph=ref.Graph(items,True)
    for k in range(5):
        r=[Counter({items[i]:1,items[(i+k)%5]:2}) if i%2 else Counter() for i in (0,1,2,3,4,1)]
        s=[Counter({items[i]:2}) for i in (1,2,0,3,1,4)]
        assert direct(r,s,ordinals,graph)==from_middle(r,s,ordinals,graph)==from_edges(r,s,ordinals,graph)
    words=["".join(t) for t in product("adory",repeat=3)]
    guide=["a"*k+w for k in range(5) for w in words]
    graph=ref.Graph(guide,False)
    slots=[x for i in range(34) for x in ref.half.span("owned."+str(1+2*i),
           [guide[(i*29+j*23+j*i)%len(guide)] for j in range(21)])]
    assert part(slots,graph,False)==part(slots,graph,True)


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
        assert result["outcome"] != "UNASSESSABLE" and result["width_matched"]!="UNASSESSABLE"
        assert all(all(p["support"]["passes"] for p in x["panels"].values()) for x in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['explicit four-word enumeration', 'independent exact middle and edge counts',
                'recorded gap preservation and full-size width strata', 'complete both-panel invented paths']))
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
