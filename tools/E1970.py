"""Predict higher-order word patterns at matched one-slot and pair probabilities."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1969 as cap

previous,full,parity,half=cap.previous,cap.full,cap.parity,cap.half
base,page,encode,markers=cap.base,cap.page,cap.encode,cap.markers
pairing=previous.pairing
SOURCE,VIEWS=cap.SOURCE,cap.VIEWS
OUT="results/E1970"
REG="data/metadata/E1970_registration.json"
PROTOCOL="experiments/E1970_MATCHED_PAIR_WORD_LAWS_PROTOCOL.md"
CODE="tools/E1970.py"
MODELS=("INDEPENDENT","COIN","DIRICHLET")
CATEGORIES=cap.CATEGORIES
ZERO,ONE=cap.ZERO,cap.ONE
MAX_BETA=Fraction(99,100)


def midpoint(bounds):
    return sum(bounds)/2


def ratio(block,i):
    residual,capacity=block
    n,d=midpoint(residual[i]),midpoint(capacity[i])
    if not d:
        return None
    raw=n/d
    return dict(beta=min(MAX_BETA,max(ZERO,raw)),raw=raw,clipped=raw<0 or raw>MAX_BETA)


def serialize(v):
    return dict(exact=str(v),decimal=round(float(v),10))


def nested_beta(groups,fold_of,audit,budget,checkpoint,view):
    folds=sorted(set(fold_of.values()))
    inner={}
    for f,h in combinations(folds,2):
        excluded={f,h}
        training=[r for g,book in groups.items() if fold_of[g] not in excluded
                  for rows in book.values() for r in rows]
        fit=full.JointFit(training)
        by_group={}
        for g,book in sorted(groups.items()):
            if fold_of[g] not in excluded:
                continue
            budget()
            forecast={p:cap.forecast_page(rows,fit,audit) for p,rows in book.items()}
            parts=full.all_parts(forecast)
            record=cap.group_box(parts)
            if record is not None:
                by_group[g]=(record,tuple(sum(p["support"][i] for p in parts) for i in range(2)))
        inner[f,h]=by_group
        checkpoint(dict(stage="INNER_EXCLUDE_TWO_FOLDS",view=view,folds=[f,h],groups=len(by_group)))
    models={}
    details={}
    for focus in folds:
        fits={}
        for held in folds:
            if held==focus:
                continue
            current=inner[tuple(sorted((focus,held)))]
            for g,row in current.items():
                if fold_of[g]==held:
                    assert g not in fits
                    fits[g]=row
        assert fits and all(fold_of[g]!=focus for g in fits)
        moments=cap.group_average([a for a,_ in fits.values()])
        by_type={}
        model=[]
        for i,c in enumerate(CATEGORIES):
            n=sum(s[i] for _,s in fits.values())
            g=sum(s[i]>0 for _,s in fits.values())
            b=ratio(moments,i)
            passed=n>=200 and g>=10 and b is not None
            by_type[c]=dict(pairs=n,groups=g,passed=passed,estimate=None if b is None else
                dict(beta=serialize(b["beta"]),raw=serialize(b["raw"]),clipped=b["clipped"]))
            model.append(b["beta"] if passed else None)
        models[focus]=model
        details[focus]=dict(categories=by_type,source_groups=sorted(fits),
                            source_fold_sha256=sha256(encode([[g,fold_of[g]] for g in sorted(fits)])).hexdigest())
    return models,details


def coin_log(p,words,beta):
    independent=fsum(log2(p[w]) for w in words)
    assert ZERO<=beta<=MAX_BETA and all(p[w]>0 for w in words)
    if beta==0 or len(words)<2:
        return independent
    x=log2(1-beta)+independent
    if len(set(words))>1:
        return x
    y=log2(beta)+log2(p[words[0]])
    a,b=max(x,y),min(x,y)
    return a+log2(1+2**(b-a))


def category_logs(words,prob,beta,audit):
    mass=sum(prob.values())
    q={w:k/mass for w,k in prob.items()}
    assert sum(q.values())==1
    ref=fsum(log2(q[w]) for w in words)
    if beta==0 or len(words)<2:
        return ref,ref,ref
    theta=(1-beta)/beta
    alpha={w:k*theta for w,k in q.items()}
    assert sum(alpha.values())==theta and 1/(theta+1)==beta
    return ref,coin_log(q,words,beta),previous.log_joint(words,alpha,theta,audit)


def scores(target,donors,fit,beta,audit):
    by_cell=defaultdict(list)
    local=defaultdict(Counter)
    words={r.word for r in donors}
    for r in target:
        by_cell[r.cell[:2]].append(r.word)
    for r in donors:
        local[r.cell[:2]][r.word]+=1
    likelihoods=[[] for _ in MODELS]
    active=0
    for cell,observed in sorted(by_cell.items()):
        m=local[cell].total()
        q=full.blend(fit.fit(cell,audit)[0],local[cell],m,audit)
        independent=fsum(log2(q[w]) for w in observed)
        increments=[[],[],[]]
        for i,b in enumerate(beta):
            members=[w for w in observed if (w in words)==bool(i)]
            if not members:
                continue
            inside={w:p for w,p in q.items() if (w in words)==bool(i)}
            if len(members)>=3 and len(inside)>1 and b>0:
                active+=len(members)
            ref,*changed=category_logs(members,inside,b,audit)
            for total,s in zip(increments[1:],changed,strict=True):
                total.append(s-ref)
        for seq,d in zip(likelihoods,increments,strict=True):
            seq.append(independent+fsum(d))
    return [round(fsum(x),8) for x in likelihoods],active


def expected_box(info,beta):
    exp=[]
    baseline=info["baseline"]
    g=info["increase"]
    for i,b in enumerate(beta):
        box=[(baseline[i][j]+b*g[i][j])/cap.QUANTA for j in range(2)]
        assert 0<=box[0]<=box[1]<=info["pair_opportunities"]+Fraction(2,cap.QUANTA)
        exp.append(round(float(midpoint(box)),10))
    return exp


def page_result(rows,fit,beta,audit):
    frame=parity.divide(rows,audit)
    stock=sha256(encode([[r.line,r.index,r.head,r.tail,r.cell] for r in rows])).hexdigest()
    data=dict(original_slots=len(rows),original_stock_sha=stock)
    if not frame:
        return data | dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[r for r in s if r.word in fit.familiar] for s in frame]
    out=[]
    for i,target in enumerate(known):
        donors=known[1-i]
        info=cap.part(target,donors,fit,audit)
        pred,active=scores(target,donors,fit,beta,audit)
        residual=[round(float(Fraction(sum(x),2*cap.QUANTA)),10) for x in info["baseline"]]
        exp=expected_box(info,beta)
        out.append(dict(observed=info["observed"],pair_opportunities=info["pair_opportunities"],
                       expected=[residual,exp,exp],scores=pred,active=active,slots=len(frame[i]),
                       familiar=len(target),line_count=len({r.line for r in frame[i]}),
                       known_sha256=sha256(encode([(r.line,r.index) for r in target])).hexdigest()))
    return data | dict(status="SCORED",parts=out)


def compare(ledger,seed,audit):
    scores={}
    for j,(a,b) in enumerate(((2,1),(2,0),(1,0))):
        vals={g:fsum(r["scores"][a]-r["scores"][b] for r in rows)/n
              for g,rows in ledger.items() if (n:=sum(r["familiar"] for r in rows))}
        name=MODELS[a]+"_OVER_"+MODELS[b]
        scores[name]=pairing.interval(vals,seed+j,audit,.02)
    rates={}
    for i,label in enumerate(("TOTAL","ABSENT")):
        for j in (0,1):
            c={}
            for g,rows in ledger.items():
                den=sum(r["pair_opportunities"] for r in rows)
                if not den:
                    continue
                k=(0,1) if i==0 else (0,)
                raw=sum(r["observed"][t] for r in rows for t in k)
                expected=fsum(r["expected"][j][t] for r in rows for t in k)
                c[g]=1000*(raw-expected)/den
            rates.setdefault(label,{})[("INDEPENDENT","MATCHED_PAIR")[j]]=pairing.interval(c,seed+5+3*i+j,audit,1)
    return dict(score=scores,rate_residual=rates)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    fitted={}
    views={}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        beta,details=nested_beta(groups,fold_of,audit,budget,checkpoint,view)
        fitted[view]=groups,fold_of,beta
        views[view]=dict(fits=details)
    prefix="MATCHED_PAIR_WORD_LAWS_"
    result=dict(views=views,source_policy_counts=policy)
    if any(x is None for _,_,b in fitted.values() for row in b.values() for x in row):
        return result | dict(outcome=prefix+"UNASSESSABLE_INNER_FIT")
    for view,(groups,fold_of,beta) in fitted.items():
        ledger={}
        for f in sorted(beta):
            pool=[r for g,book in groups.items() if fold_of[g]!=f for rows in book.values() for r in rows]
            fit=full.JointFit(pool)
            for g,book in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                budget()
                ledger[g]={p:page_result(rows,fit,beta[f],audit) for p,rows in book.items()}
                checkpoint(dict(view=view,group=g,stage="HELD_MATCHED_PAIR_WORD_GROUP",pages=len(book)))
        flat={g:full.all_parts(b) for g,b in ledger.items()}
        support={g:sum(x["active"] for x in parts) for g,parts in flat.items()}
        n=sum(support.values())
        ng=sum(x>0 for x in support.values())
        views[view].update(ledger=ledger,support=dict(slots=n,groups=ng,by_group=support,passes=n>=200 and ng>=25))
    if not all(x["support"]["passes"] for x in views.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE_HELD")
    for i,view in enumerate(VIEWS):
        v=views[view]
        v["comparison"]=compare({g:full.all_parts(b) for g,b in v["ledger"].items()},1970000+100*i,audit)
    outcomes=[x["comparison"] for x in views.values()]
    dirs=[x["score"]["DIRICHLET_OVER_COIN"] for x in outcomes]
    wins=[x["score"] for x in outcomes]
    joint=all(y["MATCHED_PAIR"]["equivalent"] for x in outcomes for y in x["rate_residual"].values())
    direction=("DIRICHLET" if all(x["positive"] for x in dirs) and
               all(z["DIRICHLET_OVER_INDEPENDENT"]["positive"] for z in wins)
               else "COIN" if all(x["negative"] for x in dirs) and
               all(z["COIN_OVER_INDEPENDENT"]["positive"] for z in wins) else None)
    label=(direction+("_JOINT" if joint else "_SCORE_ONLY")) if direction else "OPEN"
    return result | dict(outcome=prefix+label,same_pair_predictions=True)


def qualify():
    cap.qualify()
    p={"a":Fraction(2,3),"b":Fraction(1,3)}
    beta=Fraction(1,5)
    for n in range(1,5):
        values=[category_logs(list(ws),p,beta,False) for ws in product(p,repeat=n)]
        assert all(abs(fsum(2**x[j] for x in values)-1)<1e-12 for j in range(3))
        if n==2:
            assert max(abs(x[1]-x[2]) for x in values)<1e-12
        if n==4:
            assert max(abs(x[1]-x[2]) for x in values)>.1
    moments=([(ZERO,ZERO),(Fraction(1),Fraction(1))],
             [(Fraction(2),Fraction(2)),(Fraction(5),Fraction(5))])
    assert ratio(moments,0)["beta"]==0 and ratio(moments,1)["beta"]==Fraction(1,5)
    assert ratio(([(ONE,ONE),(ZERO,ZERO)],[(ONE,ONE),(ONE,ONE)]),0)["clipped"]


def fixture():
    yield from cap.fixture()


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
        assert all(v['support']['passes'] for v in result['views'].values())
        assert result['same_pair_predictions']
        assert all(abs(v['comparison']['score']['DIRICHLET_OVER_COIN']['mean'])>0
                   for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['normalized coin and Dirichlet laws with matched pair probabilities',
                'nested training and genuine higher-order contrasts','both complete invented phases']))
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
