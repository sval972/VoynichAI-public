"""Score coherent copy and edit links between known roles with hidden widths."""

from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
from types import SimpleNamespace
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1986 as roles

base,page,encode,markers=roles.base,roles.page,roles.encode,roles.markers
bounds,ref=roles.prior,roles.ref
SOURCE,VIEWS=roles.SOURCE,roles.VIEWS
OUT="results/E1988"
REG="data/metadata/E1988_registration.json"
PROTOCOL="experiments/E1988_HELD_CROSS_ROLE_LINKS_PROTOCOL.md"
CODE="tools/E1988.py"
ARMS=("IID","COPY","EDIT")
EVENTS=roles.EVENTS[:3]
CONTRASTS=("COPY_MINUS_IID","EDIT_MINUS_IID","EDIT_MINUS_COPY")
AREA=bounds.AREA
ZERO=F(0)
CROSS_TOTAL={"ZL_EVA":30633,"IT_EVA":220169}
EXACT_GRAPH=SimpleNamespace(neighbors=({},{}))


def sid(row):
    return row.line,row.index


def bipartite(left,right):
    left=sorted(left,key=sid)
    right=sorted(right,key=sid)
    partners,owners={},{}
    for root in range(len(left)):
        queue=deque([root])
        seen_left={root}
        from_left={}
        terminal=None
        while queue and terminal is None:
            index=queue.popleft()
            for j,row in enumerate(right):
                if left[index].line==row.line or j in from_left:
                    continue
                from_left[j]=index
                if j not in owners:
                    terminal=j
                    break
                u=owners[j]
                if u not in seen_left:
                    seen_left.add(u)
                    queue.append(u)
        while terminal is not None:
            u=from_left[terminal]
            old=partners.get(u)
            partners[u]=terminal
            owners[terminal]=u
            terminal=old
    pair=[(left[i],right[j]) for i,j in sorted(partners.items())]
    n,m=len(left),len(right)
    sizes=Counter(x.line for x in left+right)
    assert len(pair)==min(n,m,n+m-max(sizes.values(),default=0))
    return pair


def placement(target):
    side={r:[x for x in target if x.cell[1]==r] for r in (0,1,2)}
    pair=bipartite(side[1],side[0]+side[2])
    used={sid(q) for v in pair for q in v}
    pair+=bipartite([x for x in side[0] if sid(x) not in used],
                    [x for x in side[2] if sid(x) not in used])
    all_slots=[sid(x) for edge in pair for x in edge]
    assert len(all_slots)==len(set(all_slots)) and all(a.line!=b.line for a,b in pair)
    output=[tuple(sorted(edge,key=lambda x:x.cell[1])) for edge in pair]
    assert all(a.cell[1]<b.cell[1] for a,b in output)
    return output


def middle(lo,hi):
    return (lo+hi)/2


def moment_bound(q):
    a,b=ref.outward_unit(q)
    return [F(a,ref.Q),F(b,ref.Q)]


def exact_train(part,donors,fit,audit):
    observations=roles.role_counts(part,EXACT_GRAPH,audit)
    cross={k:a for k,a in observations.items() if k[0]!=k[1]}
    paired=placement(part)
    m=Counter((a.cell[1],b.cell[1]) for a,b in paired)
    if not cross:
        return (0,0,ZERO,ZERO,0)
    prob=ref.local_profiles(donors,fit,{r for k in cross for r in k},audit)
    packed=bounds.enclosure(prob)
    base_rate=ZERO
    capacity=ZERO
    for (r,s),(n,*observed) in cross.items():
        ints=[sum(packed[r][i][w]*packed[s][i][w] for w in packed[r][i]) for i in (0,1)]
        prior=F(sum(ints),2*AREA)
        maximal=middle(*moment_bound(sum(min(p,prob[s][w]) for w,p in prob[r].items())))
        base_rate+=prior*n
        capacity+=(maximal-prior)*m[r,s]
    return (sum(a[0] for a in cross.values()),sum(a[1] for a in cross.values()),base_rate,capacity,len(paired))


def frame_rows(frame,fit):
    return [[x for x in v if x.word in fit.familiar] for v in frame]


def nested(groups,fold_of,outer,audit,budget,checkpoint,view):
    training={}
    fit_ids={}
    for inner in sorted(set(fold_of.values())-{outer}):
        others=[g for g in groups if fold_of[g] not in (inner,outer)]
        fit=ref.hidden.WidthFit([x for g in others for rec in groups[g].values() for x in rec["rows"]])
        fit_ids[str(inner)]=sha256(encode(others)).hexdigest()
        for g,b in groups.items():
            if fold_of[g]!=inner:
                continue
            results=[]
            for page_data in b.values():
                f=page_data["frame"]
                if f:
                    x,y=frame_rows(f,fit)
                    results.extend((exact_train(x,y,fit,audit),exact_train(y,x,fit,audit)))
                budget()
            training[g]=[sum(w[i] for w in results) for i in range(5)]
        checkpoint(dict(view=view,outer=outer,inner=inner,stage="CALIBRATION",groups=len(training)))
    usable=[p for p in training.values() if p[0] and p[3]>0]
    n=len(usable)
    m=sum(x[-1] for x in usable)
    ok=n>=20 and m>=100
    a=ZERO
    if ok:
        gap=sum((o-exp)/d for d,o,exp,_,_ in usable)
        slope=sum(cap/d for d,_,_,cap,_ in usable)
        assert slope>0
        ceiling=F(m,m+1)
        a=max(ZERO,min(ceiling,gap/slope))
        a=min(ceiling,F(round(a*10**9),10**9))
    return dict(active=str(a),links=m,groups=n,passes=ok,fitting_group_hashes=fit_ids)


class Links:
    def __init__(self,left,right,graph,audit):
        self.diag={w:min(p,right[w]) for w,p in left.items()}
        a={w:p-self.diag[w] for w,p in left.items()}
        b={w:p-self.diag[w] for w,p in right.items()}
        self.copy=(a,b,sum(a.values()))
        assert self.copy[2]==sum(b.values())
        self.flow={}
        self.flows_in_event=[]
        taken_a=defaultdict(F)
        taken_b=defaultdict(F)
        if audit:
            valid=[[(u,v) for u,p in a.items() if p for v in row.get(u,()) if b[v]] for row in graph.neighbors]
        else:
            valid=[[(u,v) for x,y in bag for u,v in ((x,y),(y,x)) if a[u] and b[v]] for bag in graph.edges]
        output=Counter(u for seq in valid for u,v in seq)
        incoming=Counter(v for seq in valid for u,v in seq)
        for seq in valid:
            flow_total=ZERO
            for u,v in seq:
                f=min(a[u]/output[u],b[v]/incoming[v])
                assert f>0 and (u,v) not in self.flow and u!=v
                self.flow[u,v]=f
                taken_a[u]+=f
                taken_b[v]+=f
                flow_total+=f
            self.flows_in_event.append(flow_total)
        aa={w:z-taken_a[w] for w,z in a.items()}
        bb={w:z-taken_b[w] for w,z in b.items()}
        self.edit=(aa,bb,sum(aa.values()))
        assert self.edit[2]==sum(bb.values())
        assert min([*aa.values(),*bb.values()])>=0
        eq=sum(self.diag.values())
        assert eq+self.copy[2]==eq+self.edit[2]+sum(self.flows_in_event)==1
        assert all(not a[w] or not b[w] for w in a)

    def p(self,a,b,edit):
        if a==b:
            return self.diag[a]
        l,r,m=self.edit if edit else self.copy
        return (l[a]*r[b]/m if m else ZERO)+(self.flow.get((a,b),ZERO) if edit else ZERO)

    def events(self,graph,audit,edit):
        l,r,m=self.edit if edit else self.copy
        near=[(ZERO,ZERO),(ZERO,ZERO)]
        if m:
            q=bounds.enclosure({0:{w:x/m for w,x in l.items()},1:{w:x/m for w,x in r.items()}})
            equal,*edges=bounds.relations(q[0],q[1],graph,audit)
            assert equal==[0,0]
            near=[(m*F(a,AREA),m*min(F(1),F(b,AREA))) for a,b in edges]
        if edit:
            near=[(x+p,y+p) for (x,y),p in zip(near,self.flows_in_event,strict=True)]
        eq=sum(self.diag.values())
        return [(eq,eq),*near]


def held_part(target,donors,fit,graph,alpha,audit):
    observations=roles.role_counts(target,graph,audit)
    cross={k:a for k,a in observations.items() if k[0]!=k[1]}
    support={x.cell[1] for x in target}
    prob=ref.local_profiles(donors,fit,support,audit) if support else {}
    packed=bounds.enclosure(prob)
    matches=placement(target)
    paired=defaultdict(list)
    for a,b in matches:
        paired[a.cell[1],b.cell[1]].append((a,b))
    expected=[[[ZERO,ZERO] for j in EVENTS] for k in ARMS]
    scores=[[],[]]
    informative=0
    for (r,s),(n,*observed) in cross.items():
        p0=[[F(lo,AREA),min(F(1),F(hi,AREA))] for lo,hi in bounds.relations(packed[r],packed[s],graph,audit)]
        group=paired[r,s]
        nmatch=len(group)
        link=Links(prob[r],prob[s],graph,audit) if nmatch else None
        push=nmatch*alpha
        if link:
            informative+=nmatch*bool(alpha and link.flow)
            for a,b in group:
                iid=prob[r][a.word]*prob[s][b.word]
                assert iid>0
                for j in (0,1):
                    value=(1-alpha)*iid+alpha*link.p(a.word,b.word,bool(j))
                    assert value>0
                    scores[j].append(log2(value)-log2(iid))
        for k in range(3):
            p1=link.events(graph,audit,k==2) if k and link else None
            used=push if p1 else 0
            for j in range(3):
                for i in (0,1):
                    expected[k][j][i]+=(n-used)*p0[j][i]+(used*p1[j][i] if p1 else 0)
    assert expected[1][0]==expected[2][0]
    qbase=fsum(log2(prob[x.cell[1]][x.word]) for x in target)
    return dict(familiar=len(target),cross_pairs=sum(x[0] for x in cross.values()),
        observed=[sum(u[i+1] for u in cross.values()) for i in range(3)],
        all_pairs=sum(x[0] for x in observations.values()),
        all_observed=[sum(u[i+1] for u in observations.values()) for i in range(3)],
        links=len(matches),informative=informative,
        joint_score=[round(qbase,9),*[round(qbase+fsum(x),9) for x in scores]],
        moments=[[[ref.outward_unit(lo)[0],ref.outward_unit(hi)[1]] for lo,hi in data] for data in expected],
        placement_sha256=sha256(encode([[sid(a),sid(b)] for a,b in matches])).hexdigest())


def summarize(ledger,fit_rows,seed,v,audit,owned):
    flat={g:[p for page in b.values() for p in page.get("parts",())] for g,b in ledger.items()}
    parts=[p for x in flat.values() for p in x]
    count=dict(parts=len(parts),familiar=sum(p["familiar"] for p in parts),
        cross_pairs=sum(p["cross_pairs"] for p in parts),
        all_pairs=sum(p["all_pairs"] for p in parts),
        all_observed=[sum(p["all_observed"][i] for p in parts) for i in range(3)],
        links=sum(p["links"] for p in parts),informative=sum(p["informative"] for p in parts))
    if not owned:
        n,p,e,_=bounds.EXPECTED[v]
        assert (count["familiar"],count["all_pairs"],count["all_observed"],count["cross_pairs"])==(n,p,e,CROSS_TOTAL[v])
    group_effect={g:rows for g,rows in flat.items() if sum(p["cross_pairs"] for p in rows)}
    positive_groups=sum(any(p["links"] for p in rows) for rows in group_effect.values())
    support=dict(groups=positive_groups,links=count["links"],
        passes=positive_groups>=25 and count["links"]>=200 and all(p["passes"] for p in fit_rows.values()))
    result=dict(total=count,support=support)
    if not support["passes"]:
        return result
    held_scores={}
    rates={}
    for g,seq in flat.items():
        n=sum(a["familiar"] for a in seq)
        if n:
            held_scores[g]=[fsum(a["joint_score"][j] for a in seq)/n for j in range(3)]
        d=sum(a["cross_pairs"] for a in seq)
        if d:
            scale=F(1000,d)
            rates[g]=[[[scale*(sum(a["observed"][j] for a in seq)-F(sum(a["moments"][k][j][i] for a in seq),ref.Q))
                        for i in (1,0)] for j in range(3)] for k in range(3)]
    score={}
    for i,(key,(a,b)) in enumerate(zip(CONTRASTS,((1,0),(2,0),(2,1)),strict=True)):
        z=roles.inference.interval({g:x[a]-x[b] for g,x in held_scores.items()},seed+i,audit,.005)
        z.pop("passes")
        score[key]=z
    calibration={}
    for k,name in enumerate(ARMS):
        calibration[name]={event:roles.statistic({g:x[k][j] for g,x in rates.items()},seed+10+3*k+j,audit,1)
                           for j,event in enumerate(EVENTS)}
    return result|dict(score=score,calibration=calibration)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,v in enumerate(VIEWS):
        pages=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[v].items()):
            group,fold=r["group"],r["fold"]
            assert fold_of.setdefault(group,fold)==fold
            pages[group][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        groups={g:{p:dict(rows=seq,frame=ref.parity.divide(seq,audit)) for p,seq in a.items()}
                for g,a in sorted(pages.items())}
        ledger,fit_rows={},{}
        for f in sorted(set(fold_of.values())):
            weights=nested(groups,fold_of,f,audit,budget,checkpoint,v)
            fit_rows[str(f)]=weights
            a=F(weights["active"])
            fit=ref.hidden.WidthFit([r for g,b in groups.items() if fold_of[g]!=f
                                    for page in b.values() for r in page["rows"]])
            graph=ref.Graph(fit.familiar,audit)
            for g,in_g in groups.items():
                if fold_of[g]!=f:
                    continue
                ledger[g]={}
                for pid,data in in_g.items():
                    frame=data["frame"]
                    row=dict(original_slots=len(data["rows"]))
                    if not frame:
                        ledger[g][pid]=row|dict(status="INSUFFICIENT_PARITY_LINES")
                        continue
                    x,y=frame_rows(frame,fit)
                    ledger[g][pid]=row|dict(status="SCORED",parts=[
                        held_part(x,y,fit,graph,a,audit),held_part(y,x,fit,graph,a,audit)])
                    budget()
                checkpoint(dict(view=v,fold=f,group=g,stage="HELD_LINK_SCORES",pages=len(in_g)))
        views[v]=summarize(ledger,fit_rows,1988000+100*i,v,audit,owned)|dict(ledger=ledger,fits=fit_rows)
    if not owned:
        assert sum(len(b) for x in views.values() for b in x["ledger"].values())==183
        assert sum(x["total"]["parts"] for x in views.values())==252
    assessment=dict(views=views,source_policy_counts=policy,protected_access=False)
    if not all(x["support"]["passes"] for x in views.values()):
        return assessment|dict(outcome="UNASSESSABLE")
    panels=[x["score"] for x in views.values()]
    edit=all(p["EDIT_MINUS_IID"]["positive"] and p["EDIT_MINUS_COPY"]["positive"] for p in panels)
    cp=all(p["COPY_MINUS_IID"]["positive"] and p["EDIT_MINUS_COPY"]["negative"] for p in panels)
    adequate={k:all(all(x["calibration"][k][j]["equivalent"] for j in EVENTS) for x in views.values()) for k in ARMS}
    return assessment|dict(outcome="EDIT_SCORES" if edit else "COPY_SCORES" if cp else "OPEN",
                           adequate=adequate)


def qualify():
    q={"a":F(7,20),"b":F(3,20),"ax":F(7,20),"ccc":F(3,20)}
    p={"a":F(3,20),"b":F(7,20),"ax":F(3,20),"ccc":F(7,20)}
    graph=ref.Graph(set(q),False)
    pair=Links(q,p,graph,False)
    check=Links(q,p,graph,True)
    assert pair.flow==check.flow and pair.flow
    for k in (False,True):
        for w in q:
            assert sum(pair.p(w,v,k) for v in p)==q[w]
            assert sum(pair.p(v,w,k) for v in q)==p[w]
            assert pair.p(w,w,k)==min(q[w],p[w])
        assert pair.events(graph,False,k)==check.events(graph,True,k)
    assert pair.p("a","b",True)>pair.p("a","b",False)
    assert pair.p("ax","a",True)==pair.p("ax","a",False)==0
    assert pair.p("a","ccc",True)<pair.p("a","ccc",False)
    target=[ref.half.Slot(str(i%4),i//4,"","a",(1,i%3,"")) for i in range(24)]
    matched=placement(target)
    assert 8<=len(matched)<=12 and len({sid(x) for z in matched for x in z})==2*len(matched)
    boundary=[ref.half.Slot("one",0,"","a",(1,0,"")),ref.half.Slot("two",2,"","a",(1,2,""))]
    assert len(placement(boundary))==1
    for a,b in matched:
        assert a.line!=b.line and a.cell[1]!=b.cell[1]


def fixture():
    yield from bounds.fixture()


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
        assert all(v["support"]["passes"] and v["total"]["cross_pairs"]>0 for v in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['exact staged matchings', 'same equality and normalized marginal strengths', 'matched proper word-vector scores',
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
