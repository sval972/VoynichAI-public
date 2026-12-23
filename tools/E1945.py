"""Separate slot label placement and opposite-edge pooling in exact midpoint laws."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import permutations,product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1944 as familiar
from tools import E1942 as moments

bridge, half = familiar.bridge,familiar.half
base, page, encode = familiar.base,familiar.page,familiar.encode
markers,partition = familiar.markers,familiar.partition
SOURCE = familiar.SOURCE
OUT = "results/E1945"
REG = "data/metadata/E1945_registration.json"
PROTOCOL = "experiments/E1945_MIDPOINT_STOCK_LABEL_FACTORS_PROTOCOL.md"
CODE = "tools/E1945.py"
ORIENTATIONS,VIEWS = familiar.ORIENTATIONS,familiar.VIEWS
MODELS = ("AGGREGATE","SLOT_LABEL","OPPOSITE_POOL","FULL")


def indexes(x,ori):
    a,b=bridge.fragments(x,ori)
    return a,b,bridge.fixed_sign(a,ori),bridge.moving_sign(b,ori)


def support(rows,ori):
    by_u,by_v=defaultdict(list),defaultdict(list)
    for x in rows:
        w,r,_=x.cell
        if w>1:
            a,b,u,v=indexes(x,ori)
            by_u[w,r,u].append((v,x.line))
            by_v[w,r,v].append((u,b,x.line))
    label=sum(len(z) for z in by_u.values() if len({v for v,_ in z})>1 and len({l for _,l in z})>1)
    pool=sum(len(z) for z in by_v.values() if min(len(set(col)) for col in zip(*z,strict=True))>1)
    return label,pool


class Law:
    def __init__(self,rows,ori,audit):
        self.orientation,self.audit=ori,audit
        self.old=familiar.Law(rows,ori,audit)
        self.agg=moments.PairingLaw(rows,ori,audit)
        self.by_fixed=defaultdict(Counter)
        for x in rows:
            w,r,_=x.cell
            if w>1:
                a,b,u,v=indexes(x,ori)
                self.by_fixed[w,r,u][b]+=1

    @staticmethod
    def distribution(counts):
        n=counts.total()
        return {k:Fraction(v,n) for k,v in counts.items()}

    @cache
    def choices(self,x):
        w,r,face=x.cell
        a,b,u,v=indexes(x,self.orientation)
        _,aggregate,full=self.old.choices(x.cell,a)
        label=self.distribution(self.old.labelled[w,r,v])
        fixed=self.distribution(self.by_fixed[w,r,u])
        return aggregate,label,fixed,full

    def matches(self,stock_a,stock_b):
        # Rows in a single shared dictionary are the same finite pool.
        n,m=stock_a.total(),stock_b.total()
        same=stock_a is stock_b
        assert n*(m-same)>0
        if self.audit:
            return sum((Fraction(i,n)*Fraction(stock_b[w]-same,m-same)
                        for w,i in stock_a.items()),Fraction())
        return Fraction(sum(i*(stock_b[w]-same) for w,i in stock_a.items()),n*(m-same))

    @cache
    def pair(self,width,edge,role_a,role_b,label_a,label_b):
        a,b=role_a,role_b
        both=tuple(sorted((a,b)))
        aggregate=self.agg.probabilities(width,edge,both)[1]
        pool=self.matches(self.by_fixed[width,a,edge],self.by_fixed[width,b,edge])
        if label_a!=label_b:
            return aggregate,Fraction(),pool,Fraction()
        v=label_a
        label=self.matches(self.old.labelled[width,a,v],self.old.labelled[width,b,v])
        face=edge+v if self.orientation=="HEAD_FIXED" else v+edge
        full=self.matches(self.old.slot[width,a,face],self.old.slot[width,b,face])
        return aggregate,label,pool,full

    def close(self):
        self.choices.cache_clear()
        self.pair.cache_clear()
        self.old.choices.cache_clear()
        self.agg.probabilities.cache_clear()


def expected_novelty(rows,law,other,audit):
    local={x.word for x in rows}
    values=[[Fraction() for _ in range(4)] for _ in MODELS]
    for x in rows:
        if x.cell[0]==1:
            index=familiar.membership(x.word,local,other)
            for z in values:
                z[index]+=1
            continue
        a,_=bridge.fragments(x,law.orientation)
        for t,z in zip(values,law.choices(x),strict=True):
            assert sum(z.values())==1
            for b,n in z.items():
                w=a+b if law.orientation=="HEAD_FIXED" else b+a
                t[familiar.membership(w,local,other)]+=n
    assert all(sum(x)==len(rows) for x in values)
    return dict(zip(MODELS,values,strict=True))


def expected_pair(rows,law,audit):
    base_counts=half.observed([x for x in rows if x.cell[0]==1])[1][0]
    total=[Fraction(base_counts)]*len(MODELS)
    by_fixed=defaultdict(list)
    for x in rows:
        w,r,_=x.cell
        if w>1:
            a,b,u,v=indexes(x,law.orientation)
            by_fixed[w,a,u].append((r,v,x.line))
    for (w,_,u),items in by_fixed.items():
        contacts=Counter()
        if audit:
            stats=defaultdict(Counter)
            for r,v,l in items:
                stats[r,v][l]+=1
            keys=sorted(stats)
            for x in keys:
                for y in keys:
                    if x>y:
                        continue
                    left,right=stats[x],stats[y]
                    total_cross=left.total()*right.total()-sum(k*right[l] for l,k in left.items())
                    div=1+(x==y)
                    assert total_cross%div==0
                    if total_cross:
                        contacts[x,y]=total_cross//div
        else:
            lines=defaultdict(Counter)
            for r,v,l in items:
                lines[l][r,v]+=1
            past=Counter()
            for stock in lines.values():
                for x,n in stock.items():
                    for y,k in past.items():
                        contacts[tuple(sorted((x,y)))]+=n*k
                past.update(stock)
        for ((r,v),(s,z)),n in contacts.items():
            probs=law.pair(w,u,r,s,v,z)
            for i,p in enumerate(probs):
                total[i]+=n*p
    return dict(zip(MODELS,total,strict=True))


def page_result(rows,stock,audit):
    measured=(half.pair_oracle if audit else half.observed)(rows)
    outcomes={}
    for orientation in ORIENTATIONS:
        law=Law(rows,orientation,audit)
        ns=expected_novelty(rows,law,stock,audit)
        repeats=expected_pair(rows,law,audit)
        assert all(0<=x<=measured[0][0] for x in repeats.values())
        outcomes[orientation]={m:dict(novel=ns[m],pair=repeats[m]) for m in MODELS}
        law.close()
    a,b=(outcomes[r] for r in ORIENTATIONS)
    for first,second in (("AGGREGATE","AGGREGATE"),("FULL","FULL"),
                         ("SLOT_LABEL","OPPOSITE_POOL"),("OPPOSITE_POOL","SLOT_LABEL")):
        assert a[first]["novel"]==b[second]["novel"]
    results={ori:{m:dict(membership=list(map(half.encode_fraction,z["novel"])),
                         pair=half.encode_fraction(z["pair"])) for m,z in out.items()}
             for ori,out in outcomes.items()}
    return dict(words=len(rows),unfamiliar=sum(x.word not in stock for x in rows),
                opportunities=measured[0][0],matches=measured[1][0],laws=results,
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def review(values,seed,audit,margin):
    z=partition.effects.effect({g:float(x) for g,x in values.items()},seed,audit)[0]
    bounds=(z["mean"],*z["deletion"],*z["range"])
    return z | dict(equivalent=max(map(abs,bounds))<margin,
                    positive=min(z["mean"],z["deletion"][0])>margin and z["range"][0]>0,
                    negative=max(z["mean"],z["deletion"][1])<-margin and z["range"][1]<0)


def compare(all_groups,seed,audit):
    a={g:sum(x["words"] for x in rows.values()) for g,rows in all_groups.items()}
    b={g:sum(x["opportunities"] for x in rows.values()) for g,rows in all_groups.items()}
    n={g:Fraction(1000*sum(d["unfamiliar"] for d in rows.values()),a[g]) for g,rows in all_groups.items()}
    pairs={g:Fraction(1000*sum(d["matches"] for d in rows.values()),b[g]) for g,rows in all_groups.items() if b[g]}
    stats={}
    for j,ori in enumerate(ORIENTATIONS):
        ans={}
        for i,model in enumerate(MODELS):
            obs={g:1000*sum(Fraction(*v["laws"][ori][model]["membership"][u])
               for v in rows.values() for u in (1,3))/a[g] for g,rows in all_groups.items()}
            rates={g:1000*sum(Fraction(*v["laws"][ori][model]["pair"]) for v in all_groups[g].values())/b[g] for g in pairs}
            novelty=review({g:q-n[g] for g,q in obs.items()},seed+20*j+4*i,audit,20)
            recurrence=review({g:q-rates[g] for g,q in pairs.items()},seed+20*j+4*i+1,audit,1)
            ans[model]=dict(
                unfamiliar=novelty | dict(observed=float(sum(n.values())/len(n)),expected=float(sum(obs.values())/len(obs))),
                recurrence=recurrence | dict(observed=float(sum(pairs.values())/len(pairs)),
                                        expected=float(sum(rates.values())/len(rates))))
        stats[ori]=ans
    return stats


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,frames={},{}
    for v in VIEWS:
        src=entries[v]
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for l,r in sorted(src.items()):
            assert r["fold"]==fold_of.setdefault(r["group"],r["fold"])
            groups[r["group"]][r["page"]].extend(half.span(l,r["tokens"]))
        assessments={}
        for side in ORIENTATIONS:
            r={g:[support(rows,side) for rows in p.values()] for g,p in groups.items()}
            counts={}
            for i,key in enumerate(("LABEL","POOL")):
                n=sum(z[i] for xs in r.values() for z in xs)
                k=sum(any(z[i]>0 for z in xs) for xs in r.values())
                counts[key]=dict(slots=n,groups=k,passes=n>=200 and k>=25)
            assessments[side]=counts
        views[v]=dict(support=assessments,lines=len(src),groups=len(groups))
        frames[v]=groups,fold_of
        checkpoint(dict(view=v,stage="FACTOR_SUPPORT",details=assessments))
    prefix="MIDPOINT_STOCK_LABEL_FACTORS_"
    if not all(z["passes"] for x in views.values() for w in x["support"].values() for z in w.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    checks={x:[] for x in MODELS}
    for i,(v,(groups,fold_of)) in enumerate(frames.items()):
        by_fold=defaultdict(Counter)
        for g,b in groups.items():
            by_fold[fold_of[g]].update(x.word for r in b.values() for x in r)
        whole=Counter()
        for a in by_fold.values():
            whole.update(a)
        if audit:
            own={f:set(whole-r) for f,r in by_fold.items()}
        else:
            own={f:set().union(*(w.keys() for k,w in by_fold.items() if k!=f)) for f in by_fold}
        ledger={}
        for g,pages in groups.items():
            budget()
            ledger[g]={p:page_result(z,own[fold_of[g]],audit) for p,z in sorted(pages.items())}
            checkpoint(dict(view=v,group=g,stage="FACTOR_PAGE_RESULTS",pages=len(pages)))
        stats=compare(ledger,1945000+100*i,audit)
        for models in stats.values():
            for m,z in models.items():
                checks[m].extend(w["equivalent"] for w in z.values())
        views[v].update(ledger=ledger,comparison=stats)
    good=[m for m in MODELS if all(checks[m])]
    if good==["FULL"]:
        status="FULL_ONLY"
    elif "SLOT_LABEL" in good and "OPPOSITE_POOL" in good:
        status="BOTH_INTERMEDIATE_CALIBRATED"
    elif "SLOT_LABEL" in good:
        status="SLOT_LABEL_CALIBRATED"
    elif "OPPOSITE_POOL" in good:
        status="OPPOSITE_POOL_CALIBRATED"
    else:
        status="OPEN"
    return dict(outcome=prefix+status,calibrated=good,views=views,source_policy_counts=policy)


def exhaustive(rows,stock,orientation,model):
    pools=defaultdict(list)
    original=[indexes(x,orientation) for x in rows]
    for i,x in enumerate(rows):
        pools[x.cell[:2]].append(i)
    by_joint=Counter(x.cell for x in rows)
    by_edge=Counter((x.cell[:2],u,b) for x,(a,b,u,v) in zip(rows,original,strict=True))
    actual={x.word for x in rows}
    counts=[0]*4
    seen,pair=0,0
    for choices in product(*(permutations(original[i][1] for i in z) for z in pools.values())):
        out=list(rows)
        old_label_ok=True
        edge_counts=Counter()
        for idx,seq in zip(pools.values(),choices,strict=True):
            for i,b in zip(idx,seq,strict=True):
                x=rows[i]
                a,_,u,v=original[i]
                old_label_ok &= bridge.moving_sign(b,orientation)==v
                edge_counts[x.cell[:2],u,b]+=1
                h,t=(a,b) if orientation=="HEAD_FIXED" else (b,a)
                out[i]=half.Slot(x.line,x.index,h,t,(len(h+t),x.cell[1],h[-1]+t[0]))
        if model=="AGGREGATE" and Counter(x.cell for x in out)!=by_joint:
            continue
        if model in ("SLOT_LABEL","FULL") and not old_label_ok:
            continue
        if model in ("OPPOSITE_POOL","FULL") and edge_counts!=by_edge:
            continue
        seen+=1
        pair+=half.observed(out)[1][0]
        for x in out:
            counts[familiar.membership(x.word,actual,stock)]+=1
    return [Fraction(x,seen) for x in counts],Fraction(pair,seen)


def qualify():
    rows=[x for l,w in (("a",["aaabaa","abbaba","aabbaa"]),
               ("b",["abaaab","aaabab","aababb","aababa"]),
               ("c",["aaaaaa","ababab","aabbbb"])) for x in half.span(l,w)]
    stock={"aaabaa","aabbaa","aaaaaa","aabbab","abaaba"}
    a,b=[page_result(rows,stock,test) for test in (False,True)]
    assert a==b
    for ori,z in a["laws"].items():
        for m,r in z.items():
            words,pairs=exhaustive(rows,stock,ori,m)
            assert (words,pairs)==([Fraction(*x) for x in r["membership"]],Fraction(*r["pair"]))


def fixture():
    yield from bridge.fixture()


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
        assert all(k['passes'] for v in result['views'].values() for s in v['support'].values() for k in s.values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['four exact conditioned laws and pair counts','mirrored one-slot identity',
                'both exhaustive small-model paths','both full-size invented phases']))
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
