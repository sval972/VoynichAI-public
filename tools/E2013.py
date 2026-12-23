"""Disentangle target selection and donor input in a paired witness comparison."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1964 as matched, E1991 as seed, E2009 as cap, E2010 as representation

base,page,encode,ref,markers=seed.base,seed.page,seed.encode,seed.ref,seed.markers
roles=seed.role
SOURCE,VIEWS,Q=seed.SOURCE,seed.VIEWS,seed.Q
A=Q*Q
OUT="results/E2013"
REG="data/metadata/E2013_registration.json"
PROTOCOL="experiments/E2013_MATCHED_WITNESS_TWO_SPELLING_PROTOCOL.md"
CODE="tools/E2013.py"
HARD_SECONDS=600
STAGES=("FULL","TARGET","TARGET_DONOR")
METRICS=("FULL_GAP","TARGET_GAP","TARGET_DONOR_GAP","TARGET_SHIFT","DONOR_SHIFT",
         "TARGET_IID_GAP","TARGET_CAP_GAP","TARGET_DONOR_IID_GAP","TARGET_DONOR_CAP_GAP",
         "TARGET_ZL","TARGET_IT","TARGET_DONOR_ZL","TARGET_DONOR_IT")
COMMON_DONOR_METRICS={m for m in METRICS if "TARGET_DONOR" in m or m=="DONOR_SHIFT"}
ANCHOR=(38465,665,2268,362)


def agreed_slots(left,right,audit):
    def book(rows):
        out=defaultdict(list)
        for r in rows:
            out[r.line].append(r)
        return out
    a,b=book(left),book(right)
    if audit:
        agree={line for line in a if line in b and a[line]==b[line]}
    else:
        k=lambda r:(r.index,r.word,r.cell[1])
        agree={line for line in a.keys()&b.keys() if tuple(map(k,a[line]))==tuple(map(k,b[line]))}
    return [r for r in left if r.line in agree],[r for r in right if r.line in agree]


def shared_familiar(left,right,fit_left,fit_right,audit):
    u,v=agreed_slots(left,right,audit)
    common=fit_left.familiar&fit_right.familiar
    a,b=([r for r in rows if r.word in common] for rows in (u,v))
    assert a==b
    return a


def counts(rows,graph,audit):
    return {k:x for k,x in roles.role_counts(rows,graph,audit).items() if k[0]!=k[1]}


def law(fit,graph,donors,role_set,audit):
    p=ref.local_profiles(donors,fit,role_set,audit)
    packed={r:cap.fitpack.integer_law(value,audit) for r,value in p.items()}
    common={w:min(y[w] for y in packed.values()) for w in fit.familiar}
    moments={k:seed.event_masses(packed[k[0]],packed[k[1]],graph,audit)
             for k in combinations(sorted(role_set),2)}
    return moments,cap.positive_cap(common,graph,audit)["cap_unit"]


def project(data,model):
    n=sum(x[0] for x in data.values())
    obs=[sum(x[i] for x in data.values()) for i in (1,2,3)]
    if not n:
        return dict(n=0,observed=obs,iid=[0,0,0],cap=0,excess=0)
    products,limit=model
    iid=[sum(x[0]*products[k][i] for k,x in data.items()) for i in range(3)]
    bound=n*limit
    excess=A*(obs[1]+obs[2]-obs[0])-(iid[1]+iid[2]-iid[0])-bound
    assert sum(obs)<=n and sum(iid)<=n*A
    return dict(n=n,observed=obs,iid=iid,cap=bound,excess=excess)


def stamp(rows):
    return sha256(encode([(x.line,x.index,x.cell[1]) for x in rows])).hexdigest()


def page_parts(frames,fits,graphs,audit,budget):
    left,right=VIEWS
    joint=[shared_familiar(frames[left][i],frames[right][i],fits[left],fits[right],audit)
           for i in (0,1)] if frames[left] and frames[right] else [[],[]]
    chosen={v:[[x for x in s if x.word in fits[v].familiar] for s in (frames[v] or ())] for v in VIEWS}
    parts=[]
    for i in (0,1):
        rows=joint[i]
        donors=joint[1-i]
        lines=defaultdict(list)
        for r in rows:
            lines[r.line].append(r.word)
        all_n,repeats=matched.pair_counts(lines,audit)
        item=dict(matched=[all_n,sum(repeats.values()),len(rows),len(lines)],
                  target_sha=stamp(rows),common_donor_sha=stamp(donors),
                  common_donors=len(donors),forms={})
        common_counts=[]
        for v in VIEWS:
            if not frames[v]:
                continue
            original=chosen[v][i]
            original_donors=chosen[v][1-i]
            graph=graphs[v]
            old=counts(original,graph,audit)
            roster={x.cell[1] for x in original}
            model=law(fits[v],graph,original_donors,roster,audit) if old else None
            stages=dict(FULL=project(old,model),full_donors=len(original_donors))
            if frames[left] and frames[right]:
                targets=counts(rows,graph,audit)
                common_counts.append(targets)
                assert all(k in old and x[0]<=old[k][0] for k,x in targets.items())
                replacement=(law(fits[v],graph,donors,roster,audit)
                             if targets and len(donors)<len(original_donors) else model)
                assert len(donors)<=len(original_donors)
                stages.update(TARGET=project(targets,model),TARGET_DONOR=project(targets,replacement))
            item["forms"][v]=stages
            budget()
        if len(common_counts)==2:
            assert common_counts[0]==common_counts[1]
        parts.append(item)
    return parts


def combine(rows):
    return dict(n=sum(r['n'] for r in rows),observed=[sum(r['observed'][i] for r in rows) for i in range(3)],
                iid=[sum(r['iid'][i] for r in rows) for i in range(3)],cap=sum(r['cap'] for r in rows),
                excess=sum(r['excess'] for r in rows))


def rates(cell):
    p=Fraction(1000,cell["n"]*A)
    return dict(excess=p*cell["excess"],iid=p*(cell["iid"][1]+cell["iid"][2]-cell["iid"][0]),
                cap=p*cell["cap"])


def group_summary(ledger):
    left,right=VIEWS
    groups={}
    for g,book in ledger.items():
        ps=[s for p in book.values() for s in p["parts"]]
        stages={s:{v:combine([p["forms"][v][s] for p in ps if s in p["forms"].get(v,{})])
                    for v in VIEWS} for s in STAGES}
        n=stages["TARGET"][left]["n"]
        for s in STAGES[1:]:
            assert stages[s][left]["n"]==stages[s][right]["n"]==n
            assert stages[s][left]["observed"]==stages[s][right]["observed"]
        donor_support=sum(p["forms"][left]["TARGET"]["n"] for p in ps
            if all("TARGET" in p["forms"].get(v,{}) for v in VIEWS) and
            any(p["forms"][v]["full_donors"]!=p["common_donors"] for v in VIEWS))
        assert 0<=donor_support<=n
        groups[g]=dict(stages=stages,donor_support=donor_support,
                       matched=[sum(p["matched"][i] for p in ps) for i in range(4)])
    return groups


def values(group):
    left,right=VIEWS
    r={s:{v:rates(x) for v,x in pair.items()} for s,pair in group["stages"].items()}
    d={s:r[s][right]["excess"]-r[s][left]["excess"] for s in STAGES}
    out={s+"_GAP":x for s,x in d.items()}
    out.update(TARGET_SHIFT=d["FULL"]-d["TARGET"],DONOR_SHIFT=d["TARGET"]-d["TARGET_DONOR"])
    for s in STAGES[1:]:
        for k in ("iid","cap"):
            out[s+"_"+k.upper()+"_GAP"]=r[s][right][k]-r[s][left][k]
        assert d[s]==-out[s+"_IID_GAP"]-out[s+"_CAP_GAP"]
        out[s+"_ZL"]=r[s][left]["excess"]
        out[s+"_IT"]=r[s][right]["excess"]
    assert out["TARGET_SHIFT"]+out["DONOR_SHIFT"]+out["TARGET_DONOR_GAP"]==out["FULL_GAP"]
    assert set(out)==set(METRICS)
    return out


def stage_status(metric):
    for key,status in (("positive","POSITIVE"),("negative","NEGATIVE"),("equivalent","EQUIVALENT")):
        if metric[key]:
            return status
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,fold_of=matched.view_pages(entries)
    left,right=VIEWS
    ledger={}
    for f in sorted(set(fold_of.values())):
        fits={v:ref.hidden.WidthFit([r for g,b in views[v].items() if fold_of[g]!=f
                                     for p in b.values() for loc,words in p.items()
                                     for r in matched.half.span(loc,words)]) for v in VIEWS}
        graphs={v:ref.Graph(fits[v].familiar,audit) for v in VIEWS}
        checkpoint(dict(stage="TYPED_FITS",fold=f,types={v:len(fits[v].familiar) for v in VIEWS}))
        for g in sorted(g for g,x in fold_of.items() if x==f):
            books={v:views[v].get(g,{}) for v in VIEWS}
            ledger[g]={}
            for p in sorted(set(books[left])|set(books[right])):
                frames={v:matched.describe(books[v].get(p),audit)[0] for v in VIEWS}
                ledger[g][p]=dict(available={v:p in books[v] for v in VIEWS},
                    parities={v:bool(frames[v]) for v in VIEWS},parts=page_parts(frames,fits,graphs,audit,budget))
            checkpoint(dict(stage="MATCHED_TARGET_DONOR",group=g,fold=f,pages=len(ledger[g])))
            budget()
    groups=group_summary(ledger)
    matched_all=[sum(t["matched"][i] for t in groups.values()) for i in range(4)]
    full={}
    for v in VIEWS:
        cells=[t["stages"]["FULL"][v] for t in groups.values() if t["stages"]["FULL"][v]["n"]]
        full[v]=dict(n=sum(c["n"] for c in cells),groups=len(cells),
                     mean=fsum(float(rates(c)["excess"]) for c in cells)/len(cells))
    if not owned:
        assert tuple(matched_all)==ANCHOR
        for v,(n,k,mean) in zip(VIEWS,((30633,30,3.937302352),(220169,42,10.564379082)),strict=True):
            assert (full[v]["n"],full[v]["groups"])==(n,k) and abs(full[v]["mean"]-mean)<1e-8
    supported={g:t for g,t in groups.items() if t["stages"]["TARGET"][left]["n"]}
    support=dict(n=sum(t["stages"]["TARGET"][left]["n"] for t in supported.values()),groups=len(supported),
                 donor_n=sum(t["donor_support"] for t in supported.values()),
                 donor_groups=sum(t["donor_support"]>0 for t in supported.values()))
    support["passes"]=support["n"]>=5000 and support["groups"]>=20
    support["donor_passes"]=support["passes"] and support["donor_n"]>=1000 and support["donor_groups"]>=15
    result=dict(ledger=ledger,groups=groups,support=support,matched_all=matched_all,full=full,
                source_policy_counts=policy,quanta=Q,protected_access=False)
    if not support["passes"]:
        return result|dict(outcome="UNASSESSABLE",donor_outcome="UNASSESSABLE")
    vals={g:values(t) for g,t in supported.items()}
    effects={m:roles.statistic({g:[x[m]]*2 for g,x in vals.items()},2013000+i,audit,1)
             for i,m in enumerate(METRICS) if support["donor_passes"] or m not in COMMON_DONOR_METRICS}
    return result|dict(outcome=stage_status(effects["TARGET_SHIFT"]),effects=effects,
                       donor_outcome=stage_status(effects["DONOR_SHIFT"]) if support["donor_passes"] else "UNASSESSABLE")


def qualify():
    matched.qualify()
    a=[r for i in range(1,5) for r in matched.half.span("f1r."+str(i),["ab","bb","ac"])]
    b=[r for i in range(1,5) for r in matched.half.span("f1r."+str(i),
                  ["ab","bb","ac"] if i in (1,3) else ["ab","bb","ac","ba"])]
    p=[ref.hidden.WidthFit(rows) for rows in (a,b)]
    for audit in (False,True):
        common=shared_familiar(a,b,*p,audit)
        assert len(common)==6 and {x.line for x in common}=={"f1r.1","f1r.3"}
        assert agreed_slots(a,b,audit)==(common,common)
        graphs=[ref.Graph(f.familiar,audit) for f in p]
        c=[counts(common,g,audit) for g in graphs]
        assert c[0]==c[1] and sum(x[0] for x in c[0].values())==6
        projected=[project(c[i],law(p[i],graphs[i],common,{0,1,2},audit)) for i in range(2)]
        assert projected[0]["observed"]==projected[1]["observed"]
        assert projected[0]["iid"]!=projected[1]["iid"]
        no_donor=project(c[1],law(p[1],graphs[1],[],{0,1,2},audit))
        assert no_donor["observed"]==projected[1]["observed"] and no_donor["iid"]!=projected[1]["iid"]
        x={s:{v:projected[i] for i,v in enumerate(VIEWS)} for s in STAGES}
        q=values(dict(stages=x))
        assert q["TARGET_SHIFT"]==q["DONOR_SHIFT"]==0
        assert stage_status(roles.statistic({str(i):[Fraction(2)]*2 for i in range(20)},1,audit,1))=="POSITIVE"
        assert stage_status(roles.statistic({str(i):[Fraction(1)]*2 for i in range(20)},1,audit,1))=="OPEN"
        assert stage_status(roles.statistic({str(i):[Fraction(0)]*2 for i in range(20)},1,audit,1))=="EQUIVALENT"


def fixture():
    alphabet="abcdefghijklmnopqrstuvwxyz"
    table={c:"123456789abcdefghijklmnopqrstuvwxyz"[i] for i,c in enumerate(alphabet)}
    stock=[alphabet[a]+alphabet[b]+alphabet[c]+"ar"*(a%3+1)
           for a in range(12) for b in range(9) for c in range(9)]
    for row,split,folds in representation.fixture():
        loc,n=row["locus_id"].rsplit(".",1)
        ordinal=int(n)
        code="2013:"+loc+":"+n
        rng=Random(code)
        words=rng.choices(stock,k=7)
        if ordinal%4==0:
            words[:2]=["bar","baa"]
        if row["source"]=="IT" and ordinal>8:
            words[0:4]=["baa","bab","baa","bab"]
        units=[["A"+table[c] for c in w] for w in words]
        spans=[[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(w)] for w in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds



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
        assert result['support']['passes'] and result['support']['donor_passes']
        assert all(v['n'] for v in result['full'].values())
        assert not result['protected_access']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['matching complete lines and roles', 'equal observed counts with altered laws',
                'exact stage decomposition and decision margins', 'two full paired target and donor passes']))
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
