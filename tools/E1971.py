"""Forecast full familiar spellings without receiving target word widths."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1962 as full
from tools import E1963 as capacity
from tools import E1964 as matched

base,page,encode,markers=full.base,full.page,full.encode,full.markers
parity,half,pairing=full.parity,full.half,full.pairing
SOURCE,VIEWS=full.SOURCE,full.VIEWS
OUT="results/E1971"
REG="data/metadata/E1971_registration.json"
PROTOCOL="experiments/E1971_HIDDEN_WORD_WIDTH_PROTOCOL.md"
CODE="tools/E1971.py"
MODELS=("BOTH_BROAD","WIDTH_LOCAL","SPELLING_LOCAL","BOTH_LOCAL")
RECIPES=((0,0),(1,0),(0,1),(1,1))


class WidthFit(full.JointFit):
    def __init__(self,rows):
        super().__init__(rows)
        self.orders={w:tuple(sorted(d)) for w,d in self.by_width.items()}
        self.widths=tuple(sorted(self.orders))
        self.priors={}

    def width_laws(self,role,local,audit):
        if role not in self.priors:
            counts=Counter({w:self.by_cell[w,role].total() for w in self.widths
                            if self.by_cell[w,role]})
            if not counts:
                counts=Counter({w:d.total() for w,d in self.by_width.items()})
            n,k=counts.total(),len(self.widths)
            q={w:Fraction(k*counts[w]+1,k*(n+1)) for w in self.widths}
            assert sum(q.values())==1
            self.priors[role]=q,counts
        q,broad=self.priors[role]
        n=local.total()
        return full.blend(q,broad,n,audit),full.blend(q,local,n,audit)


def fill_laws(target,donors,fit,audit):
    role_widths=defaultdict(Counter)
    role_strings=defaultdict(Counter)
    for x in donors:
        w,r=x.cell[:2]
        role_widths[r][w]+=1
        role_strings[w,r][x.word]+=1
    roles={x.cell[1] for x in target}
    width={}
    spelling={}
    packed={}
    for r in sorted(roles):
        width[r]=fit.width_laws(r,role_widths[r],audit)
        assert all(sum(q.values())==1 for q in width[r])
        for w in fit.widths:
            prior,_,broad=fit.fit((w,r),audit)
            local=role_strings[w,r]
            m=local.total()
            laws=full.blend(prior,broad,m,audit),full.blend(prior,local,m,audit)
            spelling[w,r]=laws
            packed[w,r]=tuple(capacity.pack(q,fit.orders[w]) for q in laws)
            assert all(sum(q.values())==1 for q in laws)
    return width,spelling,packed


def scores_for(target,width,spelling,audit):
    lengths=[[],[]]
    words=[[],[]]
    complete=[[] for _ in MODELS]
    active=[0,0]
    for x in target:
        w,r=x.cell[:2]
        a=width[r]
        b=spelling[w,r]
        active[0]+=a[0]!=a[1]
        active[1]+=b[0]!=b[1]
        lp=[log2(q[w]) for q in a]
        sp=[log2(q[x.word]) for q in b]
        for acc,z in zip(lengths,lp,strict=True):
            acc.append(z)
        for acc,z in zip(words,sp,strict=True):
            acc.append(z)
        for end,(i,j) in zip(complete,RECIPES,strict=True):
            end.append(lp[i]+sp[j])
            if audit:
                assert abs(end[-1]-log2(a[i][w]*b[j][x.word]))<2e-12
    rounded=lambda d:[round(fsum(seq),8) for seq in d]
    a,b,c=rounded(lengths),rounded(words),rounded(complete)
    assert all(abs(z-a[i]-b[j])<3e-8 for z,(i,j) in zip(c,RECIPES,strict=True))
    return dict(width_scores=a,spelling_scores=b,complete_scores=c,active=active)


def role_pairs(positions,audit):
    by_line=defaultdict(Counter)
    by_role=defaultdict(Counter)
    for x in positions:
        r=x.cell[1]
        by_line[x.line][r]+=1
        by_role[r][x.line]+=1
    out=Counter()
    if audit:
        for a,b in combinations(by_line.values(),2):
            for r,n in a.items():
                for s,m in b.items():
                    out[tuple(sorted((r,s)))]+=n*m
    else:
        for r,s in combinations_with_replacement(sorted(by_role),2):
            a,b=by_role[r],by_role[s]
            n=(half.choose(a.total())-sum(half.choose(k) for k in a.values()) if r==s
               else a.total()*b.total()-sum(k*b[l] for l,k in a.items()))
            if n:
                out[r,s]=n
    return out


def rates(target,width,packed,fit,audit):
    by_line=defaultdict(list)
    for x in target:
        by_line[x.line].append(x.word)
    total,repeats=matched.pair_counts(by_line,audit)
    geometry=role_pairs(target,audit)
    assert geometry.total()==total
    expected=[Fraction(0) for _ in MODELS]
    for (r,s),n in sorted(geometry.items()):
        for w in fit.widths:
            pair=[]
            for (a,d),(b,e) in zip(packed[w,r],packed[w,s],strict=True):
                pair.append(Fraction(sum(x*y for x,y in zip(a,b,strict=True)),d*e))
            for k,(i,j) in enumerate(RECIPES):
                expected[k]+=n*width[r][i][w]*width[s][i][w]*pair[j]
    assert all(0<=p<=total for p in expected)
    return dict(pair_opportunities=total,exact_repeats=repeats.total(),
                expected=[round(float(n),10) for n in expected])


def page_result(rows,fit,audit):
    frame=parity.divide(rows,audit)
    stock=sha256(encode([[r.line,r.index,r.head,r.tail,r.cell] for r in rows])).hexdigest()
    summary=dict(original_slots=len(rows),original_stock_sha=stock)
    if not frame:
        return summary | dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[r for r in seq if r.word in fit.familiar] for seq in frame]
    parts=[]
    for i,target in enumerate(known):
        width,spelling,packed=fill_laws(target,known[1-i],fit,audit)
        score=scores_for(target,width,spelling,audit)
        repeat=rates(target,width,packed,fit,audit)
        parts.append(score | repeat | dict(slots=len(frame[i]),familiar=len(target),
              known_sha256=sha256(encode([(r.line,r.index) for r in target])).hexdigest(),
              line_count=len({r.line for r in frame[i]})))
    return summary | dict(status="SCORED",parts=parts)


def compare(groups,seed,audit):
    effects={}
    for i,(name,s,a,b) in enumerate((
            ("WIDTH","width_scores",1,0),("SPELLING","spelling_scores",1,0),
            ("COMPLETE","complete_scores",3,0))):
        d={g:fsum(p[s][a]-p[s][b] for p in parts)/n for g,parts in groups.items()
           if (n:=sum(x["familiar"] for x in parts))}
        effects[name]=pairing.interval(d,seed+i,audit,.02)
    rate={}
    for i,m in enumerate(MODELS):
        d={g:1000*(sum(p["exact_repeats"] for p in parts)-fsum(p["expected"][i] for p in parts))/n
           for g,parts in groups.items() if (n:=sum(p["pair_opportunities"] for p in parts))}
        rate[m]=pairing.interval(d,seed+7+i,audit,1)
    return dict(score=effects,rate_residual=rate)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for v in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        ff={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert ff.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        led={}
        for f in sorted(set(ff.values())):
            fit=WidthFit([r for g,b in groups.items() if ff[g]!=f for seq in b.values() for r in seq])
            for g,b in sorted(groups.items()):
                if ff[g]!=f:
                    continue
                budget()
                led[g]={p:page_result(rows,fit,audit) for p,rows in b.items()}
                checkpoint(dict(view=v,group=g,stage="HIDDEN_WORD_WIDTH_GROUP",pages=len(b)))
        flat={g:full.all_parts(b) for g,b in led.items()}
        support={}
        for i,label in enumerate(("WIDTH","SPELLING")):
            n=[sum(r["active"][i] for r in parts) for parts in flat.values()]
            a,b=sum(n),sum(x>0 for x in n)
            support[label]=dict(slots=a,groups=b,passes=a>=200 and b>=25)
        views[v]=dict(ledger=led,support=support)
    prefix="HIDDEN_WORD_WIDTH_"
    result=dict(views=views,source_policy_counts=policy)
    if not all(q["passes"] for p in views.values() for q in p["support"].values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    for i,v in enumerate(VIEWS):
        r=views[v]
        r["comparison"]=compare({g:full.all_parts(b) for g,b in r["ledger"].items()},1971000+100*i,audit)
    c=[v["comparison"] for v in views.values()]
    w=all(x["score"]["WIDTH"]["positive"] for x in c)
    spelling=all(x["score"]["SPELLING"]["positive"] for x in c)
    rates=all(x["rate_residual"]["BOTH_LOCAL"]["equivalent"] for x in c)
    verdict=("JOINT" if w and spelling and rates else "BOTH_SCORE_COMPONENTS" if w and spelling else
             "WIDTH_SCORE" if w else "SPELLING_SCORE" if spelling else "OPEN")
    return result | dict(outcome=prefix+verdict)


def qualify():
    full.qualify()
    rows=[x for i,words in enumerate((("a","aaa","aaab"),("a","aaa","aaa"),("a","baab","aaab")))
          for x in half.span("f1r."+str(i+1),words)]
    fit=WidthFit(rows)
    assert role_pairs(rows,False)==role_pairs(rows,True)
    baseline,local=fit.width_laws(2,Counter({4:5}),False)
    assert local[4]>baseline[4] and sum(local.values())==1
    width,word,packed=fill_laws(rows,rows,fit,False)
    assert rates(rows,width,packed,fit,False)==rates(rows,width,packed,fit,True)
    assert sum(width[1][1][w]*sum(word[w,1][1].values()) for w in fit.widths)==1


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(parity.ALPHABET)}
    for row,split,folds in full.fixture():
        p=row["locus_id"].rsplit(".",1)[0]
        n=sha256(p.encode()).digest()[2]%3
        words=[w+"e"*n for w in row["tokens"]]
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
        assert all(s['passes'] for v in result['views'].values() for s in v['support'].values())
        assert all(v['comparison']['score']['WIDTH']['positive'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['proper joint width and complete word normalization',
                'separate score factors and exact role-only pair opportunities',
                'planted page width change','both complete invented phases']))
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
