"""Compare direct and factored local spelling laws at identical width marginals."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1986 as roles

base,page,encode,markers=roles.base,roles.page,roles.encode,roles.markers
ref,bounds=roles.ref,roles.prior
SOURCE,VIEWS=roles.SOURCE,roles.VIEWS
OUT="results/E1990"
REG="data/metadata/E1990_registration.json"
PROTOCOL="experiments/E1990_DIRECT_LOCAL_WORDS_PROTOCOL.md"
CODE="tools/E1990.py"
MODELS=("FACTORED","DIRECT")
EVENTS=roles.EVENTS[:3]
AREA=bounds.AREA
CROSS={"ZL_EVA":(30633,10.929345292576011),"IT_EVA":(220169,5.894285580163695)}


def width_marginal(prob):
    by=defaultdict(F)
    for w,v in prob.items():
        by[len(w)]+=v
    return dict(by)


def direct(q,counts,audit):
    n=counts.total()
    assert counts.keys()<=q.keys()
    if audit and n:
        local={w:F(counts[w],n) for w in q}
        rate=F(n,20+n)
        result={w:(1-rate)*v+rate*local[w] for w,v in q.items()}
    else:
        result={w:(20*v+counts[w])/(20+n) for w,v in q.items()}
    assert sum(result.values())==1 and min(result.values())>0
    return result


def make_laws(donors,fit,prior,needed,audit):
    factored=ref.local_profiles(donors,fit,needed,audit)
    counts=defaultdict(Counter)
    for x in donors:
        counts[x.cell[1]][x.word]+=1
    new={r:direct(prior[r],counts[r],audit) for r in needed}
    for r in needed:
        assert width_marginal(factored[r])==width_marginal(new[r])
    return factored,new


def part(target,donors,fit,prior,graph,audit):
    role_set={x.cell[1] for x in target}
    factored,other=make_laws(donors,fit,prior,role_set,audit)
    changed={r:factored[r]!=other[r] for r in role_set}
    donor_words={x.word for x in donors}
    flags=[[],[],[]]
    fact_scores=[[],[],[]]
    direct_scores=[[],[],[]]
    for s in target:
        r,w=s.cell[1],s.word
        category=1 if w in donor_words else 2
        a,b=log2(factored[r][w]),log2(other[r][w])
        for panel in (0,category):
            flags[panel].append(changed[r])
            fact_scores[panel].append(a)
            direct_scores[panel].append(b)
    scores=[dict(n=len(items),changed=sum(items),factored=round(fsum(a),10),direct=round(fsum(b),10))
            for items,a,b in zip(flags,fact_scores,direct_scores,strict=True)]
    observed=roles.role_counts(target,graph,audit)
    pairs=sum(x[0] for x in observed.values())
    exacts=[sum(x[j+1] for x in observed.values()) for j in range(3)]
    cross={k:x for k,x in observed.items() if k[0]!=k[1]}
    packed=[bounds.enclosure(z) for z in (factored,other)]
    expected=[[[0,0] for j in range(3)] for _ in MODELS]
    for (r,s),(n,*_) in cross.items():
        for k,q in enumerate(packed):
            for j,(lo,hi) in enumerate(bounds.relations(q[r],q[s],graph,audit)):
                expected[k][j][0]+=n*lo
                expected[k][j][1]+=n*hi
    return dict(familiar=len(target),all_pairs=pairs,all_observed=exacts,
                cross_pairs=sum(x[0] for x in cross.values()),
                cross_observed=[sum(x[j+1] for x in cross.values()) for j in range(3)],scores=scores,
                expected=expected,known_sha256=sha256(encode([(s.line,s.index) for s in target])).hexdigest())


def page_result(rows,fit,prior,graph,audit):
    frame=ref.parity.divide(rows,audit)
    info=dict(original_slots=len(rows),original_stock_sha=sha256(encode(
        [[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())
    if not frame:
        return info|dict(status="INSUFFICIENT_PARITY_LINES")
    a,b=[[x for x in seq if x.word in fit.familiar] for seq in frame]
    return info|dict(status="SCORED",parts=[part(a,b,fit,prior,graph,audit),part(b,a,fit,prior,graph,audit)])


def score_summary(groups,seed,audit,owned):
    sizes=[sum(r["scores"][0]["changed"] for r in a) for a in groups.values()]
    support=dict(slots=sum(sizes),groups=sum(n>0 for n in sizes))
    support["passes"]=support["slots"]>=200 and support["groups"]>=25
    if not support["passes"]:
        return dict(score_support=support)
    effects={}
    for i,label in enumerate(("ALL","DONOR_VISIBLE","DONOR_ABSENT")):
        values={}
        for g,a in groups.items():
            rows=[q["scores"][i] for q in a]
            n=sum(x["n"] for x in rows)
            if n:
                values[g]=fsum(x["direct"]-x["factored"] for x in rows)/n
        if len(values)<2:
            continue
        z=roles.inference.interval(values,seed+i,audit,.02)
        z.pop("passes")
        effects[label]=dict(groups=len(values),**z)
    return dict(score_support=support,scores=effects)


def rate_summary(groups,seed,audit,v,owned):
    table={}
    for g,seq in groups.items():
        n=sum(x["cross_pairs"] for x in seq)
        if not n:
            continue
        scale=F(1000,n)
        obs=[sum(x["cross_observed"][i] for x in seq)*scale for i in range(3)]
        expected=[[[F(sum(x["expected"][k][j][i] for x in seq),AREA)*scale
                    for i in (0,1)] for j in range(3)] for k in range(2)]
        table[g]=(n,obs,expected)
    support=dict(pairs=sum(x[0] for x in table.values()),groups=len(table))
    support["passes"]=support["pairs"]>=5000 and support["groups"]>=25
    if not owned:
        assert support["pairs"]==CROSS[v][0]
        old=sum(a[0]-sum(b[0][0])/2 for _,a,b in table.values())/len(table)
        assert abs(float(old)-CROSS[v][1])<1e-8
    if not support["passes"]:
        return dict(rate_support=support)
    rates={}
    for k,mode in enumerate(MODELS):
        rates[mode]={name:roles.statistic({g:[obs[j]-v for v in reversed(q[k][j])]
                     for g,(_,obs,q) in table.items()},seed+10+3*k+j,audit,1)
                     for j,name in enumerate(EVENTS)}
        vals={g:[obs[0]-2*v for v in reversed(q[k][0])] for g,(_,obs,q) in table.items()}
        rates[mode]["SYMMETRIC_EXACT"]=roles.statistic(vals,seed+20+k,audit,1)
    return dict(rate_support=support,rates=rates)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,v in enumerate(VIEWS):
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[v].items()):
            group,fold=r["group"],r["fold"]
            assert fold_of.setdefault(group,fold)==fold
            groups[group][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        ledger={}
        for f in sorted(set(fold_of.values())):
            fit=ref.hidden.WidthFit([r for g,b in groups.items() if fold_of[g]!=f
                                    for seq in b.values() for r in seq])
            prior=ref.local_profiles([],fit,{0,1,2},audit)
            graph=ref.Graph(fit.familiar,audit)
            for g,x in sorted(groups.items()):
                if fold_of[g]==f:
                    ledger[g]={p:page_result(seq,fit,prior,graph,audit) for p,seq in x.items()}
                    budget()
                    checkpoint(dict(view=v,group=g,stage="WIDTH_MATCHED_WORDS",pages=len(x)))
        parts={g:ref.full.all_parts(b) for g,b in ledger.items()}
        seq=[p for x in parts.values() for p in x]
        count=dict(familiar=sum(p["familiar"] for p in seq),pairs=sum(p["all_pairs"] for p in seq),
                   observed=[sum(p["all_observed"][k] for p in seq) for k in range(3)],parts=len(seq))
        if not owned:
            a,b,c,_=bounds.EXPECTED[v]
            assert (count["familiar"],count["pairs"],count["observed"])==(a,b,c)
        seed=1990000+100*i
        views[v]=dict(ledger=ledger,total=count)|score_summary(parts,seed,audit,owned)|rate_summary(parts,seed,audit,v,owned)
    if not owned:
        assert sum(len(b) for x in views.values() for b in x["ledger"].values())==183
        assert sum(x["total"]["parts"] for x in views.values())==252
    result=dict(views=views,source_policy_counts=policy,protected_access=False,quanta=AREA)
    outcome="UNASSESSABLE" if not all(x["score_support"]["passes"] for x in views.values()) else "OPEN"
    if outcome=="OPEN":
        probe=[x["scores"]["ALL"] for x in views.values()]
        for direction,name in (("positive","DIRECT_SCORES"),("negative","FACTORED_SCORES")):
            if all(v[direction] for v in probe):
                outcome=name
    rates={mode:dict(
        independent=all(x.get("rates",{}).get(mode,{}).get(q,{}).get("equivalent",False)
                        for x in views.values() for q in EVENTS),
        symmetric_excluded=all(x.get("rates",{}).get(mode,{}).get("SYMMETRIC_EXACT",{}).get("positive",False)
                               for x in views.values()))
           for mode in MODELS}
    return result|dict(outcome=outcome,rate_decisions=rates)


def qualify():
    words=["aa","ab","bb","aab","aba","abb"]
    locations=[(f"l{i}",words[i%3:]+words[:i%3]) for i in range(12)]
    all_slots=[r for locus,row in locations for r in ref.half.span(locus,row)]
    fit=ref.hidden.WidthFit(all_slots)
    donors=all_slots[:9]
    prior=ref.local_profiles([],fit,{0,1,2},False)
    aa,ab=make_laws(donors,fit,prior,{0,1,2},False)
    assert (aa,ab)==make_laws(donors,fit,prior,{0,1,2},True)
    assert any(aa[r]!=ab[r] for r in aa)
    for r in aa:
        assert sum(aa[r].values())==sum(ab[r].values())==1
        assert width_marginal(aa[r])==width_marginal(ab[r])


def fixture():
    yield from ref.hidden.fixture()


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
        assert all(v["score_support"]["passes"] and v["rate_support"]["passes"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['exact width marginals', 'normalized direct and factored laws', 'matched word scores and role-rate scope',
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
