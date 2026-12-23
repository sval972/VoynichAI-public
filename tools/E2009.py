"""Check the two-spelling shared-state bound in aligned historical writing."""
from fractions import Fraction as F
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1989 as historical, E1985 as fitpack, E1991 as seed

history=historical.history
base,page,encode,ref,roles=historical.base,historical.page,historical.encode,historical.ref,historical.roles
SOURCE,FORMS=historical.SOURCE,historical.FORMS
OUT='results/E2009'
REG='data/metadata/E2009_registration.json'
PROTOCOL='experiments/E2009_HISTORICAL_TWO_SPELLING_CAPACITY_PROTOCOL.md'
CODE='tools/E2009.py'
Q=fitpack.Q
A=Q*Q


def positive_cap(common,graph,audit):
    exact,sub,indel=seed.event_masses(common,common,graph,audit)
    cap=max(0,exact-sub-indel)
    mass=sum(common.values())
    if audit and mass:
        scaled=F(mass,Q)**2*max(F(0),F(exact-sub-indel,mass**2))
        assert scaled==F(cap,A)
    assert 0<=cap<=mass**2
    return dict(cap_unit=cap,common_mass=mass,common_products=[exact,sub,indel])


def contrasts(target,donors,fit,graph,audit,budget):
    counts={k:nums for k,nums in roles.role_counts(target,graph,audit).items() if k[0]!=k[1]}
    n=sum(a[0] for a in counts.values())
    if not n:
        return dict(cross=0,roles=[],observed=[0,0,0],independent=[0,0,0],
                    cap_unit=0,common_mass=0,common_products=[0,0,0])
    present=sorted({x.cell[1] for x in target})
    q=ref.local_profiles(donors,fit,present,audit)
    laws={r:fitpack.integer_law(row,audit) for r,row in q.items()}
    del q
    budget()
    cells=[]
    for (r,s),(k,*obs) in counts.items():
        factors=seed.event_masses(laws[r],laws[s],graph,audit)
        cells.append(dict(roles=[r,s],n=k,observed=obs,products=factors))
    independent=[sum(c['n']*c['products'][i] for c in cells) for i in range(3)]
    observed=[sum(c['observed'][i] for c in cells) for i in range(3)]
    common={w:min(row[w] for row in laws.values()) for w in fit.familiar}
    cap=positive_cap(common,graph,audit)
    return dict(cross=n,roles=cells,observed=observed,independent=independent)|cap


def score_page(segments,fits,audit,budget):
    known=[[r for r in side if all(x.word in spec[0].familiar
                                  for x,spec in zip(r[1:],fits,strict=True))] for side in segments]
    parts=[]
    for i,choice in enumerate(known):
        forms={v:contrasts([r[j+1] for r in choice],[r[j+1] for r in known[1-i]],
                           fit,graph,audit,budget) for j,(v,(fit,graph)) in enumerate(zip(FORMS,fits,strict=True))}
        a,b=(forms[v] for v in FORMS)
        assert a['cross']==b['cross']
        assert [(c['roles'],c['n']) for c in a['roles']]==[(c['roles'],c['n']) for c in b['roles']]
        parts.append(dict(forms=forms,pair_opportunities=a['cross'],familiar=len(choice),
            changed=sum(x.word!=y.word for _,x,y in choice),
            aligned_sha256=sha256(encode([(rid,x.line,x.index,x.cell[1]) for rid,x,y in choice])).hexdigest()))
    return parts


def aggregate(parts,form):
    held=[p['forms'][form] for p in parts if p['pair_opportunities']]
    n=sum(r['cross'] for r in held)
    o=[sum(r['observed'][i] for r in held) for i in range(3)]
    q=[sum(r['independent'][i] for r in held) for i in range(3)]
    cap=sum(r['cross']*r['cap_unit'] for r in held)
    s=(o[1]+o[2]-o[0])*A-(q[1]+q[2]-q[0])
    return dict(n=n,observed=o,independent=q,contrast=str(F(1000*s,A*n)),
                cap=str(F(1000*cap,A*n)),residual=str(F(1000*(s-cap),A*n)),
                cap_numerator=cap,contrast_numerator=s)


def evaluate(raw,audit,budget,checkpoint,owned):
    rows,lineage=historical.lines_from(raw,audit,budget,owned)
    population,geometry=historical.project(rows,owned)
    fold_of={p:history.control.history_fold(p) for p in population}
    ledger,fitting={},{}
    for f in sorted(set(fold_of.values())):
        seed_pages=[p for p in population if fold_of[p]!=f]
        fits=[]
        sizes=[]
        for j in range(len(FORMS)):
            fit=ref.hidden.WidthFit([row[j+1] for p in seed_pages for part in population[p] for row in part])
            budget()
            graph=ref.Graph(fit.familiar,audit)
            fits.append((fit,graph))
            sizes.append(dict(types=len(fit.familiar),edges=list(map(len,graph.edges))))
            budget()
        fitting[str(f)]=sizes
        checkpoint(dict(stage='FIT_DONE',fold=f,forms=sizes))
        for p in sorted(p for p in population if fold_of[p]==f):
            r=ledger[p]=geometry[p]|dict(fold=f)
            if r['both_parities']:
                r['parts']=score_page(population[p],fits,audit,budget)
            checkpoint(dict(stage='HISTORICAL_TWO_FORM_CAP',page=p,fold=f,eligible=r['both_parities']))
    held={p:r['parts'] for p,r in ledger.items() if sum(x['pair_opportunities'] for x in r.get('parts',[]))}
    support=dict(pages=len(held),pairs=sum(r['pair_opportunities'] for rows in held.values() for r in rows),
                 changed_positions=sum(r['changed'] for rows in held.values() for r in rows),
                 changed_pages=sum(any(r['changed'] for r in rows) for rows in held.values()))
    if not owned:
        assert (support['pages'],support['pairs'],support['changed_positions'])==(119,173528,7783)
    support['passes']=support['pages']>=25 and support['pairs']>=5000
    support['change_passes']=support['changed_pages']>=25 and support['changed_positions']>=100
    result=dict(ledger=ledger,lineage=lineage,fits=fitting,support=support,protected_access=False,quanta=Q,
                source_size=dict(records=raw.count(b'\n'),decoded_bytes=len(raw)))
    if not support['passes']:
        return result|dict(outcome='UNASSESSABLE',paired='UNASSESSABLE')
    numbers={v:{p:aggregate(rows,v) for p,rows in held.items()} for v in FORMS}
    stats={}
    for j,v in enumerate(FORMS):
        records=numbers[v]
        effects={p:[F(r['residual'])]*2 for p,r in records.items()}
        t=roles.statistic(effects,2009000+100*j,audit,1)
        stats[v]=t|dict(contrast_mean=fsum(float(F(r['contrast'])) for r in records.values())/len(held),
                        cap_mean=fsum(float(F(r['cap'])) for r in records.values())/len(held),
                        decision='EXCLUDED' if t['positive'] else 'OPEN')
    a,b=[stats[v]['positive'] for v in FORMS]
    number=int(a)+int(b)
    outcome=('NO_EXCLUSION','ONE_EXCLUDED','BOTH_EXCLUDED')[number]
    paired='UNASSESSABLE'
    difference={}
    if support['change_passes']:
        left,right=[numbers[v] for v in FORMS]
        diffs={p:[F(right[p]['residual'])-F(left[p]['residual'])]*2 for p in held}
        difference=roles.statistic(diffs,2009200,audit,1)
        paired=next((label for key,label in (('positive','EXPANSION_INCREASE'),('negative','EXPANSION_DECREASE'),
                    ('equivalent','PRACTICAL_EQUIVALENCE')) if difference[key]),'OPEN')
    return result|dict(outcome=outcome,numbers=numbers,forms=stats,paired=paired,difference=difference)


def edit(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        change=[i]
        for j,y in enumerate(b,1):
            change.append(min(change[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=change
    return row[-1]


def qualify():
    vocab=('aaa','aab','aa','ab','aba','bb','caaaa','cccc')
    w={s:(i+1)*17 for i,s in enumerate(vocab)}
    for audit in (False,True):
        graph=ref.Graph(set(vocab),audit)
        p,q,s=seed.event_masses(w,w,graph,audit)
        exact=sum(v*v for v in w.values())
        subst=sum(x*y for a,x in w.items() for b,y in w.items() if len(a)==len(b) and edit(a,b)==1)
        insert=sum(x*y for a,x in w.items() for b,y in w.items() if len(a)!=len(b) and edit(a,b)==1)
        assert (p,q,s)==(exact,subst,insert)
        z=positive_cap(w,graph,audit)
        assert z['cap_unit']==max(0,exact-subst-insert)
        pure=positive_cap({s:17*(s=='aaa') for s in vocab},graph,audit)
        assert pure['cap_unit']==17**2
        both=positive_cap({s:10*(s in ('aaa','aab')) for s in vocab},graph,audit)
        assert both['cap_unit']==0
        pack=fitpack.integer_law({'a':F(1,3),'b':F(1,3),'c':F(1,3)},audit)
        assert pack['a']==pack['c']+1 and sum(pack.values())==Q
    historical.qualify()


def fixture():
    rec=historical.historical.historical.historical.previous.rec
    rng=Random(2009005)
    alphabet='abcdefghijkl'
    def code(j):
        word=''
        n=j
        for _ in range(4):
            n,i=divmod(n,len(alphabet))
            word+=alphabet[i]
        return word+'ka'*(j//200%5)
    stock=[code(j) for j in range(6200)]
    index=0
    for p in range(119):
        pid=f'held-historical-{p}'
        for j in range(33):
            eligible=j<14+(p<23)
            for k in range(16):
                if not eligible and k==15:
                    yield rec(index,pid,j,'',excluded=True)
                else:
                    si=rng.randrange(70 if k%5==0 else len(stock))
                    word=stock[si]
                    yield rec(index,pid,j,word,'ee' if (k+p+j)%4==0 else None)
                index+=1


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        cap_seconds,cap_mib=(600,384) if owned else (900,512)
        if peak>=cap_mib*1024**2 or time.monotonic()-start>=cap_seconds:
            raise RuntimeError(f'time or memory cap exceeded at {time.monotonic()-start:.3f} seconds, {peak} bytes')
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest,
                       role="DERIVED_E013_PAIRED_HISTORICAL"))
            consumed.append(path)
            raw=history.historical.historical.read(path,digest)
            result=evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",
            dict(freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
                 remaining_passes_retired=True,elapsed=time.monotonic()-start))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented_historical.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result['support']['passes'] and result['support']['change_passes']
        assert result['source_size']['records']==62832 and len(result['ledger'])==119
        assert min(x['types'] for f in result['fits'].values() for x in f)>=4500
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact disjoint edit classes and cap normalization", "packed common role mass",
                "known paired markers and original exclusions", "119-page complete producer and auditor qualification"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
