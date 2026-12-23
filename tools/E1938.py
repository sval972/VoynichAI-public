"""Predict midpoint pairings from off-fold transitions without a held join table."""

from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, permutations
from math import fsum, gcd, lcm, log2
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1936 as bridge

half, near = bridge.half, bridge.near
base, page, encode = bridge.base, bridge.page, bridge.encode
markers, partition = bridge.markers, bridge.partition
SOURCE = bridge.SOURCE
OUT = "results/E1938"
REG = "data/metadata/E1938_registration.json"
PROTOCOL = "experiments/E1938_PREDICTED_MIDPOINT_PAIRING_PROTOCOL.md"
CODE = "tools/E1938.py"
ORIENTATIONS, VIEWS = bridge.ORIENTATIONS, bridge.VIEWS
MODELS = ("FREE", "JOIN")
ALPHABET = half.half.transitions.ALPHABET
DRAWS = 19
STRENGTH = 20


def rng_for(*labels):
    return Random(int.from_bytes(sha256(encode(labels)).digest(),"big"))


def summarize_width(words,audit):
    if audit:
        masks, exact, sizes = Counter(),Counter(),Counter()
        within_m,within_x,within_n,within_all = 0,0,0,0
        size = 0
        for ws in words:
            width_counts = Counter(map(len,ws))
            exact_counts = Counter(ws)
            size += len(ws)
            mask_counts = Counter((k,w[:k]+w[k+1:]) for w in ws for k in range(len(w)))
            sizes.update(width_counts)
            exact.update(exact_counts)
            masks.update(mask_counts)
            within_m += half.pair_counts(mask_counts)
            within_x += sum(len(w)*half.choose(v) for w,v in exact_counts.items())
            within_n += half.pair_counts(width_counts)
            within_all += half.choose(len(ws))
        return (half.choose(size)-within_all,
                half.pair_counts(sizes)-within_n, half.pair_counts(exact)-
                    sum(half.pair_counts(Counter(ws)) for ws in words),
                half.pair_counts(masks)-within_m-sum(len(w)*half.choose(v) for w,v in exact.items())+within_x)
    masks, exact, sizes = Counter(),Counter(),Counter()
    out = [0,0,0,0]
    size = 0
    for ws in words:
        width_counts = Counter(map(len,ws))
        exact_counts = Counter(ws)
        mask_counts = Counter((k,w[:k]+w[k+1:]) for w in ws for k in range(len(w)))
        out[0]+=len(ws)*size
        out[1]+=sum(n*sizes[k] for k,n in width_counts.items())
        out[2]+=sum(n*exact[w] for w,n in exact_counts.items())
        out[3]+=sum(n*masks[k] for k,n in mask_counts.items())-sum(
            len(w)*n*exact[w] for w,n in exact_counts.items())
        size += len(ws)
        masks.update(mask_counts)
        exact.update(exact_counts)
        sizes.update(width_counts)
    return tuple(out)


def cells(rows):
    by_cell = defaultdict(list)
    for x in rows:
        width,role,_ = x.cell
        by_cell[width,role].append(x)
    return by_cell


def statistics(rows,orientation):
    tables = Counter()
    for x in rows:
        w,r,_ = x.cell
        if w>1:
            a,b = bridge.fragments(x,orientation)
            tables[w,r,bridge.fixed_sign(a,orientation),bridge.moving_sign(b,orientation)] += 1
    return tables


class JoinLaw:
    def __init__(self,stats,audit):
        self.counts = stats
        self.edges = defaultdict(Counter)
        self.totals = Counter()
        self.audit = audit
        for (w,r,_,v),n in stats.items():
            self.edges[w,r][v]+=n
            self.totals[w,r]+=n
        self.cache={}

    def weights(self,w,r,u,labels):
        key=(w,r,u,labels)
        found=self.cache.get(key)
        if found is not None:
            return found
        size=len(ALPHABET)
        stock=self.edges[w,r]
        n=self.totals[w,r]
        if self.audit:
            freqs = {v:Fraction(size*stock[v]+1,(n+1)*size) for v in labels}
            ratio = {v:(self.counts[w,r,u,v]+STRENGTH*f)/f for v,f in freqs.items()}
        else:
            ratio = {v:Fraction((n+1)*size*self.counts[w,r,u,v]+STRENGTH*(size*stock[v]+1),
                                size*stock[v]+1) for v in labels}
        d=lcm(*(x.denominator for x in ratio.values()))
        lookup={v:x.numerator*(d//x.denominator) for v,x in ratio.items()}
        q=gcd(*lookup.values())
        found={k:v//q for k,v in lookup.items()}
        assert all(v>0 for v in found.values())
        self.cache[key]=found
        return found


def draw_label(pools,weights,rng,audit):
    keys=sorted(k for k,v in pools.items() if v)
    mass=[len(pools[k])*weights[k] for k in keys]
    pick=rng.randrange(sum(mass))
    if audit:
        return keys[bisect_right(list(accumulate(mass)),pick)]
    for label,n in zip(keys,mass,strict=True):
        if pick<n:
            return label
        pick-=n
    raise AssertionError("ticket outside support")


def prepare(source,orientation,law):
    fixed, actual, edges = [],[],[]
    for x in source:
        a,b=bridge.fragments(x,orientation)
        fixed.append(a)
        actual.append(b)
        edges.append(bridge.fixed_sign(a,orientation))
    pools=defaultdict(list)
    for b in sorted(actual):
        pools[bridge.moving_sign(b,orientation)].append(b)
    labels=tuple(sorted(pools))
    w,r,_=source[0].cell
    weights = {u:law.weights(w,r,u,labels) for u in set(edges)}
    return fixed,actual,edges,pools,weights


def score(actual,edges,pools,weights,order,orientation,audit):
    remaining=Counter(actual)
    label_count=Counter({k:len(v) for k,v in pools.items()})
    left=len(actual)
    free,join=[],[]
    for i in order:
        a=actual[i]
        label=bridge.moving_sign(a,orientation)
        ws=weights[edges[i]]
        n=remaining[a]
        weighted=sum(label_count[k]*weight for k,weight in ws.items())
        assert n>0 and weighted>=ws[label]*n and left>=n
        if audit:
            free.append(log2(Fraction(n,left)))
            join.append(log2(Fraction(n*ws[label],weighted)))
        else:
            free.append(log2(n)-log2(left))
            join.append(log2(n*ws[label])-log2(weighted))
        remaining[a]-=1
        label_count[label]-=1
        left-=1
    assert left==remaining.total()==label_count.total()==0
    return fsum(free),fsum(join)


def assign(edges,pools,weights,order,rng,audit):
    stocks={k:list(v) for k,v in pools.items()}
    result=[None]*len(order)
    for i in order:
        k=draw_label(stocks,weights[edges[i]],rng,audit)
        values=stocks[k]
        result[i]=values.pop(rng.randrange(len(values)))
    assert all(not p for p in stocks.values())
    assert Counter(result)==Counter(x for z in pools.values() for x in z)
    return result


def projected(source,fixed,new,orientation):
    for x,a,b in zip(source,fixed,new,strict=True):
        if orientation=="TAIL_FIXED":
            a,b=b,a
        w,r,_=x.cell
        found=half.Slot(x.line,x.index,a,b,(w,r,a[-1]+b[0]))
        assert len(found.word)==w
        yield found


def frame(rows,audit):
    by_line=defaultdict(list)
    for x in sorted(rows,key=lambda v:(v.line,v.index)):
        by_line[x.line].append(x.word)
    return summarize_width(list(by_line.values()),audit)


def page_run(rows,law,orientation,key,audit,budget):
    n=len(rows)
    unswapped=[x for x in rows if x.cell[0]==1]
    prepared={}
    for (w,r),source in sorted(cells(rows).items()):
        if w>1:
            prepared[w,r]=(source,*prepare(source,orientation,law))
    recorded=frame(rows,audit)
    held_table=statistics(rows,orientation)
    native_scores=[]
    for (w,r),(source,_,actual,edges,pools,weights) in prepared.items():
        order=list(range(len(source)))
        rng_for("slot order",*key,w,r,-1).shuffle(order)
        native_scores.append(score(actual,edges,pools,weights,order,orientation,audit))
    bins={m:[] for m in MODELS}
    for j in range(DRAWS):
        budget()
        gen={m:list(unswapped) for m in MODELS}
        for (w,r),(source,fixed,actual,edges,pools,weights) in prepared.items():
            order=list(range(len(source)))
            rng_for("slot order",*key,w,r,j).shuffle(order)
            neutral = {u:{v:1 for v in pools} for u in weights}
            for m,used in zip(MODELS,(neutral,weights),strict=True):
                assigned=assign(edges,pools,used,order,rng_for("ticket",*key,w,r,j),audit)
                gen[m].extend(projected(source,fixed,assigned,orientation))
        for m,group in gen.items():
            assert len(group)==len(rows)
            tally=frame(group,audit)
            assert tally[:2]==recorded[:2]
            table=statistics(group,orientation)
            delta=table-held_table
            missing=held_table-table
            assert delta.total()==missing.total()
            digest=sha256(encode(sorted((x.line,x.index,x.word) for x in group))).hexdigest()
            bins[m].append((tally[2],tally[3],delta.total(),digest))
    scores=[fsum(a) for a in zip(*native_scores,strict=True)] if native_scores else [0.,0.]
    return dict(n=n,observed=recorded,score=scores,cohorts=bins,
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def support(book,orientation,law):
    active=0
    for rows in book.values():
        for (w,r),source in cells(rows).items():
            if w<=1:
                continue
            _,_,edges,_,weights=prepare(source,orientation,law)
            active+=sum(len(set(weights[u].values()))>1 for u in edges)
    return active


def interval(values,seed,audit,margin):
    q=partition.effects.effect(values,seed,audit)[0]
    b=(q["mean"],*q["deletion"],*q["range"])
    return q | dict(positive=min(q["mean"],q["deletion"][0])>margin and q["range"][0]>0,
                    equivalent=max(map(abs,b))<margin,
                    negative=max(q["mean"],q["deletion"][1])<-margin and q["range"][1]<0)


def comparison(ledger,seed,audit):
    def total(ps,i):
        return sum(p["observed"][i] for p in ps.values())
    lengths={g:sum(p["n"] for p in ps.values()) for g,ps in ledger.items()}
    scores={g:fsum(p["score"][1]-p["score"][0] for p in ps.values())/lengths[g]
            for g,ps in ledger.items() if lengths[g]}
    table={}
    for m in MODELS:
        table[m]={g:sum(z[2] for p in ps.values() for z in p["cohorts"][m])/(DRAWS*lengths[g])
                  for g,ps in ledger.items() if lengths[g]}
    improvement={g:x-table["JOIN"][g] for g,x in table["FREE"].items()}
    endpoints={}
    for i,name in enumerate(("EXACT","NEAR")):
        denom={g:total(ps,i) for g,ps in ledger.items()}
        obs={g:Fraction(1000*total(ps,i+2),denom[g]) for g,ps in ledger.items() if denom[g]}
        endpoints[name]={}
        for j,m in enumerate(MODELS):
            rates={g:[Fraction(1000*sum(p["cohorts"][m][r][i] for p in ps.values()),denom[g])
                     for r in range(DRAWS)] for g,ps in ledger.items() if g in obs}
            u={g:sum(y)/DRAWS for g,y in rates.items()}
            effect=interval({g:float(x-u[g]) for g,x in obs.items()},
                            seed+3+2*i+j,audit,(1,5)[i])
            observed=float(sum(obs.values())/len(obs))
            generated=[float(sum(v[r] for v in rates.values())/len(rates)) for r in range(DRAWS)]
            endpoints[name][m]=effect | dict(
                observed=observed,expected=float(sum(u.values())/len(u)),cohort_range=[min(generated),max(generated)])
    return dict(score=interval(scores,seed,audit,.02),join_table_gain=interval(improvement,seed+1,audit,.01),
                join_table_error={m:fsum(x.values())/len(x) for m,x in table.items()},rates=endpoints)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    geometry, views = {},{}
    for view in VIEWS:
        src=entries[view]
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for l,r in sorted(src.items()):
            g=r["group"]
            assert r["fold"]==fold_of.setdefault(g,r["fold"])
            groups[g][r["page"]].extend(half.span(l,r["tokens"]))
        fit_by_fold={}
        role_ledgers={}
        for ori in ORIENTATIONS:
            active={}
            counts={g:Counter() for g in groups}
            for g,ps in groups.items():
                for xs in ps.values():
                    counts[g].update(statistics(xs,ori))
            fit_by_fold[ori]={}
            for f in sorted(set(fold_of.values())):
                stock=Counter()
                for g in groups:
                    if fold_of[g]!=f:
                        stock.update(counts[g])
                law=JoinLaw(stock,audit)
                fit_by_fold[ori][f]=law
                for g,b in groups.items():
                    if fold_of[g]==f:
                        active[g]=support(b,ori,law)
                checkpoint(dict(view=view,ori=ori,stage="OFF_FOLD_STOCK",fold=f,fit=stock.total()))
            assert active.keys()==groups.keys()
            n=sum(active.values())
            ng=sum(v>0 for v in active.values())
            role_ledgers[ori]=dict(n=n,groups=ng,passes=n>=200 and ng>=25,by_group=active)
            checkpoint(dict(view=view,ori=ori,stage="MIDPOINT_PREDICTIVE_SUPPORT",slots=n,groups=ng))
        views[view]=dict(lines=len(src),groups=len(groups),support=role_ledgers)
        geometry[view]=groups,fold_of,fit_by_fold
    prefix="PREDICTED_MIDPOINT_PAIRING_"
    if not all(z["passes"] for x in views.values() for z in x["support"].values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    flags={}
    for vi,(v,(groups,fold_of,fit_by_fold)) in enumerate(geometry.items()):
        for oi,ori in enumerate(ORIENTATIONS):
            ledger={}
            for g,ps in groups.items():
                law=fit_by_fold[ori][fold_of[g]]
                ledger[g]={p:page_run(rows,law,ori,(v,g,p,ori),audit,budget) for p,rows in ps.items()}
                checkpoint(dict(view=v,ori=ori,stage="GROUP_MIDPOINT_COHORTS",group=g,pages=len(ps),
                                draws=DRAWS))
            stats=comparison(ledger,1938000+100*vi+20*oi,audit)
            views[v][ori]=dict(ledger=ledger,comparison=stats)
            flags[v,ori]=[stats["score"]["positive"],stats["join_table_gain"]["positive"],
                all(x["JOIN"]["equivalent"] for x in stats["rates"].values())]
    outcome="JOINT_PASS" if all(all(z) for z in flags.values()) else "OPEN"
    return dict(outcome=prefix+outcome,views=views,source_policy_counts=policy,cohorts=DRAWS)


def qualify():
    toy = [x for l,w in (("l1",["aa","abc","aac","abc"]),("l2",["abc","aaa","aa","a"]),
                          ("l3",["z","bba","bca","a"])) for x in half.span(l,w)]
    expected=near.exact_observed(toy,True)
    actual=(half.observed(toy)[0][0],expected[0][0],expected[2][0],expected[1][0])
    assert frame(toy,False)==frame(toy,True)==actual
    joined={}
    for a in (False,True):
        trained=Counter({(2,1,"a","b"):4,(2,1,"b","a"):4})
        law=JoinLaw(trained,a)
        weights={u:law.weights(2,1,u,("a","b")) for u in ("a","b")}
        assert weights["a"]["b"]>weights["a"]["a"] and weights["b"]["a"]>weights["b"]["b"]
        if a:
            assert weights==joined
        joined=weights
    # Score every distinct assignment of a multiset and check its total probability.
    words=("aa","aa","ba")
    z=("a","b","a")
    stock={"a":["aa","aa"],"b":["ba"]}
    seen = {x:score(x,z,stock,joined,[0,1,2],"HEAD_FIXED",True)
            for x in set(permutations(words))}
    assert all(abs(fsum(2**p[i] for p in seen.values())-1)<1e-12 for i in range(2))
    # Neutral row leaves the complete score unchanged.
    untouched={x:{"a":1,"b":1} for x in z}
    assert len(set(score(words,z,stock,untouched,[0,1,2],"HEAD_FIXED",True)))==1


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ALPHABET)}
    for row,split,folds in markers.fixture():
        words=["aaabaa","aabaaa","aaabaa","aabaaa","aaabaa","aabaaa"]
        units=[["A"+code[c] for c in w] for w in words]
        spans=[[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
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
        assert all(v[o]['comparison']['score']['positive'] and v[o]['comparison']['join_table_gain']['positive']
                   for v in result['views'].values() for o in ORIENTATIONS)
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['full assignment normalization and duplicate counts','exact near and equality counts',
                'off-fold planted comparative gain','both full-size invented phases']))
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
