"""Test local midpoint association across disjoint line panels."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, gcd, lcm
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1938 as stable

bridge, half, near = stable.bridge, stable.half, stable.near
base, page, encode = stable.base, stable.page, stable.encode
markers = stable.markers
SOURCE = stable.SOURCE
OUT = "results/E1939"
REG = "data/metadata/E1939_registration.json"
PROTOCOL = "experiments/E1939_LOCAL_MIDPOINT_PAIRING_PROTOCOL.md"
CODE = "tools/E1939.py"
MODELS = ("GLOBAL", "LOCAL_SEPARATE", "LOCAL_JOINT")
VIEWS, ORIENTATIONS = stable.VIEWS, stable.ORIENTATIONS
DRAWS, ALPHABET, K = stable.DRAWS, stable.ALPHABET, stable.STRENGTH


def divide(rows,audit):
    offsets={x.line:int(x.line.rsplit(".",1)[1]) for x in rows}
    if audit:
        a,b=[[x for x in rows if offsets[x.line]%2==i] for i in (0,1)]
    else:
        a,b=[],[]
        sides=(a,b)
        for x in rows:
            sides[offsets[x.line]%2].append(x)
    assert not ({x.line for x in a}&{x.line for x in b})
    if min(len({x.line for x in s}) for s in (a,b))<2:
        return ()
    assert len(a)+len(b)==len(rows)
    return a,b


class LocalLaw:
    def __init__(self,global_law,donors,audit):
        self.global_law=global_law
        self.donors=donors
        self.audit=audit
        self.left,self.right,self.total=Counter(),Counter(),Counter()
        for (w,r,u,v),n in donors.items():
            self.left[w,r,u]+=n
            self.right[w,r,v]+=n
            self.total[w,r]+=n
        self.group_left=Counter()
        for (w,r,u,v),n in global_law.counts.items():
            self.group_left[w,r,u]+=n
        self.lookup={}

    def weights(self,w,r,u,labels):
        key=w,r,u,labels
        if key in self.lookup:
            return self.lookup[key]
        old=self.global_law
        ref=old.weights(w,r,u,labels)
        n_left=self.left[w,r,u]
        chosen=[ref,ref,ref]
        if n_left:
            n=self.total[w,r]
            k=len(ALPHABET)
            sizes={v:k*old.edges[w,r][v]+1 for v in labels}
            common=(old.totals[w,r]+1)*k
            global_row=self.group_left[w,r,u]
            chosen=[ref]
            for mode in ("LOCAL_SEPARATE","LOCAL_JOINT"):
                vals={}
                for v in labels:
                    local=self.donors[w,r,u,v] if mode=="LOCAL_JOINT" else (
                        Fraction(n_left*self.right[w,r,v],n))
                    if self.audit:
                        marginal=Fraction(sizes[v],common)
                        relative=(old.counts[w,r,u,v]+K*marginal)/(global_row+K)
                        vals[v]=(local+K*relative)/marginal
                    else:
                        q=Fraction(old.counts[w,r,u,v]*common+K*sizes[v],common*(global_row+K))
                        vals[v]=(local+K*q)*Fraction(common,sizes[v])
                d=lcm(*(p.denominator for p in vals.values()))
                values={v:p.numerator*(d//p.denominator) for v,p in vals.items()}
                cut=gcd(*values.values())
                chosen.append({v:p//cut for v,p in values.items()})
        assert all(set(p)==set(labels) and min(p.values())>0 for p in chosen)
        self.lookup[key]=tuple(chosen)
        return self.lookup[key]


def prepare(rows,orientation,law):
    prepared={}
    for (w,r),source in sorted(stable.cells(rows).items()):
        if w==1:
            continue
        # Stable preparation constructs the same two observed stocks and slot list.
        fixed,actual,edges,pools,_=stable.prepare(source,orientation,law.global_law)
        by_edge={u:law.weights(w,r,u,tuple(sorted(pools))) for u in set(edges)}
        weights=[{u:a[i] for u,a in by_edge.items()} for i in range(len(MODELS))]
        prepared[w,r]=(source,fixed,actual,edges,pools,weights)
    return prepared


def nontrivial(pack):
    n=0
    for _,_,_,edges,_,(_,a,b) in pack.values():
        n+=sum(a[u]!=b[u] for u in edges)
    return n


def panel_run(rows,affinity,orientation,key,audit,budget):
    prepared=prepare(rows,orientation,affinity)
    observed=stable.frame(rows,audit)
    observed_midpoint=stable.statistics(rows,orientation)
    immutable=[x for x in rows if x.cell[0]==1]
    bits=[[] for _ in MODELS]
    for (w,r),(source,_,actual,edges,pools,weights) in prepared.items():
        order=list(range(len(source)))
        stable.rng_for("local score order",*key,w,r,-1).shuffle(order)
        for i,used in enumerate(weights):
            _,q=stable.score(actual,edges,pools,used,order,orientation,audit)
            bits[i].append(q)
    generated={m:[] for m in MODELS}
    for j in range(DRAWS):
        budget()
        output=[list(immutable) for _ in MODELS]
        for (w,r),(source,fixed,actual,edges,pools,weights) in prepared.items():
            order=list(range(len(source)))
            stable.rng_for("local slot order",*key,w,r,j).shuffle(order)
            for new,used in zip(output,weights,strict=True):
                rng=stable.rng_for("local ticket",*key,w,r,j)
                placed=stable.assign(edges,pools,used,order,rng,audit)
                new.extend(stable.projected(source,fixed,placed,orientation))
        for m,new in zip(MODELS,output,strict=True):
            assert len(new)==len(rows)
            z=stable.frame(new,audit)
            assert z[:2]==observed[:2]
            numeric=stable.statistics(new,orientation)
            extra=(numeric-observed_midpoint).total()
            assert extra==(observed_midpoint-numeric).total()
            signature=sha256(encode(sorted((x.line,x.index,x.word) for x in new))).hexdigest()
            generated[m].append([*z[2:],extra,signature])
    return dict(n=len(rows),lines=sorted({x.line for x in rows}),observed=observed,
                score=list(map(fsum,bits)),cohorts=generated,
                stocks=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def comparison(ledger,seed,audit):
    def nrows(pages):
        return sum(x["n"] for x in pages.values())
    groups={g:nrows(ps) for g,ps in ledger.items()}
    deltas={}
    for j,m in enumerate(MODELS[:-1]):
        d={g:fsum(p["score"][2]-p["score"][j] for p in ps.values())/groups[g] for g,ps in ledger.items()}
        deltas[m]=stable.interval(d,seed+j,audit,.02)
    errs={m:{g:sum(z[2] for p in ps.values() for z in p["cohorts"][m])/(groups[g]*DRAWS)
             for g,ps in ledger.items()} for m in MODELS}
    rates={}
    for i,end in enumerate(("EXACT","NEAR")):
        n={g:sum(p["observed"][i] for p in ps.values()) for g,ps in ledger.items()}
        actual={g:Fraction(1000*sum(p["observed"][i+2] for p in ps.values()),n[g])
                for g,ps in ledger.items() if n[g]}
        rates[end]={}
        for j,m in enumerate(MODELS):
            sim={g:[Fraction(1000*sum(p["cohorts"][m][t][i] for p in ps.values()),n[g])
                    for t in range(DRAWS)] for g,ps in ledger.items() if n[g]}
            expected={g:sum(x)/DRAWS for g,x in sim.items()}
            d={g:float(x-expected[g]) for g,x in actual.items()}
            bands=[float(sum(r[t] for r in sim.values())/len(sim)) for t in range(DRAWS)]
            rates[end][m]=stable.interval(d,seed+5+3*i+j,audit,(1,5)[i]) | dict(
                observed=float(sum(actual.values())/len(actual)),
                expected=float(sum(expected.values())/len(expected)),
                cohort_range=[min(bands),max(bands)])
    return dict(score=deltas,join_error={m:fsum(p.values())/len(p) for m,p in errs.items()},rates=rates)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    prepared,views={},{}
    for view in VIEWS:
        src=entries[view]
        book=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for l,r in sorted(src.items()):
            g=r["group"]
            assert fold_of.setdefault(g,r["fold"])==r["fold"]
            book[g][r["page"]].extend(half.span(l,r["tokens"]))
        halves={}
        exclusions={}
        for g,pg in book.items():
            halves[g]={}
            exclusions[g]={}
            for p,rows in pg.items():
                parts=divide(rows,audit)
                if parts:
                    halves[g][p]=parts
                else:
                    exclusions[g][p]=len({x.line for x in rows})
        payload={}
        evidence={}
        for ori in ORIENTATIONS:
            global_counts={g:Counter() for g in book}
            for g,pages in book.items():
                for rows in pages.values():
                    global_counts[g].update(stable.statistics(rows,ori))
            fitted={}
            for f in sorted(set(fold_of.values())):
                budget()
                stock=Counter()
                for g,c in global_counts.items():
                    if fold_of[g]!=f:
                        stock.update(c)
                fitted[f]=stable.JoinLaw(stock,audit)
                checkpoint(dict(view=view,orientation=ori,stage="OUTER_JOIN_FIT",fold=f,slots=stock.total()))
            panel_laws={}
            active=Counter()
            for g,pg in halves.items():
                for p,parts in pg.items():
                    for i,rows in enumerate(parts):
                        donor=parts[1-i]
                        assert {x.line for x in rows}.isdisjoint(x.line for x in donor)
                        counts=stable.statistics(donor,ori)
                        law=LocalLaw(fitted[fold_of[g]],counts,audit)
                        panel_laws[g,p,i]=law
                        active[g]+=nontrivial(prepare(rows,ori,law))
            ng=sum(x>0 for x in active.values())
            evidence[ori]=dict(active_slots=active.total(),active_groups=ng,
                               passes=active.total()>=200 and ng>=25,groups=dict(active))
            checkpoint(dict(view=view,orientation=ori,stage="LOCAL_PAIRING_SUPPORT",slots=active.total(),groups=ng))
            payload[ori]=panel_laws
        views[view]=dict(support=evidence,lines=len(src),groups=len(book),
            eligible=sum(len(b) for b in halves.values()),excluded_pages=exclusions)
        prepared[view]=halves,payload
    prefix="LOCAL_MIDPOINT_PAIRING_"
    if not all(x["passes"] for z in views.values() for x in z["support"].values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    scores,calibrations=[],[]
    for vi,(view,(halves,payload)) in enumerate(prepared.items()):
        for oi,ori in enumerate(ORIENTATIONS):
            out={}
            for g,pages in halves.items():
                if not pages:
                    continue
                ledger={}
                for p,parts in pages.items():
                    for i,rows in enumerate(parts):
                        expect=payload[ori][g,p,i]
                        d=panel_run(rows,expect,ori,(view,g,p,i,ori),audit,budget)
                        d["donor_lines"]=sorted({x.line for x in parts[1-i]})
                        ledger[p+":"+str(i)]=d
                out[g]=ledger
                checkpoint(dict(view=view,orientation=ori,group=g,stage="HELD_LOCAL_PAGE_DRAWS",
                                sides=len(ledger),cohorts=DRAWS))
            compare=comparison(out,1939000+100*vi+20*oi,audit)
            scores.extend(x["positive"] for x in compare["score"].values())
            calibrations.extend(x["LOCAL_JOINT"]["equivalent"] for x in compare["rates"].values())
            views[view][ori]=dict(ledger=out,comparison=compare)
    suffix="JOINT_PASS" if all(scores) and all(calibrations) else (
        "LOCAL_SCORE_ONLY" if all(scores) else "OPEN")
    return dict(outcome=prefix+suffix,views=views,source_policy_counts=policy,cohorts=DRAWS)


def qualify():
    seq = [x for i in range(1,9) for x in half.span("f1r."+str(i),["aaabaa","aabaaa","aabaaa"])]
    assert divide(seq,False)==divide(seq,True)
    assert divide(seq[:3],True)==()
    global_stock=Counter({(6,1,"a","a"):40,(6,1,"b","a"):40,(6,1,"a","b"):40,(6,1,"b","b"):40})
    donors=Counter({(6,1,"a","b"):50,(6,1,"b","a"):50})
    out=[]
    for audit in (False,True):
        model=LocalLaw(stable.JoinLaw(global_stock,audit),donors,audit)
        choices=model.weights(6,1,"a",("a","b"))
        assert choices[0]==choices[1] and choices[2]["b"]>choices[2]["a"]
        absent=model.weights(6,1,"c",("a","b"))
        assert absent[0]==absent[1]==absent[2]
        assert donors.total()==model.total[6,1]==100
        for u in ("a","b"):
            assert sum(Fraction(model.left[6,1,u]*model.right[6,1,v],100) for v in ("a","b"))==50
        out.append(choices)
    assert out[0]==out[1]


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ALPHABET)}
    seen=defaultdict(dict)
    for row,split,folds in markers.fixture():
        p=row["locus_id"].rsplit(".",1)[0]
        original=row["locus_id"]
        ordinal=seen[p].setdefault(original,len(seen[p])+1)
        variant=sha256(p.encode()).digest()[0]%2
        words=["aaabaa","aabaaa"]*3 if variant else ["aaaaaa","aabbaa"]*3
        units=[["A"+code[c] for c in w] for w in words]
        spans=[[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(locus_id=f'{p}.{ordinal}',tokens=words,units=units,spans=spans),split,folds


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
        assert all(s['positive'] for v in result['views'].values() for o in ORIENTATIONS
                   for s in v[o]['comparison']['score'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['disjoint original line parities','exact matched local marginals and backoff',
                'known local pairing contrast','both full-size invented phases']))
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
