"""Test agreement of directional matches on disjoint pairs of lines."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1930 as linked, E1973 as edits, E2021 as reverse

control,markers,ref=reverse.control,reverse.markers,reverse.ref
base,page,encode=reverse.base,reverse.page,reverse.encode
SOURCE,VIEWS,LABELS=reverse.SOURCE,reverse.VIEWS,reverse.LABELS
OUT="results/E2022"
REG="data/metadata/E2022_registration.json"
PROTOCOL="experiments/E2022_DISJOINT_DIRECTION_PROTOCOL.md"
CODE="tools/E2022.py"
HARD_SECONDS=300


def pair_inventory(words,audit):
    signs={}
    totals=[[0]*3,[0]*3]
    edges=combinations(range(len(words)),2)
    for i,j in edges:
        fi,li=words[i]
        fj,lj=words[j]
        forward=edits.classify(li,fj,audit)
        backward=edits.classify(fi,lj,audit)
        if forward<3:
            totals[0][forward]+=1
        if backward<3:
            totals[1][backward]+=1
        signs[i,j]=int(forward<3)-int(backward<3)
    assert sum(signs.values())==sum(totals[0])-sum(totals[1])
    return signs,totals


def disjoint(n,signs,audit):
    total=3*comb(n,4)
    assert len(signs)==comb(n,2)
    if audit:
        s=a=count=0
        for i,j,k,l in combinations(range(n),4):
            prod=(signs[i,j]*signs[k,l],signs[i,k]*signs[j,l],signs[i,l]*signs[j,k])
            s+=sum(prod)
            a+=sum(map(abs,prod))
            count+=len(prod)
        assert count==total
    else:
        by_sign=[0]*n
        by_active=[0]*n
        for (i,j),d in signs.items():
            for k in (i,j):
                by_sign[k]+=d
                by_active[k]+=abs(d)
        all_sign=sum(signs.values())
        all_active=sum(map(abs,signs.values()))
        s=(all_sign**2-all_active-sum(v**2-k for v,k in zip(by_sign,by_active,strict=True)))//2
        a=comb(all_active,2)-sum(comb(k,2) for k in by_active)
    assert 0<=abs(s)<=a<=total and (s+a)%2==0
    return [total,(a+s)//2,(a-s)//2]


def part(rows,spelling,audit):
    edges=reverse.line_edges(rows)
    assert {r.line for r in rows}=={f.line for _,f,_,_ in edges}
    geometry=[(k,f.line,f.index,e.index) for k,f,e,_ in edges]
    forms={}
    for label in LABELS:
        w=[(spelling[label][f.word],spelling[label][e.word]) for _,f,e,_ in edges]
        signs,components=pair_inventory(w,audit)
        overall,up,down=disjoint(len(w),signs,audit)
        forms[label]=dict(n=overall,agree=up,oppose=down,
                          signed_pairs=sum(signs.values()),components=components)
    assert forms["TYPED"]["n"]==forms["CANONICAL"]["n"]
    for i in (0,1):
        assert forms["TYPED"]["components"][i][0]==forms["CANONICAL"]["components"][i][0]
    return dict(lines=len(edges),geometry_sha=sha256(encode(geometry)).hexdigest(),forms=forms)


def describe(ledger,seed,audit):
    groups={}
    for g,book in sorted(ledger.items()):
        parts=[p for rows in book.values() for p in rows]
        n=sum(p["forms"]["TYPED"]["n"] for p in parts)
        if not n:
            continue
        groups[g]=dict(n=n,forms={})
        for label in LABELS:
            stats=[p["forms"][label] for p in parts]
            u,v=[sum(r[k] for r in stats) for k in ("agree","oppose")]
            groups[g]["forms"][label]=dict(agree=u,oppose=v,signed_pairs=sum(r["signed_pairs"] for r in stats),
                components=[[sum(r["components"][i][j] for r in stats) for j in range(3)] for i in (0,1)])
    n=sum(r["n"] for r in groups.values())
    summary=dict(n=n,groups=len(groups),passes=n>=500 and len(groups)>=20)
    results={}
    for i,label in enumerate(LABELS):
        values={g:r["forms"][label] for g,r in groups.items()}
        yes,no=[sum(x[k] for x in values.values()) for k in ("agree","oppose")]
        support=dict(agreement=yes,opposition=no,active=yes+no,
                     active_groups=sum(x["agree"]+x["oppose"]>0 for x in values.values()))
        support["passes"]=summary["passes"] and support["active"]>=30 and support["active_groups"]>=10
        out=results[label]=dict(support=support,decision="UNASSESSABLE")
        if support["passes"]:
            scores={g:[F(1000*(r["agree"]-r["oppose"]),groups[g]["n"])]*2 for g,r in values.items()}
            s=control.roles.statistic(scores,seed+i,audit,F(1,10))
            decision=next((name for x,name in (("positive","AGREEMENT"),("negative","OPPOSITION"),
                                               ("equivalent","EQUIVALENT")) if s[x]),"OPEN")
            out.update(effect=s,decision=decision)
    a,b=(results[label]["decision"] for label in LABELS)
    decision="UNASSESSABLE" if "UNASSESSABLE" in (a,b) else a if a==b else "OPEN"
    return dict(ledger=ledger,groups=groups,support=summary,results=results,decision=decision)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    pages=parts=0
    for idx,v in enumerate(VIEWS):
        book=defaultdict(lambda:defaultdict(list))
        canonical,inverse={},{}
        for locus,row in sorted(entries[v].items()):
            control.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            book[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        alphabet={u:chr(0xe000+k) for k,u in enumerate(sorted({c for w in canonical.values() for c in w}))}
        spelling={"TYPED":{w:w for w in canonical},
                  "CANONICAL":{w:"".join(alphabet[c] for c in cs) for w,cs in canonical.items()}}
        ledger={}
        for g,r in sorted(book.items()):
            ledger[g]={}
            for p,rows in sorted(r.items()):
                kept=ref.parity.divide(rows,audit) or []
                ledger[g][p]=[part(part_rows,spelling,audit) for part_rows in kept]
                pages+=1
                parts+=len(kept)
                edits.classify.cache_clear()
                budget()
            checkpoint(dict(view=v,stage="DISJOINT_ORDINAL_PAIRS",group=g,pages=len(r)))
        views[v]=describe(ledger,2022000+100*idx,audit)
    if not owned:
        assert (pages,parts)==(183,252)
    return dict(views=views,geometry=[pages,parts],source_policy_counts=policy,protected_access=False,
                outcome="/".join(views[v]["decision"] for v in VIEWS))


def qualify():
    plus=[("aaaa","bbbb"),("bbbb","cccc"),("dddd","eeee"),("eeee","ffff")]
    minus=plus[:-1]+[("ffff","dddd")]
    effects=[]
    for audit in (False,True):
        for words,known in ((plus,[3,1,0]),(plus[::-1],[3,1,0]),(minus,[3,0,1]),
                           ([("aaaa","bbbb")]*4,[3,0,0])):
            s,_=pair_inventory(words,audit)
            assert disjoint(len(words),s,audit)==known
        for a,b,expected in (("abc","abd",1),("abc","abcd",2),("abc","abc",0),("abc","xyz",3)):
            assert edits.classify(a,b,audit)==expected
        directions=[]
        for word_order in permutations(plus):
            value,_=pair_inventory(word_order,audit)
            n,a,b=disjoint(4,value,audit)
            assert n==3
            directions.append(a-b)
        assert len(directions)==24 and sum(directions)==0 and max(directions)>0 and min(directions)<0
        effects.append(directions)
    assert effects[0]==effects[1]


def fixture():
    letters="abcdefghijklmnopqrstuvwxyz"
    codes=dict(zip(letters,"123456789abcdefghijklmnopq",strict=True))
    def tag(i):
        return letters[(i//26)%26]*3+letters[i%26]*3
    for row,split,folds in linked.context.adjacent_fixture():
        group=int(row["folio_group"][1:])
        original=reverse.ordinal(row["locus_id"])
        locs=(2*original-1,2*original) if row["source"]=="ZL" else (original,)
        page_id=row["locus_id"].rsplit(".",1)[0]
        for loc in locs:
            words=list(row["tokens"])
            words[0]=tag(2*loc+30+(4 if group%2 else -4))
            words[-1]=tag(2*loc+30)
            units=[["A"+codes[c] for c in w] for w in words]
            spans=[[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(c)] for c in units]
            yield row|dict(locus_id=f"{page_id}.{loc}",tokens=words,units=units,spans=spans),split,folds

def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=HARD_SECONDS:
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
        assert all(all(x['support']['passes'] for x in v['results'].values()) for v in result['views'].values())
        assert result['outcome']=='AGREEMENT/AGREEMENT'
        assert not result['protected_access']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['direct comparison and complete reversal','24 exact exchangeable permutations',
                'separate edit classes and disjoint sums','two full invented analyses']))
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
