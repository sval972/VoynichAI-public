"""Two necessary predictions for assignments of one-edit pairs to different line roles."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1990 as words
from tools import E1985 as centered

ref, base, page, encode, markers = words.ref, words.base, words.page, words.encode, words.markers
SOURCE, VIEWS, LAWS = words.SOURCE, words.VIEWS, words.MODELS
Q, AREA = centered.Q, centered.Q**2
OUT = "results/E1992"
REG = "data/metadata/E1992_registration.json"
PROTOCOL = "experiments/E1992_NEAR_PAIR_ROLE_ORIENTATION_PROTOCOL.md"
CODE = "tools/E1992.py"
FAMILIES = ("ADDITIVE", "ODDS")
CATEGORIES = ("BOTH", "SUBSTITUTION", "INDEL")


def typed_graph(graph):
    return {(a,b): j for j, edges in enumerate(graph.edges) for u,v in edges
            for a,b in ((u,v),(v,u))}


def role_orientation(target, graph, typed, audit):
    lines = defaultdict(lambda: defaultdict(Counter))
    for x in target:
        lines[x.line][x.cell[1]][x.word] += 1
    if audit:
        result = defaultdict(Counter)
        for a,b in combinations(lines.values(),2):
            for i,j in product(a,b):
                if i == j:
                    continue
                r,s,left,right = (i,j,a[i],b[j]) if i < j else (j,i,b[j],a[i])
                c = result[r,s]
                for u,v in product(left,right):
                    if (u,v) in typed:
                        c[u,v] += left[u]*right[v]
        return dict(result)
    totals = defaultdict(Counter)
    for book in lines.values():
        for r,stock in book.items():
            totals[r].update(stock)
    result = {}
    empty = Counter()
    for r,s in combinations(sorted(totals),2):
        edge_counts = Counter()
        for u in totals[r]:
            for adj in graph.neighbors:
                for v in adj.get(u,()):
                    n = totals[r][u]*totals[s][v]
                    if n:
                        n -= sum(a.get(r,empty)[u]*a.get(s,empty)[v] for a in lines.values())
                        assert n >= 0
                        if n:
                            edge_counts[u,v] = n
        result[r,s] = edge_counts
    return result


def pair_products(profiles, r, s, u, v):
    return [(p[r][u]*p[s][v], p[r][v]*p[s][u]) for p in profiles]


def orient_counts(profiles, r, s, observed, graph, opportunities):
    rows = [dict(pairs=opportunities, near=0, signed=0, informative=0, zeros=[0,0],
                 absolute=[0,0], odds=[[0,0] for _ in LAWS]) for _ in graph.edges]
    for j, edges in enumerate(graph.edges):
        row = rows[j]
        for u,v in edges:
            values = pair_products(profiles,r,s,u,v)
            a,b = values[0]
            h = (a > b) - (a < b)
            for k,(p,m) in enumerate(values):
                row["absolute"][k] += h*(p-m)
            forward,backward = observed[u,v],observed[v,u]
            n = forward+backward
            if not n:
                continue
            row["near"] += n
            row["signed"] += h*(forward-backward)
            row["informative"] += n * abs(h)
            for k,(p,m) in enumerate(values):
                if p+m == 0:
                    row["zeros"][k] += n
                    continue
                top = h*(p-m)*AREA
                lo = top//(p+m)
                hi = -((-top)//(p+m))
                row["odds"][k][0] += lo*n
                row["odds"][k][1] += hi*n
        row["absolute"] = [n*opportunities for n in row["absolute"]]
        assert abs(row["signed"]) <= row["informative"] <= row["near"] <= opportunities
    return rows


def part(target,donors,fit,prior,graph,typed,audit):
    original = words.roles.role_counts(target,graph,audit)
    cross = {key:x for key,x in original.items() if key[0]!=key[1]}
    oriented = role_orientation(target,graph,typed,audit) if cross else {}
    active = {r for key in cross for r in key}
    profiles = (words.make_laws(donors,fit,prior,active,audit) if active else ())
    packed = [{r:centered.integer_law(p,audit) for r,p in laws.items()} for laws in profiles]
    out = []
    for (r,s),(n,exact,sub,indel) in cross.items():
        scores = orient_counts(packed,r,s,oriented.get((r,s),Counter()),graph,n)
        assert [x["near"] for x in scores] == [sub,indel]
        out.append(dict(roles=[r,s],pairs=n,exact=exact,scores=scores))
    return dict(familiar=len(target),all_pairs=sum(x[0] for x in original.values()),
                all_hits=[sum(x[j] for x in original.values()) for j in (1,2,3)],cross=out,
                geometry=sha256(encode([(x.line,x.index) for x in target])).hexdigest())


def group_totals(seq):
    cells = [a for p in seq for a in p["cross"]]
    n = sum(c["pairs"] for c in cells)
    if not n:
        return None
    summary = []
    for cat in (range(2),(0,),(1,)):
        rows = [c["scores"][j] for c in cells for j in cat]
        z = dict(signed=sum(a["signed"] for a in rows),near=sum(a["near"] for a in rows),
                 informative=sum(a["informative"] for a in rows))
        for key in ("zeros","absolute"):
            z[key] = [sum(a[key][i] for a in rows) for i in range(2)]
        z["odds"] = [[sum(a["odds"][i][side] for a in rows) for side in (0,1)] for i in range(2)]
        summary.append(z)
    return dict(pairs=n, exact=sum(c["exact"] for c in cells), values=summary)


def summarize(groups, seed, audit):
    rows = list(groups.values())
    support = dict(pairs=sum(r["pairs"] for r in rows), groups=len(rows),
                   informative=sum(r["values"][0]["informative"] for r in rows),
                   informative_groups=sum(r["values"][0]["informative"] > 0 for r in rows),
                   zeros=[sum(r["values"][0]["zeros"][i] for r in rows) for i in range(2)])
    support["passes"] = (support["pairs"] >= 5000 and support["groups"] >= 25
                         and support["informative"] >= 150 and support["informative_groups"] >= 20
                         and not any(support["zeros"]))
    result = dict(support=support)
    if not support["passes"]:
        return result
    effects = {}
    for j,cat in enumerate(CATEGORIES):
        effects[cat] = {}
        for k,law in enumerate(LAWS):
            values = defaultdict(dict)
            averages = defaultdict(list)
            for g,x in groups.items():
                m = F(1000, x["pairs"]*AREA)
                s = x["values"][j]
                obs = s["signed"]*AREA
                absolute = s["absolute"][k]
                lo,hi = s["odds"][k]
                values["SEPARATION"][g] = [m*(lo-absolute),m*(hi-absolute)]
                values["ADDITIVE"][g] = [m*(obs-absolute)]*2
                values["ODDS"][g] = [m*(obs-hi),m*(obs-lo)]
                for label,val in (("OBSERVED",obs),("ADDITIVE",absolute),("ODDS",F(lo+hi,2))):
                    averages[label].append(m*val)
            panels = {q:words.roles.statistic(by,seed+100*j+10*k+i,audit,1)
                      for i,(q,by) in enumerate(values.items())}
            panels["MEANS"] = {q:float(sum(by)/len(by)) for q,by in averages.items()}
            effects[cat][law] = panels
    return result | dict(effects=effects)


def decisions(views):
    result = {}
    for law in LAWS:
        arms = [x["effects"]["BOTH"][law] for x in views.values()]
        joint = "OPEN"
        equal = {k:all(z[k]["equivalent"] for z in arms) for k in FAMILIES}
        excluded = {k:all(z[k]["positive"] or z[k]["negative"] for z in arms) for k in FAMILIES}
        separated = all(z["SEPARATION"]["positive"] or z["SEPARATION"]["negative"] for z in arms)
        if not separated:
            joint = "PREDICTIONS_NOT_SEPARATED"
        elif excluded["ADDITIVE"] and excluded["ODDS"]:
            joint = "BOTH_EXCLUDED"
        else:
            for a,b in (("ADDITIVE","ODDS"),("ODDS","ADDITIVE")):
                if excluded[b]:
                    joint = a+"_ONLY_ADEQUATE" if equal[a] else b+"_EXCLUDED_RIVAL_OPEN"
        result[law] = dict(outcome=joint,separated=separated,equivalent=equal,excluded=excluded)
    return result


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,v in enumerate(VIEWS):
        groups = defaultdict(lambda:defaultdict(list))
        fold_of = {}
        for locus,r in sorted(entries[v].items()):
            group,fold = r["group"],r["fold"]
            assert fold_of.setdefault(group,fold)==fold
            groups[group][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        ledger = {}
        for f in sorted(set(fold_of.values())):
            fit = ref.hidden.WidthFit([r for g,b in groups.items() if fold_of[g]!=f
                                       for seq in b.values() for r in seq])
            prior = ref.local_profiles([],fit,{0,1,2},audit)
            graph = ref.Graph(fit.familiar,audit)
            typed = typed_graph(graph)
            for g,book in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                ledger[g] = {}
                for p,seq in book.items():
                    both = ref.parity.divide(seq,audit)
                    familiar = [[r for r in side if r.word in fit.familiar] for side in both] if both else []
                    ledger[g][p] = dict(status="SCORED" if both else "INSUFFICIENT_PARITY_LINES", parts=[
                        part(s,familiar[1-k],fit,prior,graph,typed,audit) for k,s in enumerate(familiar)])
                    budget()
                checkpoint(dict(view=v,group=g,stage="ROLE_ORIENTATION",pages=len(book)))
        records = {g:ref.full.all_parts(book) for g,book in ledger.items()}
        seq = [p for b in records.values() for p in b]
        table = {g:z for g,p in records.items() if (z:=group_totals(p)) is not None}
        total = dict(parts=len(seq),familiar=sum(p["familiar"] for p in seq),
                     pairs=sum(p["all_pairs"] for p in seq),
                     hits=[sum(p["all_hits"][k] for p in seq) for k in range(3)],
                     cross=sum(q["pairs"] for q in table.values()),
                     cross_hits=[sum(q["exact"] for q in table.values()),
                         *(sum(q["values"][j]["near"] for q in table.values()) for j in (1,2))])
        if not owned:
            a,b,c,_ = words.bounds.EXPECTED[v]
            assert [total[k] for k in ("familiar","pairs","hits")] == [a,b,c]
            assert total["cross"] == words.CROSS[v][0]
        views[v] = dict(ledger=ledger,total=total) | summarize(table,1992000+1000*i,audit)
    if not owned:
        assert sum(len(book) for v in views.values() for book in v["ledger"].values())==183
        assert sum(v["total"]["parts"] for v in views.values())==252
    qualified = all(v["support"]["passes"] for v in views.values())
    result = dict(views=views,source_policy_counts=policy,protected_access=False,quanta=AREA)
    if not qualified:
        return result | dict(outcome="UNASSESSABLE")
    rulings = decisions(views)
    return result | dict(outcome=rulings["FACTORED"]["outcome"],decisions=rulings)


def qualify():
    a = {"a":F(1,2),"b":F(1,4),"ccc":F(1,4)}
    b = {"a":F(1,4),"b":F(1,2),"ccc":F(1,4)}
    raw = {(u,v):a[u]*b[v] for u,v in product(a,b)}
    d = {"a":F(1,10),"b":F(1,10),"ccc":F(-1,5)}
    common = {key:p+d[key[0]]*d[key[1]] for key,p in raw.items()}
    adjustments = {("a","b"):F(4,100),("b","a"):F(1,100),("a","ccc"):F(-4,100),
                   ("b","ccc"):F(-1,100),("ccc","a"):F(-1,100),("ccc","b"):F(-4,100),
                   ("ccc","ccc"):F(5,100)}
    odds = {key:p+adjustments.get(key,0) for key,p in raw.items()}
    packed = [{0:centered.integer_law(a,False),1:centered.integer_law(b,True)}]*2
    graph = ref.Graph(a,False)
    assert graph.edges == ((("a","b"),), ())
    for label,law in (("ADDITIVE",common),("ODDS",odds),("BOTH",raw)):
        assert min(law.values()) >= 0 and sum(law.values())==1
        for u in a:
            assert sum(law[u,v] for v in b)==a[u]
            assert sum(law[v,u] for v in a)==b[u]
        den = 400
        counts = Counter({k:int(n*den) for k,n in law.items()})
        assert all(F(counts[k],den)==n for k,n in law.items())
        scores = orient_counts(packed,0,1,counts,graph,den)
        row = scores[0]
        obs = row["signed"]*AREA
        absolute = row["absolute"][0]
        lo,hi = row["odds"][0]
        assert (obs == absolute)==(label in ("ADDITIVE","BOTH"))
        assert (lo <= obs <= hi)==(label in ("ODDS","BOTH"))
        pooled = group_totals([dict(cross=[dict(pairs=den,exact=0,scores=scores)])])
        groups = {f'owned-g{g}':pooled for g in range(25)}
        both = summarize(groups,1992000,False)
        audit = summarize(groups,1992000,True)
        assert both==audit and both["support"]["passes"]
        want = label+"_ONLY_ADEQUATE" if label!="BOTH" else "PREDICTIONS_NOT_SEPARATED"
        assert all(x["outcome"]==want for x in decisions({"first":both,"second":audit}).values())
        swapped = [dict(p) for p in packed]
        for p in swapped:
            p[0],p[1] = p[1],p[0]
        reversed_row = orient_counts(swapped,0,1,Counter({(v,u):n for (u,v),n in counts.items()}),graph,den)[0]
        assert row==reversed_row
    tie = orient_counts([dict(p)|{1:p[0]} for p in packed],0,1,Counter({("a","b"):1}),graph,1)[0]
    assert tie["informative"]==tie["signed"]==0 and tie["zeros"]==[0,0]
    zeros = [dict(p)|{1:{"a":0,"b":0,"ccc":Q}} for p in packed]
    zero = orient_counts(zeros,0,1,Counter({("a","b"):1}),graph,1)[0]
    assert zero["zeros"]==[1,1]
    assert role_orientation([],graph,typed_graph(graph),False)=={}


def fixture():
    code = {g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ref.hidden.parity.ALPHABET)}
    early = ("aaaa","aaaa","aaao","aaaa","aaad")
    late = ("aaad","aaa","aaa","aaao","aaa")
    for row,split,folds in ref.hidden.fixture():
        line = row["source_line_start"]
        size = len(row["tokens"])
        words = [early[line%len(early)]] + [("aaao","aaa","aaad","aaaa")[(i+line)%4]
                                          for i in range(size-2)] + [late[line%len(late)]]
        units = [["A"+code[c] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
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
    base.write(out+'/started.json', dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path, 'xb') as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, out, audit, '0'*40, True)
        assert receipt['status'] == 'AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result["outcome"] != "UNASSESSABLE"
        assert set(result["decisions"])==set(LAWS)
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['two different fixed-marginal generators', 'relative odds and absolute difference separation',
                'orientation reversal, ties and zero denominators', 'group-level decisions on known rivals',
                'complete supported and independently counted invented phases']))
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
        print('PREFLIGHT_PASS', json.dumps(dict(phase_started=False)))
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
