"""Certify three observed repeat rates under a fixed disjoint placement."""

from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from heapq import heapify, heappop, heappush
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1974 as flow
from tools import E1983 as prior

base, page, encode, markers = prior.base, prior.page, prior.encode, prior.markers
ref = prior.ref
SOURCE, VIEWS = prior.SOURCE, prior.VIEWS
OUT = "results/E1984"
REG = "data/metadata/E1984_registration.json"
PROTOCOL = "experiments/E1984_COHERENT_DISJOINT_EDITS_PROTOCOL.md"
CODE = "tools/E1984.py"
Q = flow.Q
ZERO = F(0)
EXPECTED_LINKS = {"ZL_EVA":1769,"IT_EVA":5434}


def placement(known,audit):
    roles=defaultdict(lambda:defaultdict(deque))
    for p in sorted(known,key=lambda r:(r.line,r.index)):
        roles[p.cell[1]][p.line].append(p.index)
    paired={}
    for role, lines in sorted(roles.items()):
        original={line:len(xs) for line,xs in lines.items()}
        queue=[(-len(xs),line) for line,xs in lines.items()]
        heapify(queue)
        pairs=[]
        while len(queue)>1:
            a,line_a=heappop(queue)
            b,line_b=heappop(queue)
            pairs.append(sorted(((line_a,lines[line_a].popleft()),(line_b,lines[line_b].popleft()))))
            if a < -1:
                heappush(queue,(a+1,line_a))
            if b < -1:
                heappush(queue,(b+1,line_b))
        exact=prior.max_pairs(original.values(),audit)
        assert len(pairs)==exact
        endpoints=[p for pair in pairs for p in pair]
        assert len(endpoints)==len(set(endpoints)) and all(p[0][0]!=p[1][0] for p in pairs)
        paired[role]=pairs
    return paired


def interval_counts(counts):
    return [[lo//Q,-((-hi)//Q)] for lo,hi in counts]


def part(target,donors,fit,graph,graphs,audit):
    den,observed=ref.observed_events(target,graph,audit)
    roles=ref.hidden.role_pairs(target,audit)
    assert roles.total()==den
    paired=placement(target,audit)
    m={r:len(q) for r,q in paired.items()}
    counts=[[0,0] for _ in range(3)]
    replaced=[[0,0] for _ in range(3)]
    caps=[[ZERO,ZERO] for _ in range(3)]
    support=0
    if den:
        profiles=ref.local_profiles(donors,fit,set(m),audit)
        packed=prior.enclosure(profiles)
        for (r,s),n in sorted(roles.items()):
            terms=prior.relations(packed[r],packed[s],graph,audit)
            for i,(lo,hi) in enumerate(terms):
                counts[i][0]+=n*lo
                counts[i][1]+=n*hi
            if r!=s or not m[r]:
                continue
            k=m[r]
            assert k<=n
            for i,(lo,hi) in enumerate(terms):
                replaced[i][0]+=k*lo
                replaced[i][1]+=k*hi
            intervals=[t.capacity(profiles[r],audit) for t in graphs]
            assert all(0<=lo<=hi<=1 for lo,hi in intervals)
            assert intervals[2][1]>=max(intervals[0][0],intervals[1][0])
            if min(z[0] for z in intervals[:2])>0:
                support+=k
            for output,(lo,hi) in zip(caps,intervals,strict=True):
                output[0]+=k*lo
                output[1]+=k*hi
    links=sum(m.values())
    assert support<=links and links<=len(target)//2
    return dict(pair_opportunities=den,original_same_role=links,observed=observed,
                old_all=interval_counts(counts),old_same=interval_counts(replaced),
                capacities=[[ref.outward_unit(lo)[0],ref.outward_unit(hi)[1]] for lo,hi in caps],
                pairing=[[role,pairs] for role,pairs in paired.items()],familiar=len(target),
                known_sha256=sha256(encode([(x.line,x.index) for x in target])).hexdigest(),
                support=support)


def page_result(rows,fit,graph,graphs,audit):
    frames=ref.parity.divide(rows,audit)
    geometry=sha256(encode([[r.line,r.index,r.head,r.tail,r.cell] for r in rows])).hexdigest()
    out=dict(original_slots=len(rows),original_stock_sha=geometry)
    if not frames:
        return out|dict(status="INSUFFICIENT_PARITY_LINES")
    known=[[r for r in a if r.word in fit.familiar] for a in frames]
    return out|dict(status="SCORED",parts=[
        part(rows,known[1-i],fit,graph,graphs,audit)|dict(line_count=len({x.line for x in frames[i]}))
        for i,rows in enumerate(known)])


def certificate(block,gamma):
    inside=flow.bound_rules(block,True)
    a,s,i=flow.exact_witness(inside,gamma)
    sub,indel=[block["capacities"][j][0] for j in (0,1)]
    sub_weight=s/(a*sub) if a and sub else ZERO
    indel_weight=i/(a*indel) if a and indel else ZERO
    copy_weight=1-sub_weight-indel_weight
    assert 0<=a<=1 and min(sub_weight,indel_weight,copy_weight)>=0
    assert s==a*sub*sub_weight and i==a*indel*indel_weight
    terms=[a*block["same_pairs"]-s-i,s,i]
    predicted=[]
    for j,t in enumerate(terms):
        lo=block["old_all"][j][0]-a*block["old_same"][j][1]+t
        hi=block["old_all"][j][1]-a*block["old_same"][j][0]+t
        assert block["observed"][j]-1<=lo<=hi<=block["observed"][j]+1
        predicted.append(flow.serialize((lo,hi)))
    return dict(activation=str(a),active_mix=[str(p) for p in (copy_weight,sub_weight,indel_weight)],
                predicted=predicted)


def moments(parts,v,owned):
    flat=[p for b in parts.values() for p in b]
    count=dict(familiar=sum(p["familiar"] for p in flat),pairs=sum(p["pair_opportunities"] for p in flat),
               observed=[sum(p["observed"][j] for p in flat) for j in range(3)],
               links=sum(p["original_same_role"] for p in flat),parts=len(flat))
    gates=[sum(p["support"] for p in b) for b in parts.values()]
    support=dict(links=sum(gates),groups=sum(g>0 for g in gates))
    support["passes"]=support["links"]>=200 and support["groups"]>=25
    if not owned:
        n,p,e,_=prior.EXPECTED[v]
        assert (count["familiar"],count["pairs"],count["observed"],count["links"])==(n,p,e,EXPECTED_LINKS[v])
    return count,support


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,group_samples,blocks,estimates={},{},{},{}
    for v in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fv={}
        for locus,row in sorted(entries[v].items()):
            g,f=row["group"],row["fold"]
            assert fv.setdefault(g,f)==f
            groups[g][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        ledger={}
        for f in sorted(set(fv.values())):
            fit=ref.hidden.WidthFit([r for g,b in groups.items() if fv[g]!=f for x in b.values() for r in x])
            graph=ref.Graph(fit.familiar,audit)
            graphs=[flow.SparseTransport(edges) for edges in (*graph.edges,sorted(set().union(*graph.edges)))]
            for g,x in sorted(groups.items()):
                if fv[g]==f:
                    ledger[g]={p:page_result(seq,fit,graph,graphs,audit) for p,seq in x.items()}
                    budget()
                    checkpoint(dict(view=v,group=g,stage="COHERENT_PLACEMENT",pages=len(x)))
        parts={g:ref.full.all_parts(b) for g,b in ledger.items()}
        count,support=moments(parts,v,owned)
        views[v]=dict(ledger=ledger,total=count,support=support)
        samples={g:z for g,seq in parts.items() if (z:=flow.group_block(seq)) is not None}
        group_samples[v]=samples
        if support["passes"]:
            b=flow.mean_block(list(samples.values()))
            blocks[v]=b
            estimates[v]=flow.summary(b,audit)
            desc,outer,inner=estimates[v]
            if not owned:
                gaps=[float(o-x[1]) for o,x in zip(b["observed"],b["old_all"],strict=True)]
                assert all(abs(x-y)<.0011 for x,y in zip(gaps,prior.EXPECTED[v][3],strict=True))
            views[v]["full"]=desc
            if inner:
                views[v]["certificate"]=certificate(b,sum(inner)/2)
    base_result=dict(views=views,protected_access=False,source_policy_counts=policy,quanta=Q)
    if not owned:
        assert sum(len(book) for x in views.values() for book in x["ledger"].values())==183
        assert sum(x["total"]["parts"] for x in views.values())==252
    if len(blocks)!=len(VIEWS):
        return base_result|dict(outcome="UNASSESSABLE")
    shared=flow.shared([estimates[v] for v in VIEWS])
    if shared["inward"]:
        gamma=sum(F(t["exact"]) for t in shared["inward"])/2
        shared["certificates"]={v:certificate(b,gamma) for v,b in blocks.items()}
    deletions={}
    for v,groups in group_samples.items():
        other=[s for k,s in estimates.items() if k!=v]
        deletions[v]={}
        for g in groups:
            b=flow.mean_block([p for k,p in groups.items() if k!=g])
            row=flow.summary(b,audit)
            deletions[v][g]=dict(separate=row[0],shared=flow.shared([row,*other]))
            budget()
    return base_result|dict(outcome=shared["status"],shared=shared,deletions=deletions)


def qualify():
    prior.qualify()
    flow.full_network_qualification()
    fit=ref.half.Slot
    rows=[fit(str(i%4),i//4,"a","a",(2,i%2,"aa")) for i in range(20)]
    m=placement(rows,False)
    assert m==placement(rows,True) and sum(map(len,m.values()))==10
    assert all(max(i for _,i in p)<5 for v in m.values() for p in v)
    vals=lambda seq:[[F(t),F(t)] for t in seq]
    model=dict(observed=[F(20),F(20),F(20)],same_pairs=F(300),
               old_all=vals([12,10,10]),old_same=vals([9,8,6]),capacities=vals([250,250,290]))
    desc,ext,inner=flow.summary(model,True)
    assert desc["status"]=="CONSTRUCTIBLE" and inner
    assert sum(map(F,certificate(model,sum(inner)/2)["active_mix"]))==1
    assert flow.summary(model|dict(capacities=vals([2,2,4])),True)[0]["status"]=="EXCLUDED"


def fixture():
    yield from flow.fixture()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=900:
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
        checks=['canonical nonoverlapping placement', 'three independent flow certificates', 'normalized rate witnesses',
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
