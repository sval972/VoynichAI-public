"""Contrast role-only, q/y, and preceding-pair laws on complete held words."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1992 as pairs
from tools import E1995 as openings

ref, base, page, encode, markers = pairs.ref,pairs.base,pairs.page,pairs.encode,pairs.markers
roles, packing = pairs.words.roles, pairs.centered
SOURCE,VIEWS,Q = pairs.SOURCE,pairs.VIEWS,pairs.Q
OUT = "results/E1996"
REG = "data/metadata/E1996_registration.json"
PROTOCOL = "experiments/E1996_PREDECESSOR_ORIENTATION_PROTOCOL.md"
CODE = "tools/E1996.py"
MODELS = ("BASE","QY","PAIR")
TYPES = ("SUBSTITUTION","INDEL")
PREVIOUS = {"ZL_EVA":(30633,[264,459,661],20.059302355558888),
            "IT_EVA":(220169,[1426,2789,3801],19.24885727397581)}


def shape_masses(prob):
    by,widths,reps = defaultdict(F),defaultdict(F),{}
    for w,p in prob.items():
        by[len(w),w[:2]] += p
        widths[len(w)] += p
        reps[len(w),w[:2]] = w
    assert sum(widths.values())==1
    return by,widths,reps


def modifiers(profile,role,left,context):
    by,widths,reps = profile
    ret = []
    for use_pair in (False,True):
        f = {}
        weighted = defaultdict(F)
        for (l,h),w in reps.items():
            use_neighbor = use_pair and len(left)>=3 and l>=2 and (role,l,len(left),left[-2:]) in context.norm
            factor = context.ratio(role,left,w) if use_neighbor else F(2 if h.startswith("q") and left.endswith("y") else 1)
            f[l,h] = factor
            weighted[l] += factor*by[l,h]
        f = {k:x*widths[k[0]]/weighted[k[0]] for k,x in f.items()}
        checked = defaultdict(F)
        for k,p in by.items():
            checked[k[0]] += f[k]*p
        assert checked==widths
        ret.append(f)
    return ret


def contexts(target,full,opening_context,prior):
    source = {(x.line,x.index):x.word for x in full}
    all_q = {r:shape_masses(q) for r,q in prior.items()}
    cache = {}
    tables,lefts = [],[]
    for s in target:
        left = source[s.line,s.index-1] if s.index else ""
        role = s.cell[1]
        key = (role,len(left),left[-2:])
        if key not in cache:
            cache[key] = modifiers(all_q[role],role,left,opening_context)
        tables.append(cache[key])
        lefts.append(key)
    return tables,lefts


def probabilities(word,slot,profile,table):
    r = slot.cell[1]
    w = profile[r][word]
    shape = len(word),word[:2]
    return (w,*(w*x[shape] for x in table))


def event_pairs(target,graph,typed,audit):
    if audit:
        for i,j in combinations(range(len(target)),2):
            a,b = target[i],target[j]
            r,s = a.cell[1],b.cell[1]
            if r!=s and a.line!=b.line and (a.word,b.word) in typed:
                yield ((i,j) if r<s else (j,i)),typed[a.word,b.word]
        return
    positions = defaultdict(list)
    for j,x in enumerate(target):
        positions[x.word].append((j,x))
    for i,a in enumerate(target):
        for k,adj in enumerate(graph.neighbors):
            for w in adj.get(a.word,()):
                for j,b in positions.get(w,()):
                    if a.cell[1]<b.cell[1] and a.line!=b.line:
                        yield (i,j),k


def term(forward,reverse,h,audit):
    tot = forward+reverse
    if not tot:
        return None
    line = h*(forward-reverse)/tot
    return openings.bound_units(line,audit)


def score_events(target,tables,base_q,packed,graph,typed,cross,audit):
    rows = [dict(near=0,informative=0,signed=0,undefined=[0,0,0],
                 odds=[[0,0] for _ in MODELS]) for _ in TYPES]
    for (i,j),k in event_pairs(target,graph,typed,audit):
        a,b = target[i],target[j]
        r,s = a.cell[1],b.cell[1]
        u,v = sorted((a.word,b.word))
        x,y = packed[r][u]*packed[s][v], packed[r][v]*packed[s][u]
        h = (x>y)-(x<y)
        row=rows[k]
        row["near"] += 1
        row["informative"] += abs(h)
        row["signed"] += h if a.word==u else -h
        lp = probabilities(u,a,base_q,tables[i])
        rp = probabilities(v,b,base_q,tables[j])
        lq = probabilities(v,a,base_q,tables[i])
        rq = probabilities(u,b,base_q,tables[j])
        masses = [(F(x,Q**2),F(y,Q**2))]
        masses.extend((lp[d]*rp[d],lq[d]*rq[d]) for d in (1,2))
        for d,(p,q) in enumerate(masses):
            z = term(p,q,h,audit)
            if z is None:
                row["undefined"][d] += 1
            else:
                for side,n in enumerate(z):
                    row["odds"][d][side] += n
    assert [q["near"] for q in rows]==[sum(x[j] for x in cross.values()) for j in (2,3)]
    return rows


def part(full,donors,fit,context,graph,typed,audit):
    target = [r for r in full if r.word in fit.familiar]
    local = [r for r in donors if r.word in fit.familiar]
    present = {r.cell[1] for r in target}
    q = ref.local_profiles(local,fit,present,audit) if present else {}
    packed = {r:packing.integer_law(p,audit) for r,p in q.items()}
    observed = roles.role_counts(target,graph,audit)
    cross = {k:x for k,x in observed.items() if k[0]!=k[1]}
    tables,lefts = contexts(target,full,context,q)
    logs = [[],[],[]]
    changed = 0
    for s,(qy,learned) in zip(target,tables,strict=True):
        for j,p in enumerate(probabilities(s.word,s,q,(qy,learned))):
            logs[j].append(log2(p))
        changed += qy!=learned and any(x!=1 for x in learned.values())
    summary = score_events(target,tables,q,packed,graph,typed,cross,audit)
    return dict(familiar=len(target), all_pairs=sum(x[0] for x in observed.values()),
                all_hits=[sum(x[j] for x in observed.values()) for j in (1,2,3)],
                cross_pairs=sum(x[0] for x in cross.values()), cross_exact=sum(x[1] for x in cross.values()),
                changed=changed,logs=[round(fsum(a),12) for a in logs],orientation=summary,
                contexts=sum(c[1]>=3 for c in lefts),
                geometry=sha256(encode([(x.line,x.index) for x in target])).hexdigest())


def group_result(parts):
    n=sum(a["cross_pairs"] for a in parts)
    total=sum(a["familiar"] for a in parts)
    rows=[x for p in parts for x in p["orientation"]]
    return dict(targets=total,changed=sum(x["changed"] for x in parts),
                logs=[fsum(x["logs"][j] for x in parts) for j in range(3)],
                pairs=n,near=sum(x["near"] for x in rows),info=sum(x["informative"] for x in rows),
                undefined=[sum(x["undefined"][i] for x in rows) for i in range(3)],
                observed=sum(x["signed"] for x in rows),odds=[
                    [sum(x["odds"][i][j] for x in rows) for j in (0,1)] for i in range(3)])


def describe(table,seed,audit,owned,v):
    rows = list(table.values())
    groups = {g:z for g,z in table.items() if z["pairs"]}
    support=dict(changed=sum(r["changed"] for r in rows),changed_groups=sum(r["changed"]>0 for r in rows),
                 opportunities=sum(r["pairs"] for r in rows),pair_groups=len(groups),
                 informative=sum(r["info"] for r in rows),info_groups=sum(r["info"]>0 for r in rows),
                 undefined=[sum(r["undefined"][i] for r in rows) for i in range(3)])
    support["passes"] = (support["changed"]>=200 and support["changed_groups"]>=25
                         and support["opportunities"]>=5000 and support["pair_groups"]>=25
                         and support["informative"]>=150 and support["info_groups"]>=20 and not any(support["undefined"]))
    if not support["passes"]:
        return dict(support=support)
    scores={}
    for j,label in enumerate(("QY_BASE","PAIR_BASE","PAIR_QY")):
        a,b=((1,0),(2,0),(2,1))[j]
        vals={g:(x["logs"][a]-x["logs"][b])/x["targets"] for g,x in table.items() if x["targets"]}
        z=roles.inference.interval(vals,seed+j,audit,.01)
        z.pop("passes")
        scores[label]=z
    rates={}
    for k,mode in enumerate(MODELS):
        effects,prediction={},[]
        for g,z in groups.items():
            m=F(1000,z["pairs"]*Q)
            lo,hi=z["odds"][k]
            effects[g]=[m*(z["observed"]*Q-hi),m*(z["observed"]*Q-lo)]
            prediction.append(m*(lo+hi)/2)
        mean=float(sum(prediction)/len(prediction))
        if not owned and k==0:
            assert abs(mean-PREVIOUS[v][2])<1e-8
        rates[mode]=roles.statistic(effects,seed+10+k,audit,1)|dict(predicted=mean)
    return dict(support=support,scores=scores,rates=rates)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,v in enumerate(VIEWS):
        groups = defaultdict(lambda:defaultdict(list))
        fold_of = {}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            groups[g][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        ledger={}
        for f in sorted(set(fold_of.values())):
            train=[x for g,book in groups.items() if fold_of[g]!=f for a in book.values() for x in a]
            fit=ref.hidden.WidthFit(train)
            context=openings.OpeningContext(train)
            graph=ref.Graph(fit.familiar,audit)
            typed=pairs.typed_graph(graph)
            for g,book in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                ledger[g]={}
                for p,seq in book.items():
                    sides=ref.parity.divide(seq,audit)
                    ledger[g][p]=dict(parts=[part(a,sides[1-j],fit,context,graph,typed,audit)
                                              for j,a in enumerate(sides)] if sides else [])
                    budget()
                checkpoint(dict(view=v,group=g,stage="PREDECESSOR_ROLE_ODDS",pages=len(book)))
        shards={g:ref.full.all_parts(rows) for g,rows in ledger.items()}
        flat=[x for a in shards.values() for x in a]
        counts=dict(parts=len(flat), familiar=sum(x["familiar"] for x in flat),
                    all_pairs=sum(x["all_pairs"] for x in flat),
                    all_hits=[sum(x["all_hits"][k] for x in flat) for k in range(3)],
                    cross_pairs=sum(x["cross_pairs"] for x in flat),
                    cross_hits=[sum(x["cross_exact"] for x in flat),
                                 *(sum(x["orientation"][k]["near"] for x in flat) for k in range(2))],
                    predecessor_contexts=sum(x["contexts"] for x in flat))
        if not owned:
            p,n,h,_=roles.prior.EXPECTED[v]
            assert [counts[k] for k in ("familiar","all_pairs","all_hits")]==[p,n,h]
            assert (counts["cross_pairs"],counts["cross_hits"])==PREVIOUS[v][:2]
        stats=describe({g:group_result(x) for g,x in shards.items()},1996000+100*i,audit,owned,v)
        views[v]=dict(ledger=ledger,counts=counts)|stats
    if not owned:
        assert sum(len(p) for z in views.values() for p in z["ledger"].values())==183
        assert sum(z["counts"]["parts"] for z in views.values())==252
    result=dict(views=views,quanta=Q,source_policy_counts=policy,protected_access=False)
    if not all(z["support"]["passes"] for z in views.values()):
        return result|dict(outcome="UNASSESSABLE")
    strong=all(z["scores"][x]["positive"] for z in views.values() for x in ("PAIR_BASE","PAIR_QY"))
    adequate={model:all(z["rates"][model]["equivalent"] for z in views.values()) for model in MODELS}
    deficits={model:all(z["rates"][model]["negative"] for z in views.values()) for model in MODELS}
    outcome="PAIR_SCORE_OPEN"
    if strong:
        outcome="PAIR_REPAIRS" if adequate["PAIR"] else "PAIR_GAIN_PERSISTENT_ODDS" if deficits["PAIR"] else "PAIR_GAIN_ODDS_OPEN"
    return result|dict(outcome=outcome,score_gain=strong,adequate=adequate,deficits=deficits)


def qualify():
    pairs.qualify()
    data=list(ref.half.span("owned1",["aayy","qaaa","aaaa","aooo"]))
    data+=list(ref.half.span("owned2",["aaao","aaaa","qaaa","aooo"]))
    ctx=openings.OpeningContext(data)
    profile=shape_masses({"qaaa":F(1,4),"aaaa":F(1,4),"aoo":F(1,2)})
    qy,learned=modifiers(profile,1,"aayy",ctx)
    assert qy[4,"qa"]==F(4,3) and qy[4,"aa"]==F(2,3)
    assert qy[4,"qa"]>learned[4,"qa"]>1>learned[4,"aa"]
    assert qy[3,"ao"]==learned[3,"ao"]==1
    assert modifiers(profile,1,"y",ctx)==[qy,qy]
    expected = F(1,3)
    for audit in (False,True):
        lo,hi=term(F(2),F(1),1,audit)
        assert lo <= Q*expected <= hi
        assert term(F(1),F(2),-1,audit)==(lo,hi)

    # Exercise realistic width/opening dimensions before opening manuscript input.
    rs = ["".join(x) for x in product("adkoychirstq",repeat=2)]
    large = {h+c+"a"*(n-3):F(1,len(rs)*24)
             for n in (3,4,5,6) for h in rs for c in "adkoyc"}
    big=shape_masses(large)
    assert len(big[0])==576 and len(large)==3456
    lefts=["oo"+a+b for a,b in product("adkoychr",repeat=2)]
    mock=[x for i,(l,n) in enumerate(product(lefts,(3,4,5,6)))
          for x in ref.half.span(f"owned-context-{i}",[l,"a"+"o"*(n-1),"adddd"])]
    learned=openings.OpeningContext(mock)
    for left in lefts:
        a,b=modifiers(big,1,left,learned)
        assert len(a)==len(b)==576 and a!=b


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ref.hidden.parity.ALPHABET)}
    starts=("aaaa","aoaa","daaa","aaaa","qaaa")
    middle=("aady","aaay","aoay","qaay","aaaa","aoaa","daaa","qaaa")
    ends=("aoaa","aaa","aaaa","daaa","qaaa")
    for row,split,folds in ref.hidden.fixture():
        i=int(row["locus_id"].rsplit(".",1)[1])
        n=len(row["tokens"])
        words=[starts[i%5]]+[middle[(i+j)%8] for j in range(n-2)]+[ends[i%5]]
        units=[["A"+code[c] for c in w] for w in words]
        spans=[[dict(start=j,end=j+1,code=c,rule_line=1) for j,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        assert all(x["support"]["passes"] for x in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['exact width normalization in all query paths', 'paired orientation invariants and known rival laws',
                'extended vocabulary resource case', 'two complete supported invented phases']))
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
