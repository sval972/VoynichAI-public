"""Bound cross-line repeat capacity under a single active partner per occurrence."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from heapq import heapify, heappop, heappush
from itertools import product
from math import ceil
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1972 as ref

base, page, encode, markers = ref.base, ref.page, ref.encode, ref.markers
SOURCE, VIEWS = ref.SOURCE, ref.VIEWS
OUT = "results/E1983"
REG = "data/metadata/E1983_registration.json"
PROTOCOL = "experiments/E1983_ISOLATED_EDIT_PAIR_CAPACITY_PROTOCOL.md"
CODE = "tools/E1983.py"
Q = ref.Q
AREA = Q*Q
EXPECTED = {
    "ZL_EVA": (3732,99015,[1393,1868,2472],[10.408,7.088,8.212]),
    "IT_EVA": (11104,730204,[7690,11785,15440],[6.319,5.616,7.622]),
}


def max_pairs(inventory,audit):
    values=list(inventory)
    n=sum(values)
    result=min(n//2,n-max(values,default=0))
    if audit:
        queue=[-x for x in values if x]
        heapify(queue)
        coupled=0
        while len(queue)>1:
            a,b=heappop(queue),heappop(queue)
            if a < -1:
                heappush(queue,a+1)
            if b < -1:
                heappush(queue,b+1)
            coupled += 1
        assert coupled==result
    return result


def enclosure(profiles):
    return {r:tuple({w:ref.outward_unit(p)[j] for w,p in q.items()} for j in (0,1))
            for r,q in profiles.items()}


def relations(a,b,graph,audit):
    results=[]
    for x,y in zip(a,b,strict=True):
        equal=sum(x[w]*y[w] for w in x)
        if audit:
            edges=[sum(p*sum(y[v] for v in bag.get(u,())) for u,p in x.items())
                   for bag in graph.neighbors]
        else:
            edges=[sum(x[u]*y[v]+x[v]*y[u] for u,v in bag) for bag in graph.edges]
        results.append([equal,*edges])
    return list(map(list,zip(*results,strict=True)))


def part(target,donors,fit,graph,audit):
    den,observed=ref.observed_events(target,graph,audit)
    roles=ref.hidden.role_pairs(target,audit)
    assert roles.total()==den
    per_role=defaultdict(Counter)
    per_line=Counter()
    for x in target:
        r=x.cell[1]
        per_role[r][x.line]+=1
        per_line[x.line]+=1
    cap={r:max_pairs(x.values(),audit) for r,x in per_role.items()}
    broad_cap=max_pairs(per_line.values(),audit)
    assert broad_cap>=sum(cap.values())
    expected=[[0,0] for _ in range(3)]
    same_upper=same_lower=0
    profiles=enclosure(ref.local_profiles(donors,fit,set(per_role),audit)) if den else {}
    for (r,s),n in sorted(roles.items()):
        terms=relations(profiles[r],profiles[s],graph,audit)
        k=cap[r] if r==s else 0
        assert 0<=k<=n
        for d,t in zip(expected,terms,strict=True):
            d[0]+=n*t[0]
            d[1]+=n*t[1]
        lo,hi=[sum(t[i] for t in terms) for i in (0,1)]
        same_lower+=(n-k)*lo+k*AREA
        same_upper+=(n-k)*min(hi,AREA)+k*AREA
    baseline_upper=min(den*AREA,sum(t[1] for t in expected))
    all_upper=min(den*AREA,baseline_upper+broad_cap*AREA)
    assert 0<=same_lower<=same_upper<=all_upper
    return dict(familiar=len(target),pair_opportunities=den,observed=observed,independent=expected,
                same_role_opportunities=sum(n for (r,s),n in roles.items() if r==s),
                same_role_max=[same_lower,same_upper],all_role_upper=all_upper,
                same_role_links=sum(cap.values()),all_role_links=broad_cap,
                known_sha256=sha256(encode([(x.line,x.index) for x in target])).hexdigest())


def page_result(rows,fit,graph,audit):
    frame=ref.parity.divide(rows,audit)
    geometry=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    info=dict(original_slots=len(rows),original_stock_sha=geometry)
    if not frame:
        return info | dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[x for x in a if x.word in fit.familiar] for a in frame]
    return info | dict(status="SCORED",parts=[
        part(seq,known[1-i],fit,graph,audit)|dict(line_count=len({x.line for x in frame[i]}))
        for i,seq in enumerate(known)])


def group_rates(parts):
    used=[p for p in parts if p["pair_opportunities"]]
    if not used:
        return None
    pairs=sum(p["pair_opportunities"] for p in used)
    scale=F(1000,pairs)
    rates={
        "observed":[sum(p["observed"][i] for p in used)*scale for i in range(3)],
        "independent":[[sum(p["independent"][i][j] for p in used)*scale/AREA for j in (0,1)]
                       for i in range(3)],
        "same_bounds":[sum(p["same_role_max"][j] for p in used)*scale/AREA for j in (0,1)],
        "all_upper":sum(p["all_role_upper"] for p in used)*scale/AREA,
        "block_slope":sum(p["familiar"] for p in used)*scale/2,
    }
    return rates


def panel(groups):
    def mean(seq):
        return sum(seq)/len(groups)
    observed=[mean([g["observed"][i] for g in groups]) for i in range(3)]
    baseline=[[mean([g["independent"][i][j] for g in groups]) for j in (0,1)] for i in range(3)]
    same=[mean([g["same_bounds"][j] for g in groups]) for j in (0,1)]
    upper=mean([g["all_upper"] for g in groups])
    slope=mean([g["block_slope"] for g in groups])
    target=sum(observed)
    baseline_total=sum(v[1] for v in baseline)
    gap_same=target-same[1]
    gap_all=target-upper
    block=max(1,1+ceil((target-baseline_total-3)/slope))
    return dict(observed=list(map(str,observed)),independent=[[str(z) for z in v] for v in baseline],
                same_role_max=list(map(str,same)),all_role_upper=str(upper),gap_same=float(gap_same),
                gap_all=float(gap_all),same_excluded=gap_same>3,all_excluded=gap_all>3,
                minimum_possible_block_size=block,block_gain_per_member=str(slope))


def summarize(parts,v,owned):
    # Keep zero-denominator parts in the ledger while excluding them from rate calculations.
    flat=[q for by_group in parts.values() for q in by_group]
    support_n=[sum(q["same_role_opportunities"] for q in ps) for ps in parts.values()]
    count=dict(familiar=sum(q["familiar"] for q in flat),
               pairs=sum(q["pair_opportunities"] for q in flat),
               observed=[sum(q["observed"][i] for q in flat) for i in range(3)],
               parts=len(flat),same_links=sum(q["same_role_links"] for q in flat),
               all_links=sum(q["all_role_links"] for q in flat))
    support=dict(pairs=sum(support_n),groups=sum(x>0 for x in support_n))
    support["passes"]=support["pairs"]>=200 and support["groups"]>=25
    result=dict(support=support,total=count)
    if not owned:
        n,den,events,_=EXPECTED[v]
        assert (count["familiar"],count["pairs"],count["observed"])==(n,den,events)
    if not support["passes"]:
        return result
    values={g:rates for g,x in parts.items() if (rates:=group_rates(x)) is not None}
    full=panel(list(values.values()))
    deletion={g:panel([x for k,x in values.items() if k!=g]) for g in values}
    if not owned:
        gaps=[float(F(n)-F(e[1])) for n,e in zip(full["observed"],full["independent"],strict=True)]
        assert all(abs(a-b)<.0011 for a,b in zip(gaps,EXPECTED[v][3],strict=True))
    return result|dict(full=full,deletions=deletion,decisions={
        bound:all(d[bound+"_excluded"] for d in (full,*deletion.values())) for bound in ("same","all")})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for v in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        folds_here={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert folds_here.setdefault(g,f)==f
            groups[g][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        ledger, graph_sizes={},{}
        for f in sorted(set(folds_here.values())):
            fit=ref.hidden.WidthFit([r for g,b in groups.items() if folds_here[g]!=f for x in b.values() for r in x])
            graph=ref.Graph(fit.familiar,audit)
            graph_sizes[str(f)]=[len(x) for x in graph.edges]
            for g,records in sorted(groups.items()):
                if folds_here[g]==f:
                    ledger[g]={p:page_result(x,fit,graph,audit) for p,x in records.items()}
                    budget()
                    checkpoint(dict(view=v,group=g,stage="ISOLATED_PARTS",pages=len(records)))
        parts={g:ref.full.all_parts(b) for g,b in ledger.items()}
        views[v]=dict(ledger=ledger,graph_sizes=graph_sizes)|summarize(parts,v,owned)
    if not owned:
        assert sum(len(x["ledger"][g]) for x in views.values() for g in x["ledger"])==183
        assert sum(x["total"]["parts"] for x in views.values())==252
    verdict="UNASSESSABLE"
    if all(x["support"]["passes"] for x in views.values()):
        verdict=("ALL_ROLE_ISOLATED_EXCLUDED" if all(x["decisions"]["all"] for x in views.values()) else
                 "SAME_ROLE_ISOLATED_EXCLUDED" if all(x["decisions"]["same"] for x in views.values()) else "OPEN")
    return dict(outcome=verdict,views=views,source_policy_counts=policy,protected_access=False,quanta=AREA)


@cache
def enumeration(tags):
    if len(tags)<2:
        return 0
    return max([enumeration(tags[1:])]+[
        1+enumeration(tags[1:i]+tags[i+1:]) for i,k in enumerate(tags[1:],1) if k!=tags[0]])


def qualify():
    for seq in product(range(4),repeat=4):
        tags=tuple(i for i,n in enumerate(seq) for _ in range(n))
        assert enumeration(tags)==max_pairs(seq,True)
    q={0:{"aaa":F(1,3),"aab":F(2,3),"aaab":F(0)},
       1:{"aaa":F(2,7),"aab":F(1,7),"aaab":F(4,7)}}
    a,b=enclosure(q).values()
    for u,v in ((a,a),(a,b),(b,b)):
        graph=ref.Graph(q[0],False)
        assert relations(u,v,graph,False)==relations(u,v,graph,True)
    exact=ref.pair_rates(q[0],q[1],ref.Graph(q[0],False))
    low,high=zip(*relations(a,b,ref.Graph(q[0],False),False),strict=True)
    assert all(F(l,AREA)<=x<=y<=F(h,AREA)+F(1,Q) for (x,y),l,h in zip(exact,low,high,strict=True))
    # A four-slot all-in-one block has a recognizable excess outside a matching.
    toy=dict(familiar=4,pair_opportunities=6,observed=[6,0,0],
             independent=[[AREA,AREA],[0,0],[0,0]],same_role_max=[3*AREA,3*AREA],all_role_upper=3*AREA)
    out=panel([group_rates([toy])])
    assert out["same_excluded"] and out["all_excluded"] and out["minimum_possible_block_size"]==4
    toy["observed"]=[2,0,0]
    assert not panel([group_rates([toy])])["all_excluded"]


def fixture():
    yield from ref.fixture()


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
        assert all(v["support"]["passes"] and v["total"]["pairs"]>0 for v in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['exact tiny matching capacities', 'direct graph expectation enclosure', 'opposite capacity decisions',
                'exact null rank and centered integer archive', 'both complete invented phases']))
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
