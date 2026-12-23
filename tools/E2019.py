"""Compare observed edit triangles with the requirement of a three-form seed."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2010 as control, E2013 as invented

base,page,encode,ref,markers=control.base,control.page,control.encode,control.ref,control.markers
SOURCE,VIEWS,Q=control.SOURCE,control.VIEWS,control.Q
LABELS=control.LABELS
REG="data/metadata/E2019_registration.json"
PROTOCOL="experiments/E2019_MATCHED_NEAR_TRIANGLES_PROTOCOL.md"
CODE="tools/E2019.py"
OUT="results/E2019"
HARD_SECONDS=600
MARGIN=F(1,10)
SCALE=70
WEIGHT=99
AREA=Q**2
ROLE_PAIRS=tuple(combinations(range(3),2))


def dot(a,b):
    if len(a)>len(b):
        a,b=b,a
    return sum(x*b.get(k,0) for k,x in a.items())


def aligned_triples(a,b,c,audit):
    x,y,z=a.total(),b.total(),c.total()
    if audit:
        return sum(p*q*(z-c[l]-c[k]) for l,p in a.items() for k,q in b.items() if l!=k)
    overlap=sum(p*b[l]*c[l] for l,p in a.items())
    return x*y*z-dot(a,b)*z-dot(a,c)*y-dot(b,c)*x+2*overlap


def weighted_projection(a,b,m,z,audit):
    if audit:
        return sum(u*v*(z-m[j]-m[k]) for j,u in a.items() for k,v in b.items() if j!=k)
    x,y=a.total(),b.total()
    same=0
    for l,u in a.items():
        same+=u*b[l]*m[l]
    return (x*y-dot(a,b))*z-y*dot(a,m)-x*dot(b,m)+2*same


def index_slots(rows):
    sizes=[Counter() for _ in range(3)]
    words=[defaultdict(Counter) for _ in range(3)]
    for r in rows:
        role=r.cell[1]
        sizes[role][r.line]+=1
        words[role][r.word][r.line]+=1
    assert sum(x.total() for x in sizes)==len(rows)
    return sizes,words


def graph_links(graph):
    return {word:set(graph.neighbors[0].get(word,()))|set(graph.neighbors[1].get(word,()))
            for word in graph.neighbors[0].keys()|graph.neighbors[1].keys()}


def triangle_count(words, links, audit):
    total=0
    r,s,t=(2,1,0) if audit else (0,1,2)
    first,middle,last=words[r],words[s],words[t]
    for a,by_a in first.items():
        adj=links.get(a,set())
        for b in adj&middle.keys():
            shared=adj&links[b]&last.keys()
            by_b=middle[b]
            for c in shared:
                total+=aligned_triples(by_a,by_b,last[c],audit)
    return total


def projection(words,sizes,graph,audit):
    observed=[0,0,0]
    for r,s in ROLE_PAIRS:
        missing=sizes[3-r-s]
        z=missing.total()
        left,right=words[r],words[s]
        observed[0]+=sum(weighted_projection(left[w],right[w],missing,z,audit)
                         for w in left.keys()&right.keys())
        for j,adj in enumerate(graph.neighbors,1):
            for a,x in left.items():
                observed[j]+=sum(weighted_projection(x,right[b],missing,z,audit)
                                 for b in adj.get(a,()) if b in right)
    return observed


def score_part(target,donors,fit,graphs,links,audit,budget):
    sizes,words=index_slots(target)
    if audit:
        old=sum(x*y for i,j in ROLE_PAIRS for k,x in sizes[i].items()
                for l,y in sizes[j].items() if k!=l)
    else:
        old=sum(sizes[i].total()*sizes[j].total()-dot(sizes[i],sizes[j]) for i,j in ROLE_PAIRS)
    n=aligned_triples(*sizes,audit)
    assert 0<=old and 0<=n
    out=dict(cross_role_anchor=old,triples=n,familiar=len(target),
             geometry_sha=sha256(encode([[(x.line,x.index,x.cell[1]) for x in roster]
                                          for roster in (target,donors)])).hexdigest())
    if not n:
        return out
    assert all(weighted_projection(sizes[r],sizes[s],sizes[3-r-s],
                                   sizes[3-r-s].total(),audit)==n for r,s in ROLE_PAIRS)
    probabilities=ref.local_profiles(donors,fit,(0,1,2),audit)
    q={r:control.bound.fitpack.integer_law(p,audit) for r,p in probabilities.items()}
    common={w:min(p[w] for p in q.values()) for w in fit.familiar}
    b=sum(common.values())
    forms={}
    for label in LABELS:
        graph=graphs[label]
        observed=projection(words,sizes,graph,audit)
        pair_laws=[control.reference.event_masses(q[r],q[s],graph,audit) for r,s in ROLE_PAIRS]
        expected=[n*sum(p[i] for p in pair_laws) for i in range(3)]
        common_products=control.reference.event_masses(common,common,graph,audit)
        t=triangle_count(words,links[label],audit)
        assert sum(observed)<=3*n and sum(expected)<=3*n*AREA and sum(common_products)<=b*b
        assert 0<=3*t<=sum(observed[1:])
        forms[label]=dict(observed=observed,expected=expected,common=common_products,triangles=t)
        budget()
    for term in ("observed","expected","common"):
        assert forms[LABELS[0]][term][0]==forms[LABELS[1]][term][0]
    return out|dict(mass=b,forms=forms)


def signed(v):
    e,s,i=v
    return SCALE*(s+i)-WEIGHT*e


def group_atoms(parts,label):
    eligible=[p for p in parts if p["triples"]]
    n=sum(p["triples"] for p in eligible)
    result=dict(n=n)
    if not n:
        return result
    lifted=cap=t=0
    for p in eligible:
        f=p["forms"][label]
        lifted+=AREA*signed(f["observed"])-signed(f["expected"])
        cap+=3*p["triples"]*max(0,-signed(f["common"]))
        t+=f["triangles"]
    d=F(lifted-cap,3*n*SCALE*AREA)
    b=F(sum(p["triples"]*p["mass"] for p in eligible),n*Q)
    return result|dict(d=str(d),b=str(b),t=str(F(t,n)),observed_triangles=t,
                       lifted=lifted,cap=cap)


def point(columns):
    d,b,t=columns
    floor=F(9,2)*max(F(0),d)**2/b if b else F(0)
    return floor,1000*(floor-t)


def interval(raw,seed,audit,budget):
    data=[tuple(F(p[k]) for k in ("d","b","t")) for _,p in sorted(raw.items())]
    n=len(data)
    totals=[sum(col) for col in zip(*data,strict=True)]
    main=[c/n for c in totals]
    floor,mean=point(main)
    omissions=[point([(s-x)/(n-1) for s,x in zip(totals,row,strict=True)])[1] for row in data]
    draws=[]
    rng=Random(seed)
    for j in range(2000):
        choice=[int(rng.random()*n) for _ in range(n)] if audit else rng.choices(range(n),k=n)
        reps=Counter(choice)
        new=[sum(data[i][c]*weight for i,weight in reps.items())/n for c in range(3)]
        draws.append(point(new)[1])
        if j%100==99:
            budget()
    draws.sort()
    lo,hi=draws[50],draws[1949]
    low_delete,high_delete=min(omissions),max(omissions)
    return dict(mean=float(mean),mean_exact=str(mean),range=list(map(float,(lo,hi))),
                deletion=list(map(float,(low_delete,high_delete))),
                excluded=min(mean,low_delete)>MARGIN and lo>0,
                pair_excess_per_thousand=float(1000*main[0]),b=float(main[1]),
                triangle_per_thousand=float(1000*main[2]),required_per_thousand=float(1000*floor))


def describe(ledger,seed,audit,budget):
    parts={g:[r for page in pages.values() for r in page["parts"]] for g,pages in ledger.items()}
    totals={g:sum(p["triples"] for p in x) for g,x in parts.items()}
    support=dict(n=sum(totals.values()),groups=sum(x>0 for x in totals.values()),
                 cross_role_anchor=[sum(p["cross_role_anchor"] for x in parts.values() for p in x),
                  sum(any(p["cross_role_anchor"] for p in x) for x in parts.values())])
    support["passes"]=support["n"]>=5000 and support["groups"]>=20
    out=dict(ledger=ledger,support=support,decision="UNASSESSABLE")
    if not support["passes"]:
        return out
    results={}
    for i,label in enumerate(LABELS):
        by_group={g:group_atoms(x,label) for g,x in parts.items() if totals[g]}
        est=interval(by_group,seed+i,audit,budget)
        results[label]=dict(by_group=by_group,effect=est)
    excluded=all(x["effect"]["excluded"] for x in results.values())
    return out|dict(results=results,decision="THREE_FORMS_EXCLUDED" if excluded else "OPEN")


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for idx,v in enumerate(VIEWS):
        canonical,inverse={},{}
        folios=defaultdict(lambda:defaultdict(list))
        for locus,r in sorted(entries[v].items()):
            control.remember(zip(r["tokens"],r["units"],strict=True),canonical,inverse)
            folios[r["group"]][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        alphabet={u:chr(0xe000+i) for i,u in enumerate(sorted({c for w in canonical.values() for c in w}))}
        ledger={}
        for f in sorted({folds[g] for g in folios}):
            fit=ref.hidden.WidthFit([r for g,b in folios.items() if folds[g]!=f
                                     for rows in b.values() for r in rows])
            graphs,status=control.graph_pair(fit.familiar,canonical,alphabet,audit)
            links={name:graph_links(graphs[name]) for name in LABELS}
            checkpoint(dict(view=v,stage="FIT_AND_GRAPHS",fold=f,**status))
            for g,pages in sorted(folios.items()):
                if folds[g]!=f:
                    continue
                ledger[g]={}
                for p,rows in sorted(pages.items()):
                    frame=ref.parity.divide(rows,audit)
                    fam=[[r for r in side if r.word in fit.familiar] for side in frame] if frame else []
                    ledger[g][p]=dict(original_slots=len(rows),
                        parts=[score_part(t,fam[1-i],fit,graphs,links,audit,budget) for i,t in enumerate(fam)])
                checkpoint(dict(view=v,stage="TRIANGLE_COUNTS",fold=f,group=g,pages=len(pages)))
                budget()
        views[v]=describe(ledger,2019000+idx*100,audit,budget)
    if not owned:
        pages=[r for x in views.values() for p in x["ledger"].values() for r in p.values()]
        assert len(pages)==183 and sum(len(p["parts"]) for p in pages)==252
        assert [views[v]["support"]["cross_role_anchor"] for v in VIEWS]==[[30633,30],[220169,42]]
    return dict(views=views,quanta=Q,source_policy_counts=policy,protected_access=False,
                outcome="/".join(views[v]["decision"] for v in VIEWS))


def qualify():
    for p in range(31):
        for q in range(31-p):
            r=30-p-q
            e=p*p+q*q+r*r
            tri=6*p*q*r
            assert tri*70>=max(0,70*30**2-(70+99)*e)*30
            assert 9*tri<=2*30**3
    b=F(1)
    d=F(2-F(99,70),6)
    floor,gap=point((d,b,F(2,9)))
    assert 0<floor<F(2,9) and gap<0
    assert point((F(1,10),b,F(0)))[1]==45
    assert point((-F(1,10),b,F(0)))==(0,0)
    r=[x for i,w in enumerate((["aaa","aba","aca"],["aba","aca","aaa"],
                                ["aca","aaa","aba"],["aab","abb","aaa"],
                                ["baa","bac","bab","aca"]),1)
       for x in ref.half.span(f"f1r.{i}",w)]
    sizes,words=index_slots(r)
    slots=[[x for x in r if x.cell[1]==j] for j in range(3)]
    triples=[(a,b,c) for a,b,c in product(*slots) if len({a.line,b.line,c.line})==3]
    for audit in (False,True):
        graph=ref.Graph({x.word for x in r},audit)
        tags={frozenset(e):j for j,bag in enumerate(graph.edges,1) for e in bag}
        counts=[0,0,0]
        tri=0
        for t in triples:
            seen=[]
            for a,b in combinations(t,2):
                value=0 if a.word==b.word else tags.get(frozenset((a.word,b.word)))
                if value is not None:
                    counts[value]+=1
                seen.append(value)
            tri+=all(x in (1,2) for x in seen)
        assert len(triples)==aligned_triples(*sizes,audit)
        assert counts==projection(words,sizes,graph,audit)
        assert 0<tri==triangle_count(words,graph_links(graph),audit)


def fixture():
    yield from invented.fixture()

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
        assert all(v['support']['passes'] for v in result['views'].values())
        assert not result['protected_access']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact line-collision and explicit-slot checks', '496 exact emission shape constraints',
                'known feasible seed mixture and positive violation', 'two full invented analyses']))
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
