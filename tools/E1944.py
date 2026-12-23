"""Measure exact unseen-form mass under finite within-page half recombination."""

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
from tools import E1943 as gap

bridge,half = gap.bridge,gap.half
base,page,encode = gap.base,gap.page,gap.encode
markers,partition = gap.markers,gap.partition
SOURCE = gap.SOURCE
OUT = "results/E1944"
REG = "data/metadata/E1944_registration.json"
PROTOCOL = "experiments/E1944_MIDPOINT_UNFAMILIAR_FORMS_PROTOCOL.md"
CODE = "tools/E1944.py"
ORIENTATIONS,MODELS,VIEWS = gap.ORIENTATIONS,gap.MODELS,gap.VIEWS
MARGIN = 20


def membership(w,local,other):
    return int(w not in other)+2*int(w not in local)


class Law:
    def __init__(self,rows,orientation,audit):
        self.orientation=orientation
        self.audit=audit
        self.any=defaultdict(Counter)
        self.labelled=defaultdict(Counter)
        self.slot=defaultdict(Counter)
        self.edges=defaultdict(Counter)
        for x in rows:
            w,r,_=x.cell
            if w>1:
                a,b=bridge.fragments(x,orientation)
                u,v=bridge.fixed_sign(a,orientation),bridge.moving_sign(b,orientation)
                self.any[w,r][b]+=1
                self.labelled[w,r,v][b]+=1
                self.slot[x.cell][b]+=1
                self.edges[w,r,u][v]+=1

    @cache
    def choices(self,cell,fixed):
        w,r,_=cell
        u=bridge.fixed_sign(fixed,self.orientation)
        labels=self.edges[w,r,u]
        pooled=self.any[w,r]
        bridge_prob=Counter()
        if self.audit:
            for v,n in labels.items():
                z=self.labelled[w,r,v]
                for word,count in z.items():
                    bridge_prob[word]+=Fraction(n,labels.total())*Fraction(count,z.total())
            middle=bridge_prob
        else:
            for word in pooled:
                v=bridge.moving_sign(word,self.orientation)
                if labels[v]:
                    stock=self.labelled[w,r,v]
                    bridge_prob[word]=Fraction(labels[v]*stock[word],labels.total()*stock.total())
            middle=bridge_prob
        stock,given=[{k:Fraction(n,x.total()) for k,n in x.items()}
                     for x in (pooled,self.slot[cell])]
        assert all(sum(z.values())==1 for z in (stock,middle,given))
        return stock,middle,given


def exposure(rows,other,orientation,audit):
    actual={x.word for x in rows}
    model=Law(rows,orientation,audit)
    masses=[[Fraction() for _ in range(4)] for _ in MODELS]
    if audit:
        positions=[(x,1) for x in rows]
    else:
        counts=Counter((x.cell,*bridge.fragments(x,orientation)) for x in rows)
        positions=[]
        for (cell,fixed,moved),n in counts.items():
            a,b=(fixed,moved) if orientation=="HEAD_FIXED" else (moved,fixed)
            positions.append((half.Slot("",0,a,b,cell),n))
    for x,n in positions:
        if x.cell[0]==1:
            k=membership(x.word,actual,other)
            for z in masses:
                z[k]+=n
            continue
        a,_=bridge.fragments(x,orientation)
        for z,distribution in zip(masses,model.choices(x.cell,a),strict=True):
            for b,p in distribution.items():
                candidate=a+b if orientation=="HEAD_FIXED" else b+a
                k=membership(candidate,actual,other)
                z[k]+=n*p
    model.choices.cache_clear()
    assert all(sum(z)==len(rows) and all(p>=0 for p in z) for z in masses)
    return dict(zip(MODELS,masses,strict=True))


def reduction(rows,seed,audit):
    ans=partition.effects.effect({g:float(v) for g,v in rows.items()},seed,audit)[0]
    bounds=(ans["mean"],*ans["deletion"],*ans["range"])
    return ans | dict(
        over=min(ans["mean"],ans["deletion"][0])>MARGIN and ans["range"][0]>0,
        under=max(ans["mean"],ans["deletion"][1])<-MARGIN and ans["range"][1]<0,
        equivalent=max(map(abs,bounds))<MARGIN)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,frames={},{}
    for view in VIEWS:
        src=entries[view]
        groups=defaultdict(lambda:defaultdict(list))
        folds_by_group={}
        for l,r in sorted(src.items()):
            assert folds_by_group.setdefault(r["group"],r["fold"])==r["fold"]
            groups[r["group"]][r["page"]].extend(half.span(l,r["tokens"]))
        local={g:{p:half.support(rows) for p,rows in book.items()} for g,book in groups.items()}
        slots=sum(z[1] for book in local.values() for z in book.values())
        n=sum(any(z[2]>0 for z in book.values()) for book in local.values())
        counts=dict(slots=slots,groups=n,passes=slots>=200 and n>=25)
        views[view]=dict(support=counts,lines=len(src),groups=len(groups))
        frames[view]=groups,folds_by_group
        checkpoint(dict(view=view,stage="UNFAMILIAR_RECOMBINATION_SUPPORT",**counts))
    label="MIDPOINT_UNFAMILIAR_FORMS_"
    if not all(v["support"]["passes"] for v in views.values()):
        return dict(outcome=label+"UNASSESSABLE",views=views,source_policy_counts=policy)

    thresholds={m:[] for m in MODELS}
    for i,(view,(groups,fold_of)) in enumerate(frames.items()):
        vocabulary={}
        if audit:
            all_words=Counter(x.word for ps in groups.values() for rows in ps.values() for x in rows)
        for f in sorted(set(fold_of.values())):
            if audit:
                held=Counter(x.word for g,ps in groups.items() if fold_of[g]==f
                             for rows in ps.values() for x in rows)
                words=set(all_words-held)
            else:
                words={x.word for g,ps in groups.items() if fold_of[g]!=f
                       for rows in ps.values() for x in rows}
            assert words
            vocabulary[f]=words
            checkpoint(dict(view=view,stage="OTHER_FOLD_TYPES",fold=f,types=len(words),
                            type_sha=sha256(encode(sorted(words))).hexdigest()))
        ledger={}
        for g,pg in groups.items():
            outside=vocabulary[fold_of[g]]
            pages={}
            for p,rows in sorted(pg.items()):
                budget()
                n=len(rows)
                old=sum(x.word not in outside for x in rows)
                types=len({x.word for x in rows})
                model={ori:{m:list(map(half.encode_fraction,z))
                            for m,z in exposure(rows,outside,ori,audit).items()}
                       for ori in ORIENTATIONS}
                pages[p]=dict(slots=n,observed_unfamiliar=old,observed_types=types,masses=model,
                    stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())
            ledger[g]=pages
            checkpoint(dict(view=view,stage="GROUP_UNFAMILIAR_MASS",group=g,pages=len(pages)))
        denom={g:sum(a["slots"] for a in ps.values()) for g,ps in ledger.items()}
        actual={g:Fraction(1000*sum(a["observed_unfamiliar"] for a in ps.values()),denom[g])
                for g,ps in ledger.items()}
        summary={}
        for j,ori in enumerate(ORIENTATIONS):
            summary[ori]={}
            for k,m in enumerate(MODELS):
                rates={g:[1000*sum(Fraction(*a["masses"][ori][m][u]) for a in ps.values())/denom[g]
                          for u in range(4)] for g,ps in ledger.items()}
                novel={g:z[1]+z[3] for g,z in rates.items()}
                r=reduction({g:novel[g]-actual[g] for g in actual},1944000+100*i+10*j+k,audit)
                group_means=[float(sum(s[u] for s in rates.values())/len(rates)) for u in range(4)]
                summary[ori][m]=r | dict(observed=float(sum(actual.values())/len(actual)),
                                   expected=float(sum(novel.values())/len(novel)),membership=group_means)
                thresholds[m].append(r)
        views[view].update(ledger=ledger,comparison=summary,
                           fit_stocks={str(f):len(t) for f,t in vocabulary.items()})
    if all(x["equivalent"] for x in thresholds["BRIDGE_COUNTS"]):
        outcome="AGGREGATE_EQUIVALENT"
    elif all(x["equivalent"] for x in thresholds["SLOT_BRIDGE"]):
        outcome="SLOT_EQUIVALENT"
    elif all(x["over"] for x in thresholds["SLOT_BRIDGE"]):
        outcome="EXCESS_WITH_SLOT_CONDITION"
    else:
        outcome="OPEN"
    return dict(outcome=label+outcome,views=views,source_policy_counts=policy)


def brute(rows,other,orientation,mode):
    assigned=[bridge.fragments(x,orientation) for x in rows]
    pool=defaultdict(list)
    local={x.word for x in rows}
    goals=Counter(x.cell for x in rows)
    for i,x in enumerate(rows):
        pool[x.cell[:2]].append(i)
    bins=[list(permutations(assigned[i][1] for i in z)) for z in pool.values()]
    masses=[0]*4
    n=0
    for trial in product(*bins):
        out=[None]*len(rows)
        for fragments,ids in zip(trial,pool.values(),strict=True):
            for v,i in zip(fragments,ids,strict=True):
                u=assigned[i][0]
                h,t=(u,v) if orientation=="HEAD_FIXED" else (v,u)
                out[i]=(h+t,(len(h+t),rows[i].cell[1],h[-1]+t[0]))
        if mode=="BRIDGE_COUNTS" and Counter(b for _,b in out)!=goals:
            continue
        if mode=="SLOT_BRIDGE" and any(b!=x.cell for (_,b),x in zip(out,rows,strict=True)):
            continue
        n+=1
        for w,_ in out:
            masses[membership(w,local,other)]+=1
    assert n>0
    return [Fraction(m,n) for m in masses]


def qualify():
    rows=[x for l,words in (("f1r.1",["aaabaa","bbabbb","aaabaa","aababa"]),
                           ("f1r.2",["aaabbb","aaabaa","bbabbb"]))
          for x in half.span(l,words)]
    other={"aaabaa","bbabaa","aababb"}
    for ori in ORIENTATIONS:
        a,b=[exposure(rows,other,ori,side) for side in (False,True)]
        assert a==b
        for m,z in a.items():
            assert z==brute(rows,other,ori,m)
            assert z[0]>0 and z[1]>0
    sample=list(half.span("f1r.1",["a","b","a"]))
    q=exposure(sample,{"a"},"HEAD_FIXED",False)
    assert all(z==[2,1,0,0] for z in q.values())


def fixture():
    yield from half.fixture()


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
        assert result['outcome']=='MIDPOINT_UNFAMILIAR_FORMS_EXCESS_WITH_SLOT_CONDITION'
        assert all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['finite normalization and explicit shuffle novelty','fixed single-unit cases',
                'strong planted novelty excess','both full-size invented phases']))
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
