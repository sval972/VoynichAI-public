"""Test matched forward and reverse recurrence between original line edges."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2010 as control, E2013 as invented

base,page,encode,ref,markers=control.base,control.page,control.encode,control.ref,control.markers
SOURCE,VIEWS,LABELS=control.SOURCE,control.VIEWS,control.LABELS
OUT="results/E2021"
REG="data/metadata/E2021_registration.json"
PROTOCOL="experiments/E2021_LINE_ROLE_REVERSAL_PROTOCOL.md"
CODE="tools/E2021.py"
HARD_SECONDS=300
DIRECTIONS={"POSITIVE":"FORWARD","NEGATIVE":"REVERSE","EQUIVALENT":"EQUIVALENT","OPEN":"OPEN"}


def ordinal(locus):
    return int(locus.rsplit(".",1)[1])


def line_edges(target):
    roles=defaultdict(lambda:defaultdict(list))
    for r in target:
        roles[r.line][r.cell[1]].append(r)
    keep=[]
    for line in sorted(roles,key=ordinal):
        r=roles[line]
        if 0 in r and 2 in r:
            assert len(r[0])==len(r[2])==1
            keep.append((ordinal(line),r[0][0],r[2][0],1 in r))
    assert len({k for k,*_ in keep})==len(keep)
    return keep


def edit_tags(graph):
    tags={}
    for j,parts in enumerate(graph.edges,1):
        for a,b in parts:
            key=frozenset({a,b})
            assert len(key)==2 and key not in tags
            tags[key]=j
    return tags


def pair_counts(ordered,graph,audit,tags=None):
    forward,reverse=[0]*3,[0]*3
    if audit:
        for (_,first,end),(_,last_first,last_end) in combinations(ordered,2):
            for a,b,t in ((end,last_first,forward),(first,last_end,reverse)):
                k=0 if a==b else tags.get(frozenset({a,b}))
                if k is not None:
                    t[k]+=1
    else:
        earlier_starts,earlier_ends=Counter(),Counter()
        for _,f,e in ordered:
            forward[0]+=earlier_ends[f]
            reverse[0]+=earlier_starts[e]
            for j,links in enumerate(graph.neighbors,1):
                forward[j]+=sum(earlier_ends[w] for w in links.get(f,()))
                reverse[j]+=sum(earlier_starts[w] for w in links.get(e,()))
            earlier_starts[f]+=1
            earlier_ends[e]+=1
    return [forward,reverse]


def part(rows,graphs,tag_index,audit):
    eligible=line_edges(rows)
    ordered=[(pos,f.word,e.word) for pos,f,e,_ in eligible]
    n=comb(len(eligible),2)
    narrowed=sum(bool(i) for *_,i in eligible)
    anchor=comb(narrowed,2)
    if audit:
        sep=sum(b[0]-a[0] for a,b in combinations(ordered,2))
    else:
        all_before=sep=0
        for i,(at,*_) in enumerate(ordered):
            sep+=i*at-all_before
            all_before+=at
    compared={key:pair_counts(ordered,graphs[key],audit,tag_index.get(key)) for key in LABELS}
    assert all(sum(counts)<=n for pair in compared.values() for counts in pair)
    assert [x[0] for x in compared[LABELS[0]]]==[x[0] for x in compared[LABELS[1]]]
    geometry=[(k,f.line,f.index,e.index,mid) for k,f,e,mid in eligible]
    return dict(n=n,anchor=anchor,lines=len(ordered),anchor_lines=narrowed,
                separation_sum=sep,geometry_sha=sha256(encode(geometry)).hexdigest(),
                matches=compared)


def describe(ledger,seed,audit):
    good,narrow={},[]
    for g,book in sorted(ledger.items()):
        rows=[p for half in book.values() for p in half]
        pairs=sum(r["n"] for r in rows)
        anchor=sum(r["anchor"] for r in rows)
        narrow.append((anchor,sum(r["anchor_lines"] for r in rows)))
        if not pairs:
            continue
        group=dict(n=pairs,span_sum=sum(r["separation_sum"] for r in rows),matches={})
        for key in LABELS:
            group["matches"][key]=[[sum(r["matches"][key][i][j] for r in rows) for j in range(3)] for i in (0,1)]
        good[g]=group
    support=dict(n=sum(t["n"] for t in good.values()),groups=len(good),
                 anchor_n=sum(x for x,_ in narrow),anchor_groups=sum(x>0 for x,_ in narrow),
                 anchor_lines=sum(x for _,x in narrow))
    support["passes"]=support["n"]>=250 and support["groups"]>=20
    out=dict(ledger=ledger,groups=good,support=support,decision="UNASSESSABLE")
    if not support["passes"]:
        return out
    results={}
    for i,key in enumerate(LABELS):
        columns={g:[F(1000*(a-b),r["n"]) for a,b in zip(*r["matches"][key],strict=True)] for g,r in good.items()}
        scores={g:(sum(x),sum(x)) for g,x in columns.items()}
        est=control.roles.statistic(scores,seed+i,audit,1)
        components=[float(sum(z)/len(z)) for z in zip(*columns.values(),strict=True)]
        totals=[[sum(g["matches"][key][a][j] for g in good.values()) for j in range(3)] for a in (0,1)]
        results[key]=dict(totals=totals,component_means=components,effect=est,
                          decision=DIRECTIONS[invented.stage_status(est)])
    a,b=(results[k]["decision"] for k in LABELS)
    return out|dict(results=results,decision=a if a==b else "OPEN")


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    pages=parts=0
    for idx,v in enumerate(VIEWS):
        canonical,inverse={},{}
        groups=defaultdict(lambda:defaultdict(list))
        for loc,r in sorted(entries[v].items()):
            control.remember(zip(r["tokens"],r["units"],strict=True),canonical,inverse)
            groups[r["group"]][r["page"]].extend(ref.half.span(loc,r["tokens"]))
        alphabet={u:chr(0xe000+k) for k,u in enumerate(sorted({c for a in canonical.values() for c in a}))}
        led={}
        for f in sorted({folds[g] for g in groups}):
            fit=ref.hidden.WidthFit([r for g,book in groups.items() if folds[g]!=f
                                     for rows in book.values() for r in rows])
            graphs,metadata=control.graph_pair(fit.familiar,canonical,alphabet,audit)
            tags={k:edit_tags(graphs[k]) for k in LABELS} if audit else {}
            checkpoint(dict(view=v,stage="EDIT_GEOMETRY",fold=f,**metadata))
            for g,book in sorted(groups.items()):
                if folds[g]!=f:
                    continue
                led[g]={}
                for p,rows in sorted(book.items()):
                    frame=ref.parity.divide(rows,audit)
                    held=[[r for r in side if r.word in fit.familiar] for side in frame] if frame else []
                    led[g][p]=[part(r,graphs,tags,audit) for r in held]
                    parts+=len(held)
                    pages+=1
                checkpoint(dict(view=v,stage="LINE_ROLE_REVERSAL",fold=f,group=g,pages=len(book)))
                budget()
        views[v]=describe(led,2021000+100*idx,audit)
    if not owned:
        assert (pages,parts)==(183,252)
        for v,expect in zip(VIEWS,((331,21,221),(3137,38,741)),strict=True):
            p=views[v]["support"]
            assert (p["anchor_n"],p["anchor_groups"],p["anchor_lines"])==expect
    return dict(views=views,geometry=[pages,parts],source_policy_counts=policy,protected_access=False,
                outcome="/".join(views[v]["decision"] for v in VIEWS))


def qualify():
    rows=[(1,"abc","def"),(3,"def","ghi"),(9,"ghi","jkl")]
    graph=ref.Graph({w for _,a,b in rows for w in (a,b)},False)
    tags=edit_tags(graph)
    for audit in (False,True):
        assert pair_counts(rows,graph,audit,tags)==[[2,0,0],[0,0,0]]
        assert pair_counts(rows[::-1],graph,audit,tags)==[[0,0,0],[2,0,0]]
        neutral=[(1,"abc","def"),(3,"abc","def"),(9,"abc","def")]
        point=pair_counts(neutral,graph,audit,tags)
        assert point[0]==point[1]
        words=[r for i,line in enumerate((["abc","def","ghi"],["abc","ghi","def"],
                ["jkl","abc","ghi"]),1) for r in ref.half.span(f"f1r.{i}",line)]
        narrowed=[w for w in words if not (w.line=="f1r.1" and w.cell[1]==1)
                  and not (w.line=="f1r.2" and w.cell[1]==0)]
        assert [(i,t) for i,_,_,t in line_edges(narrowed)]==[(1,False),(3,True)]
    close=[(1,"abc","def"),(3,"dec","ghi"),(9,"gh","jkl")]
    graph=ref.Graph({w for _,a,b in close for w in (a,b)},False)
    tags=edit_tags(graph)
    for audit in (False,True):
        assert pair_counts(close,graph,audit,tags)==[[0,1,1],[0,0,0]]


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
        checks=['exact directional fixture and reversed line assignment','role eligibility and equal opportunities',
                'all disjoint edit categories','two full invented analyses']))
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
