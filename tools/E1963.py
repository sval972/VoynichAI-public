"""Sharp repeat ceilings for independent mixes of complete-word laws."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import fsum, lcm
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools import E1962 as previous

parity=previous.parity
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
half,pairing=previous.half,previous.pairing
SOURCE,VIEWS=previous.SOURCE,previous.VIEWS
OUT="results/E1963"
REG="data/metadata/E1963_registration.json"
PROTOCOL="experiments/E1963_DONOR_REPEAT_CAPACITY_PROTOCOL.md"
CODE="tools/E1963.py"
METRICS=("TOTAL","DONOR_ABSENT","DONOR_PRESENT")
ENDPOINTS=("JOIN","FACTOR","BROAD","LOCAL")


def pack(law,words):
    denominator=lcm(*(x.denominator for x in law.values()))
    weights=tuple(law.get(w,0)*denominator for w in words)
    assert all(int(x)==x for x in weights)
    weights=tuple(map(int,weights))
    assert min(weights)>=0 and sum(weights)==denominator
    return weights,denominator


def empirical(counts,words):
    weights=tuple(counts[w] for w in words)
    assert sum(weights)==counts.total()>0
    return weights,counts.total()


def pair_moments(left,right,absent,audit):
    a,d=left
    b,e=right
    if audit:
        total0=0
        total1=0
        for x,y,flag in zip(a,b,absent,strict=True):
            if flag:
                total0+=x*y
            else:
                total1+=x*y
        all_pairs=total0+total1
    else:
        t=tuple(x*y for x,y in zip(a,b,strict=True))
        all_pairs=sum(t)
        total0=sum(z for z,k in zip(t,absent,strict=True) if k)
        total1=all_pairs-total0
    assert 0<=total0<=all_pairs<=d*e
    return tuple(Fraction(n,d*e) for n in (all_pairs,total0,total1))


def role_capacity(opportunities,options,absent,audit):
    cells=sorted(options)
    tensor={}
    for (a,b),n in sorted(opportunities.items()):
        for i,left in enumerate(options[a]):
            for j,right in enumerate(options[b]):
                if a!=b or i==j:
                    tensor[a,b,i,j]=tuple(n*p for p in pair_moments(left,right,absent,audit))
    best=[Fraction(-1) for _ in METRICS]
    witnesses=[None for _ in METRICS]
    for indexes in product(*(range(len(options[c])) for c in cells)):
        ix=dict(zip(cells,indexes,strict=True))
        s=[Fraction(0) for _ in METRICS]
        for a,b in sorted(opportunities):
            value=tensor[a,b,ix[a],ix[b]]
            for k,v in enumerate(value):
                s[k]+=v
        for k,n in enumerate(s):
            if n>best[k]:
                best[k]=n
                witnesses[k]=tuple(ENDPOINTS[i] for i in indexes)
    assert all(x>=0 for x in best)
    return best,witnesses


class CapFit(previous.JointFit):
    def __init__(self,rows,audit):
        super().__init__(rows)
        self.audit=audit
        self.words={w:tuple(sorted(c)) for w,c in self.by_width.items()}
        self.packed={}

    def vectors(self,cell,local):
        w,_=cell
        if cell not in self.packed:
            joint,factor,broad=self.fit(cell,self.audit)
            word_order=self.words[w]
            self.packed[cell]=(pack(joint,word_order),pack(factor,word_order),
                               empirical(broad,word_order))
        fixed=self.packed[cell]
        base_law=self.laws[cell][0]
        if not local:
            return fixed,fixed[0]
        m=local.total()
        empirical_local=empirical(local,self.words[w])
        actual=pack(previous.blend(base_law,local,m,self.audit),self.words[w])
        return fixed+(empirical_local,),actual


def absent_matches(rows,donor_words,audit):
    if audit:
        by_line=defaultdict(Counter)
        for r in rows:
            if r.word not in donor_words:
                by_line[r.line][r.word]+=1
        return sum(sum(n*b[w] for w,n in a.items()) for a,b in combinations(by_line.values(),2))
    by_word=defaultdict(Counter)
    for r in rows:
        if r.word not in donor_words:
            by_word[r.word][r.line]+=1
    return sum(half.choose(k.total())-sum(half.choose(n) for n in k.values()) for k in by_word.values())


def part(target,donors,fit):
    audit=fit.audit
    donors_by_cell=defaultdict(Counter)
    donor_words={r.word for r in donors}
    for r in donors:
        donors_by_cell[r.cell[:2]][r.word]+=1
    den,obs,opportunities=previous.cross_counts(target,audit)
    unseen=absent_matches(target,donor_words,audit)
    assert 0<=unseen<=obs
    by_width=defaultdict(dict)
    for (a,b),n in sorted(opportunities.items()):
        by_width[a[0]][a,b]=n
    capacity=[Fraction(0) for _ in METRICS]
    expected=[Fraction(0) for _ in METRICS]
    upper_receipts=[]
    support=0
    for width,rows in sorted(by_width.items()):
        tag=tuple(w not in donor_words for w in fit.words[width])
        if any(tag):
            support+=sum(rows.values())
        cells=sorted({c for pair in rows for c in pair})
        options,frozen={},{}
        for cell in cells:
            options[cell],frozen[cell]=fit.vectors(cell,donors_by_cell[cell])
        best,witnesses=role_capacity(rows,options,tag,audit)
        upper_receipts.append((width,cells,witnesses))
        for k,n in enumerate(best):
            capacity[k]+=n
        for (a,b),n in rows.items():
            for k,p in enumerate(pair_moments(frozen[a],frozen[b],tag,audit)):
                expected[k]+=n*p
    assert 0<=support<=den
    assert all(0<=e<=c<=den for e,c in zip(expected,capacity,strict=True))
    assert expected[0]==expected[1]+expected[2]
    assert max(capacity[1:])<=capacity[0]<=sum(capacity[1:])
    return dict(pair_opportunities=den,observed=[obs,unseen,obs-unseen],support=support,
                capacity=[round(float(x),10) for x in capacity],fixed_local=[round(float(x),10) for x in expected],
                capacity_endpoint_sha256=sha256(encode(upper_receipts)).hexdigest(),
                known_sha256=sha256(encode([(r.line,r.index) for r in target])).hexdigest(),
                familiar=len(target))


def by_page(rows,fit):
    geometry=parity.divide(rows,fit.audit)
    stock=sha256(encode([[r.line,r.index,r.head,r.tail,r.cell] for r in rows])).hexdigest()
    receipt=dict(original_slots=len(rows),original_stock_sha=stock)
    if not geometry:
        return receipt | dict(status="INSUFFICIENT_PARITY_LINES")
    positions=[[r for r in x if r.word in fit.familiar] for x in geometry]
    return receipt | dict(status="SCORED",parts=[part(target,positions[1-i],fit) |
       dict(slots=len(geometry[i]),line_count=len({r.line for r in geometry[i]})) for i,target in enumerate(positions)])


def compare(groups,seed,audit):
    metrics={}
    for j,name in enumerate(METRICS):
        rate={}
        for k,topic in enumerate(("observed","capacity","fixed_local","shortfall","fixed_shortfall")):
            values={}
            for g,parts in groups.items():
                n=sum(p["pair_opportunities"] for p in parts)
                if not n:
                    continue
                if topic in ("shortfall","fixed_shortfall"):
                    key="capacity" if topic=="shortfall" else "fixed_local"
                    value=fsum(p["observed"][j]-p[key][j] for p in parts)
                else:
                    value=fsum(p[topic][j] for p in parts)
                values[g]=1000*value/n
            rate[topic]=pairing.interval(values,seed+10*j+k,audit,1.000001)
        metrics[name]=rate
    return metrics


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        ledger={}
        for f in sorted(set(fold_of.values())):
            fitting=[r for g,book in groups.items() if fold_of[g]!=f for rows in book.values() for r in rows]
            fit=CapFit(fitting,audit)
            for g,book in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                budget()
                ledger[g]={p:by_page(rows,fit) for p,rows in book.items()}
                checkpoint(dict(view=view,group=g,stage="REPEAT_CAPACITY_GROUP",pages=len(book)))
        flat={g:previous.all_parts(book) for g,book in ledger.items()}
        counts={g:sum(p["support"] for p in s) for g,s in flat.items()}
        n=sum(counts.values())
        ng=sum(x>0 for x in counts.values())
        views[view]=dict(ledger=ledger,support=dict(pairs=n,groups=ng,by_group=counts,passes=n>=200 and ng>=25))
    prefix="DONOR_REPEAT_CAPACITY_"
    result=dict(views=views,source_policy_counts=policy)
    if not all(p["support"]["passes"] for p in views.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    for vi,view in enumerate(VIEWS):
        r=views[view]
        flat={g:previous.all_parts(book) for g,book in r["ledger"].items()}
        r["comparison"]=compare(flat,1963000+100*vi,audit)
    total=all(r["comparison"]["TOTAL"]["shortfall"]["positive"] for r in views.values())
    absent=all(r["comparison"]["DONOR_ABSENT"]["shortfall"]["positive"] for r in views.values())
    return result | dict(outcome=prefix+("BOTH_EXCLUDED" if total and absent else
        "ABSENT_EXCLUDED" if absent else "TOTAL_EXCLUDED" if total else "OPEN"))


def qualify():
    previous.qualify()
    zero,one,half_law=((2,0),2),((0,2),2),((1,1),2)
    cells=[(4,1),(4,2)]
    for audit in (False,True):
        counts={(cells[0],cells[0]):5,(cells[1],cells[1]):3,tuple(cells):7}
        best,_=role_capacity(counts,{c:(zero,one,half_law) for c in cells},(True,False),audit)
        assert best==[15,15,15]
        best,_=role_capacity(counts,{cells[0]:(zero,half_law),cells[1]:(one,half_law)},(True,False),audit)
        assert best==[Fraction(10),Fraction(37,4),Fraction(31,4)]
        assert pair_moments(half_law,half_law,(True,False),audit)==(Fraction(1,2),Fraction(1,4),Fraction(1,4))
    for lhs,rhs in product(range(11),repeat=2):
        x,y=Fraction(lhs,10),Fraction(rhs,10)
        # A continuous grid is a check of the implementation, not the proof.
        assert 5*x*x+3*y*y+7*x*y<=15


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(parity.ALPHABET)}
    for row,split,folds in parity.fixture():
        ordinal=int(row["locus_id"].rsplit(".",1)[1])
        word=("aabaaa","babaab")[ordinal%2]
        words=[word]*12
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
        if peak>=512*1024**2 or elapsed>=480:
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
        assert result['outcome']=='DONOR_REPEAT_CAPACITY_ABSENT_EXCLUDED'
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact conditional pair products and endpoint maxima','same and cross-role counts',
                'planted repeats absent from donor stock','both full-size invented phases']))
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
