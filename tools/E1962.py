"""Fit one joint spelling law and test held complete words and exact repeats."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, combinations_with_replacement
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools import E1939 as parity
from tools import E1955 as previous

base,page,encode,markers = parity.base,parity.page,parity.encode,parity.markers
half,pairing = parity.half,previous.pairing
SOURCE = parity.SOURCE
OUT = "results/E1962"
REG = "data/metadata/E1962_registration.json"
PROTOCOL = "experiments/E1962_COHERENT_FAMILIAR_WORD_PROTOCOL.md"
CODE = "tools/E1962.py"
VIEWS=parity.VIEWS
MODELS=("JOIN","OTHER","LOCAL","LOCAL_FACTOR")
PROJECTIONS=("WORD","HEAD_FIXED","TAIL_FIXED")
MASS=20


def halves(word):
    return half.half.split(word)


def normalize(weights):
    total=sum(weights.values())
    assert total>0
    return {w:Fraction(v,total) for w,v in weights.items()}


class JointFit:
    def __init__(self,rows):
        self.by_width=defaultdict(Counter)
        self.by_cell=defaultdict(Counter)
        self.familiar=set()
        self.laws={}
        for r in rows:
            w=len(r.word)
            self.familiar.add(r.word)
            self.by_width[w][r.word]+=1
            self.by_cell[r.cell[:2]][r.word]+=1

    def fit(self,cell,audit):
        if cell in self.laws:
            return self.laws[cell]
        width,_=cell
        support=self.by_width[width]
        broad=self.by_cell[cell] or support
        freq=[Counter(),Counter()]
        boundary=[Counter(),Counter()]
        edge=Counter()
        for word,n in broad.items():
            a,b=halves(word)
            freq[0][a]+=n
            freq[1][b]+=n
            u,v=a[-1:],b[:1]
            boundary[0][u]+=n
            boundary[1][v]+=n
            edge[u,v]+=n
        signs=[len({halves(w)[i][-1:] if i==0 else halves(w)[i][:1] for w in support})
               for i in range(2)]
        total=broad.total()
        factor,joined={},{}
        for word in sorted(support):
            a,b=halves(word)
            u,v=a[-1:],b[:1]
            raw=(freq[0][a]+1)*(freq[1][b]+1)
            pu=Fraction(signs[0]*boundary[0][u]+1,signs[0]*(total+1))
            pv=Fraction(signs[1]*boundary[1][v]+1,signs[1]*(total+1))
            prior=MASS*pu*pv
            odds=(edge[u,v]+prior)/prior if audit else 1+Fraction(edge[u,v],prior)
            factor[word]=raw
            joined[word]=raw*odds
        laws=normalize(joined),normalize(factor),broad
        self.laws[cell]=laws
        return laws


def blend(prior,counts,n,audit):
    if not n:
        return prior
    den=counts.total()
    assert den>0 and counts.keys()<=prior.keys()
    if audit:
        return {w:(MASS*p*den+n*counts[w])/((MASS+n)*den) for w,p in prior.items()}
    return {w:(MASS*p+n*Fraction(counts[w],den))/(MASS+n) for w,p in prior.items()}


def bundles(fit,cell,local,audit):
    joined,factor,broad=fit.fit(cell,audit)
    m=local.total()
    laws=(joined,blend(joined,broad,m,audit),blend(joined,local,m,audit),
          blend(factor,local,m,audit))
    for q in laws:
        assert sum(q.values())==1 and min(q.values())>0
    return laws,broad


def marginals(q):
    left,right=defaultdict(Fraction),defaultdict(Fraction)
    for w,p in q.items():
        a,b=halves(w)
        left[a]+=p
        right[b]+=p
    return left,right


def bucket_counts(counts):
    index=[Counter(),Counter()]
    for w,n in counts.items():
        for row,a in zip(index,halves(w),strict=True):
            row[a]+=n
    return index


def direct_side(mass,word,local,broad,n,den):
    if not n:
        return mass,mass
    assert den>0
    a=(MASS*mass+Fraction(n*broad[word],den))/(MASS+n)
    b=(MASS*mass+local[word])/(MASS+n)
    return a,b


def score_cells(target,donors,fit,audit):
    cells=defaultdict(list)
    counts=defaultdict(Counter)
    for r in target:
        cells[r.cell[:2]].append(r)
    for r in donors:
        counts[r.cell[:2]][r.word]+=1
    scores=[[[] for _ in MODELS] for _ in PROJECTIONS]
    directional=[[[],[]],[[],[]]]
    fixed=[[[] for _ in MODELS] for _ in range(2)]
    by_cell={}
    for cell,rows in sorted(cells.items()):
        local=counts[cell]
        laws,broad=bundles(fit,cell,local,audit)
        by_cell[cell]=laws
        by_side=[marginals(q) for q in laws]
        local_half,broad_half=bucket_counts(local),bucket_counts(broad)
        pooled=fit.by_width[cell[0]]
        pooled_half=bucket_counts(pooled)
        for r in rows:
            word=r.word
            for m,(q,sides) in enumerate(zip(laws,by_side,strict=True)):
                scores[0][m].append(log2(q[word]))
                for i,a in enumerate(halves(word)):
                    marginal=sides[i][a]
                    part=q[word]/marginal
                    assert part*marginal==q[word] and 0<part<=1
                    scores[i+1][m].append(log2(part))
                    fixed[i][m].append(log2(marginal))
            for i,a in enumerate(halves(word)):
                anchor=laws[0][word]/by_side[0][i][a]
                control,amount=(broad,broad_half[i][a]) if broad_half[i][a] else (pooled,pooled_half[i][a])
                result=direct_side(anchor,word,local,control,local_half[i][a],amount)
                for terms,p in zip(directional[i],result,strict=True):
                    terms.append(log2(p))
    stable=lambda rows:[round(fsum(v),8) for v in rows]
    out=dict(scores=[stable(k) for k in scores],fixed=[stable(k) for k in fixed],
             side=[stable(k) for k in directional],informative=sum(len(rows) for cell,rows in cells.items()
                 if by_cell[cell][1]!=by_cell[cell][2]))
    for rows,z in zip(out["scores"][1:],out["fixed"],strict=True):
        assert all(abs(x+y-j)<3e-8 for x,y,j in zip(rows,z,out["scores"][0],strict=True))
    return by_cell,out


def cross_counts(positions,audit):
    by_line=defaultdict(Counter)
    by_word=defaultdict(Counter)
    cells=defaultdict(Counter)
    for r in positions:
        by_line[r.line][r.cell[:2]]+=1
        by_word[r.word][r.line]+=1
        cells[r.cell[:2]][r.line]+=1
    if audit:
        opportunity=Counter()
        for a,b in combinations(by_line.values(),2):
            for x,n in a.items():
                for y,m in b.items():
                    if x[0]==y[0]:
                        opportunity[tuple(sorted((x,y)))]+=n*m
        den=sum(a.total()*b.total() for a,b in combinations(by_line.values(),2))
        repeat=sum(sum(n*m for n,m in combinations(k.values(),2)) for k in by_word.values())
    else:
        den=half.choose(len(positions))-sum(half.choose(r.total()) for r in by_line.values())
        repeat=sum(half.choose(r.total())-sum(half.choose(n) for n in r.values()) for r in by_word.values())
        opportunity=Counter()
        for x,y in combinations_with_replacement(sorted(cells),2):
            if x[0]!=y[0]:
                continue
            a,b=cells[x],cells[y]
            if x==y:
                z=half.choose(a.total())-sum(half.choose(n) for n in a.values())
            else:
                z=a.total()*b.total()-sum(n*b[k] for k,n in a.items())
            if z:
                opportunity[x,y]=z
    assert 0<=repeat<=opportunity.total()<=den
    return den,repeat,opportunity


def forecast_rates(positions,by_cell,audit):
    den,repeat,opportunity=cross_counts(positions,audit)
    terms=[[] for _ in MODELS]
    for (x,y),n in sorted(opportunity.items()):
        for seq,p,q in zip(terms,by_cell[x],by_cell[y],strict=True):
            assert p.keys()==q.keys()
            value=sum((p[w]*q[w] for w in p),Fraction())
            seq.append(float(n*value))
    return dict(pair_opportunities=den,exact_repeats=repeat,
                matching_width_opportunities=opportunity.total(),
                expected=[round(fsum(x),10) for x in terms])


def forecast_page(rows,fit,audit):
    geometry=parity.divide(rows,audit)
    stock=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    out=dict(original_slots=len(rows),original_stock_sha=stock)
    if not geometry:
        return out | dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[r for r in k if r.word in fit.familiar] for k in geometry]
    parts=[]
    for i,target in enumerate(known):
        laws,score=score_cells(target,known[1-i],fit,audit)
        rates=forecast_rates(target,laws,audit)
        identity=sha256(encode([(p.line,p.index) for p in target])).hexdigest()
        parts.append(score | rates | dict(slots=len(geometry[i]),familiar=len(target),
            line_count=len({p.line for p in geometry[i]}),known_sha256=identity))
    return out | dict(status="SCORED",parts=parts)


def all_parts(book):
    return [p for q in book.values() for p in q.get("parts",())]


def group_contrast(ledger,seed,audit):
    score={}
    for i,kind in enumerate(PROJECTIONS):
        comparisons={}
        for j,(a,b) in enumerate(((2,1),(2,0),(2,3))):
            values={g:fsum(p["scores"][i][a]-p["scores"][i][b] for p in parts)/n
                    for g,parts in ledger.items() if (n:=sum(p["familiar"] for p in parts))}
            name=MODELS[a]+"_OVER_"+MODELS[b]
            comparisons[name]=pairing.interval(values,seed+20*i+j,audit,.02)
        score[kind]=comparisons
    direction={}
    for i,kind in enumerate(PROJECTIONS[1:]):
        values={g:fsum(p["side"][i][1]-p["side"][i][0] for p in parts)/n
                for g,parts in ledger.items() if (n:=sum(p["familiar"] for p in parts))}
        direction[kind]=pairing.interval(values,seed+60+i,audit,.02)
    rate={}
    for m,model in enumerate(MODELS):
        values={g:1000*(sum(p["exact_repeats"] for p in parts)-fsum(p["expected"][m] for p in parts))/n
                for g,parts in ledger.items() if (n:=sum(p["pair_opportunities"] for p in parts))}
        rate[model]=pairing.interval(values,seed+65+m,audit,1)
    return dict(score=score,independent_directions=direction,rate_residual=rate)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    result=dict(views={},source_policy_counts=policy)
    views=result["views"]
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
            fit=JointFit(fitting)
            for g,book in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                budget()
                ledger[g]={p:forecast_page(rows,fit,audit) for p,rows in book.items()}
                checkpoint(dict(view=view,group=g,stage="COHERENT_FULL_WORD_GROUP",pages=len(book)))
        parts={g:all_parts(book) for g,book in ledger.items()}
        counts={g:sum(p["informative"] for p in s) for g,s in parts.items()}
        n=sum(counts.values())
        ng=sum(x>0 for x in counts.values())
        r=dict(ledger=ledger,support=dict(slots=n,groups=ng,by_group=counts,passes=n>=200 and ng>=25))
        views[view]=r
    prefix="COHERENT_FAMILIAR_WORD_"
    if not all(r["support"]["passes"] for r in views.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    for vi,view in enumerate(VIEWS):
        r=views[view]
        parts={g:all_parts(book) for g,book in r["ledger"].items()}
        r["comparison"]=group_contrast(parts,1962000+100*vi,audit)
    contrasts=[r["comparison"] for r in views.values()]
    scores=all(v["LOCAL_OVER_OTHER"]["positive"] and v["LOCAL_OVER_JOIN"]["positive"]
               for r in contrasts for v in r["score"].values())
    rates=all(r["rate_residual"]["LOCAL"]["equivalent"] for r in contrasts)
    return result | dict(outcome=prefix+("JOINT" if scores and rates else "SCORE_ONLY" if scores else "OPEN"))


def qualify():
    parity.qualify()
    rows=[p for i,s in enumerate((("aaaa","aabb","baaa"),("aaaa","aabb","baab")))
          for p in half.span("f1r."+str(i+1),s)]
    fit=JointFit(rows)
    local=Counter(aaaa=5)
    a,_=bundles(fit,(4,1),local,False)
    b,_=bundles(JointFit(rows),(4,1),local,True)
    assert a==b
    assert a[2]["aaaa"]>a[1]["aaaa"]
    for law in a:
        m=marginals(law)
        assert all(sum(k.values())==1 for k in m)
        assert all(sum(law[w]/m[0][h] for w in law if halves(w)[0]==h)==1 for h in m[0])
        assert all(sum(law[w]/m[1][t] for w in law if halves(w)[1]==t)==1 for t in m[1])
    assert cross_counts(rows,True)==cross_counts(rows,False)
    assert cross_counts(rows,True)[:2]==(9,2)


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(parity.ALPHABET)}
    heads=("aab","bab","cab","dab")
    tails=("aaa","aab","aac","aad")
    for row,split,folds in parity.fixture():
        literal=row["locus_id"].rsplit(".",1)[0]
        shift=sha256(literal.encode()).digest()[0]%4
        words=[heads[j]+tails[(j+shift)%4] for j in tuple(range(4))*4]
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
        assert all(r['support']['passes'] for r in result['views'].values())
        assert all(x['LOCAL_OVER_OTHER']['positive'] for r in result['views'].values()
                   for x in r['comparison']['score'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['one joint and two projected normalizations','chain rule and distinct-line recurrence',
                'planted page identity concentration','both full-size invented phases']))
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
