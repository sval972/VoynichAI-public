"""Test a known cross-gap y/q cue under exact within-word midpoint controls."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise, permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1936 as bridge

half,near = bridge.half,bridge.near
base,page,encode = bridge.base,bridge.page,bridge.encode
markers,partition = bridge.markers,bridge.partition
SOURCE = bridge.SOURCE
OUT = "results/E1943"
REG = "data/metadata/E1943_registration.json"
PROTOCOL = "experiments/E1943_CROSS_GAP_MIDPOINT_RECOMBINATION_PROTOCOL.md"
CODE = "tools/E1943.py"
ORIENTATIONS,VIEWS = bridge.ORIENTATIONS,bridge.VIEWS
MODELS = ("STOCK","BRIDGE_COUNTS","SLOT_BRIDGE")
MARGIN = 5
EXPECTED_POINTS = {"ZL_EVA":(5000,728),"IT_EVA":(12676,1600)}


def junctions(rows):
    lines=defaultdict(list)
    for x in rows:
        lines[x.line].append(x)
    return [z for words in lines.values() for z in pairwise(sorted(words,key=lambda x:x.index))]


def moving_edge(word,mode):
    return word[-1] if mode=="HEAD_FIXED" else word[0]


def endpoint(x,mode):
    return x.word[-1] if mode=="HEAD_FIXED" else x.word[0]


class EndpointLaw:
    def __init__(self,rows,mode,audit):
        self.mode=mode
        self.wanted="y" if mode=="HEAD_FIXED" else "q"
        self.audit=audit
        stock,labelled,full,switch = (defaultdict(Counter) for _ in range(4))
        for x in rows:
            w,r,b=x.cell
            if w>1:
                a,c=bridge.fragments(x,mode)
                u,v=bridge.fixed_sign(a,mode),bridge.moving_sign(c,mode)
                flag=moving_edge(c,mode)==self.wanted
                stock[w,r][flag]+=1
                labelled[w,r,v][flag]+=1
                full[w,r,b][flag]+=1
                switch[w,r,u][v]+=1
        self.stock,self.labelled,self.full,self.switch=stock,labelled,full,switch

    @staticmethod
    def fraction(stock):
        return Fraction(stock[True],stock.total())

    def probabilities(self,x):
        w,r,b=x.cell
        if w==1:
            return (Fraction(endpoint(x,self.mode)==self.wanted),)*3
        fixed,_ = bridge.fragments(x,self.mode)
        u=bridge.fixed_sign(fixed,self.mode)
        regular=self.fraction(self.stock[w,r])
        exact=self.fraction(self.full[w,r,b])
        z=self.switch[w,r,u]
        if self.audit:
            aggregate=sum((Fraction(n,z.total())*self.fraction(self.labelled[w,r,v])
                           for v,n in z.items()),Fraction())
        else:
            aggregate=sum((n*self.fraction(self.labelled[w,r,v]) for v,n in z.items()),Fraction())/z.total()
        return regular,aggregate,exact


def moved_opposite(pair,mode):
    a,b=pair
    if mode=="HEAD_FIXED":
        return a,b.word[0]=="q"
    return b,a.word[-1]=="y"


def prepared(rows,mode,audit):
    law=EndpointLaw(rows,mode,audit)
    return [(x,other,law.probabilities(x))
            for x,other in (moved_opposite(z,mode) for z in junctions(rows))]


def scope(prepared_rows):
    return sum(j and 0 < p[2] < 1 for _,j,p in prepared_rows)


def page_stats(rows,audit):
    gaps=junctions(rows)
    n=len(gaps)
    y=sum(a.word[-1]=="y" for a,_ in gaps)
    q=sum(b.word[0]=="q" for _,b in gaps)
    joint=sum(a.word[-1]=="y" and b.word[0]=="q" for a,b in gaps)
    expected={}
    for mode in ORIENTATIONS:
        z=prepared(rows,mode,audit)
        assert len(z)==n
        yq={}
        for j,name in enumerate(MODELS):
            observed_y=y if mode=="HEAD_FIXED" else q
            unchanged=q if mode=="HEAD_FIXED" else y
            assert sum(f for _,f,_ in z)==unchanged
            assert sum(p[j] for _,_,p in z)==observed_y
            hit=sum((p[j] for _,fixed,p in z if fixed),Fraction())
            assert 0<=hit<=min(y,q) and n-y-q+hit>=0
            yq[name]=half.encode_fraction(hit)
        expected[mode]=yq
    return dict(gaps=n,margins=[y,q],hits=joint,expected=expected,
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def interval(values,seed,audit):
    r=partition.effects.effect({g:float(x) for g,x in values.items()},seed,audit)[0]
    bounds=(r["mean"],*r["deletion"],*r["range"])
    return r | dict(
        positive=min(r["mean"],r["deletion"][0])>MARGIN and r["range"][0]>0,
        negative=max(r["mean"],r["deletion"][1])<-MARGIN and r["range"][1]<0,
        equivalent=max(map(abs,bounds))<MARGIN)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,frames={},{}
    for v in VIEWS:
        src=entries[v]
        by_group=defaultdict(lambda:defaultdict(list))
        for l,r in sorted(src.items()):
            by_group[r["group"]][r["page"]].extend(half.span(l,r["tokens"]))
        summary={}
        for orientation in ORIENTATIONS:
            sums={}
            for g,book in by_group.items():
                budget()
                sums[g]=sum(scope(prepared(rows,orientation,audit)) for rows in book.values())
            groups=sum(n>0 for n in sums.values())
            n=sum(sums.values())
            summary[orientation]=dict(n=n,groups=groups,passes=n>=100 and groups>=20,by_group=sums)
        views[v]=dict(lines=len(src),groups=len(by_group),support=summary)
        frames[v]=by_group
        checkpoint(dict(view=v,stage="MOVABLE_CUE_SUPPORT",support=summary))
    prefix="CROSS_GAP_MIDPOINT_"
    if not all(z["passes"] for d in views.values() for z in d["support"].values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)

    strong,aggregate=[],[]
    for i,(v,by_group) in enumerate(frames.items()):
        ledger={}
        for g,book in by_group.items():
            budget()
            ledger[g]={p:page_stats(rows,audit) for p,rows in sorted(book.items())}
            checkpoint(dict(view=v,stage="CROSS_GAP_MOMENTS",group=g,pages=len(book)))
        gaps={g:sum(d["gaps"] for d in ps.values()) for g,ps in ledger.items()}
        observed={g:sum(d["hits"] for d in ps.values()) for g,ps in ledger.items()}
        assert owned or (sum(gaps.values()),sum(observed.values()))==EXPECTED_POINTS[v]
        base_rate={g:Fraction(1000*observed[g],n) for g,n in gaps.items() if n}
        comparisons={}
        for j,orientation in enumerate(ORIENTATIONS):
            comparisons[orientation]={}
            for k,model in enumerate(MODELS):
                expect={g:1000*sum(Fraction(*d["expected"][orientation][model]) for d in ledger[g].values())/
                        gaps[g] for g in base_rate}
                variations={g:x-expect[g] for g,x in base_rate.items()}
                r=interval(variations,1943000+100*i+10*j+k,audit)
                comparisons[orientation][model]=r | dict(
                    observed=float(sum(base_rate.values())/len(base_rate)),
                    expected=float(sum(expect.values())/len(expect)),
                    groups=len(base_rate))
                if model=="SLOT_BRIDGE":
                    strong.append(r)
                if model=="BRIDGE_COUNTS":
                    aggregate.append(r)
        views[v].update(ledger=ledger,comparison=comparisons,observed_total=sum(observed.values()),
                       gap_total=sum(gaps.values()))
    if all(v["positive"] for v in strong):
        status="RESIDUAL_EXCESS"
    elif all(v["equivalent"] for v in strong):
        status="AGGREGATE_EQUIVALENT" if all(v["equivalent"] for v in aggregate) else "SLOT_EQUIVALENT"
    else:
        status="OPEN"
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def brute(rows,mode,law):
    stocks=defaultdict(list)
    parts=[bridge.fragments(x,mode) for x in rows]
    for i,x in enumerate(rows):
        if x.cell[0]>1:
            stocks[x.cell[:2]].append(i)
    targets=Counter(x.cell for x in rows)
    trials=[list(permutations(parts[i][1] for i in indices)) for indices in stocks.values()]
    seen,total=0,0
    for choice in product(*trials):
        candidate=list(rows)
        for fragment_pool,indices in zip(choice,stocks.values(),strict=True):
            for b,i in zip(fragment_pool,indices,strict=True):
                a=parts[i][0]
                h,t=(a,b) if mode=="HEAD_FIXED" else (b,a)
                z=rows[i]
                candidate[i]=half.Slot(z.line,z.index,h,t,(len(h+t),z.cell[1],h[-1]+t[0]))
        if law=="BRIDGE_COUNTS" and Counter(x.cell for x in candidate)!=targets:
            continue
        if law=="SLOT_BRIDGE" and any(a.cell!=b.cell for a,b in zip(rows,candidate,strict=True)):
            continue
        seen+=1
        total+=sum(a.word[-1]=="y" and b.word[0]=="q" for a,b in junctions(candidate))
    return Fraction(total,seen)


def qualify():
    words=[("f1r.1",["y","qaabay","aaabaa"]),("f1r.2",["aaabay","aaabaa","q"]),
           ("f1r.3",["qaabay","qababa","zaabay"])]
    rows=[x for l,ws in words for x in half.span(l,ws)]
    a,b=[page_stats(rows,test) for test in (False,True)]
    assert a==b and a["gaps"]==6
    for mode,z in a["expected"].items():
        for law,r in z.items():
            assert Fraction(*r)==brute(rows,mode,law)
    assert a["margins"]==[4,3] and a["hits"]==2


def fixture():
    alphabet=half.half.transitions.ALPHABET
    code={a:"123456789abcdefghijklmnopq"[i] for i,a in enumerate(alphabet)}
    for row,split,folds in markers.fixture():
        words=["aaabay","qaabay","qaabay","qaabaa","aaabaa","aaabaa"]
        units=[["A"+code[g] for g in w] for w in words]
        spans=[[dict(start=i,end=i+1,rule_line=1,code=c) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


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
        assert result['outcome']=='CROSS_GAP_MIDPOINT_RESIDUAL_EXCESS'
        assert all(s['passes'] for v in result['views'].values() for s in v['support'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['all exact cue margins and finite shuffle probabilities','single-sign fixed words',
                'planted across-gap dependence','both full-size invented phases']))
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
