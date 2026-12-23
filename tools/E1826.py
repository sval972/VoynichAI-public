"""Calibrate context sharing against documented historical expansions."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1602 as historical, E1785 as graph

base,encode = historical.base,historical.encode
SOURCE = historical.SOURCES
OUT = 'results/E1826'
REG = 'data/metadata/E1826_registration.json'
PROTOCOL = 'experiments/E1826_HISTORICAL_VARIANT_CONTEXT_PROTOCOL.md'
CODE = 'tools/E1826.py'
MIN_PAGES,CAP,PRIOR = 2,12,25


def digest(*values):
    return sha256(encode(['E1826',*values])).hexdigest()


def half(page):
    return int(digest('half',page)[0],16)%2


def project(rows,budget):
    expansions = defaultdict(set)
    examples = defaultdict(dict)
    bg = [[Counter(),Counter()] for _ in range(2)]
    n=0
    for j,row in enumerate(rows):
        if j%128==0:
            budget()
        fac,dipl = (tuple(map(''.join,row['forms'][f])) for f in ('facs','dipl'))
        for w,d in zip(fac,dipl,strict=True):
            expansions[w].add(d)
        p = row['page']
        k = half(p)
        for i in range(1,len(fac)-1):
            w,rid = fac[i],row['ids'][i]
            ctx = fac[i-1],fac[i+1]
            for c,u in zip(bg[k],ctx,strict=True):
                c[u] += 1
            priority = digest('occurrence',rid)
            current = examples[w].get(p)
            if current is None or priority<current[0]:
                examples[w][p] = (priority,rid,ctx)
            n += 1
    return expansions,examples,bg,n


def candidate_triples(expansions,examples,audit,budget):
    pools = {}
    for w,by_page in examples.items():
        if len(expansions[w])!=1:
            continue
        pages = [[],[]]
        for p in sorted(by_page,key=lambda p:(digest('page',p),p)):
            pages[half(p)].append(p)
        if min(map(len,pages))>=MIN_PAGES:
            pools[w] = pages
    words = set(pools)
    edges = graph.audit_edges(words,budget) if audit else graph.edits.model.edges({w:w for w in words},False,budget)
    neighbors = graph.prior.neighbors(edges)
    labels = {w:next(iter(expansions[w])) for w in words}
    candidates = []
    for a in sorted(words):
        budget()
        ns = neighbors.get(a,())
        rivals = defaultdict(list)
        for c in ns:
            if labels[c]!=labels[a]:
                rivals[len(c)].append(c)
        for b in ns:
            if labels[b]!=labels[a]:
                continue
            for c in rivals[len(b)]:
                triple = a,b,c
                counts = [min(CAP,*(len(pools[w][k]) for w in triple)) for k in range(2)]
                candidates.append((-sum(counts),digest('match',triple),triple,counts))
                assert len(candidates)<200000
    selected,used = [],set()
    for _,_,triple,counts in sorted(candidates):
        known = {labels[w] for w in triple}
        assert len(known)==2
        if known&used:
            continue
        used.update(known)
        chosen = [[[p,examples[w][p][1],examples[w][p][2]] for p in pools[w][k][:counts[k]]]
                  for w in triple for k in range(2)]
        selected.append((triple,chosen))
    return selected,dict(eligible_types=len(words),edges=len(edges),candidates=len(candidates),selected=len(selected))


def distribution(rows,side):
    return Counter(ctx[side] for _,_,ctx in rows)


def probability(w,table,n,background,denom,audit):
    known = w if w in background else None
    assert known is not None or not table[w]
    if audit:
        q = F(background[known]+1,denom)
        return (table[known]+PRIOR*q)/(n+PRIOR)
    return (table[known]*denom+PRIOR*(background[known]+1))/((n+PRIOR)*denom)


def score(left,right,bg,denominators,audit):
    terms = []
    for k in range(2):
        assert len(left[k])==len(right[k]) and len(left[1-k])==len(right[1-k])
        for j in range(2):
            n = len(left[k])
            counts = [distribution(z[k],j) for z in (left,right)]
            for side,test in enumerate((left[1-k],right[1-k])):
                for _,_,ctx in test:
                    w = ctx[j]
                    p,q = [probability(w,z,n,bg[k][j],denominators[k][j],audit) for z in counts]
                    own = (p,q)[side]
                    terms.append(log2(float((p+q)/(2*own))))
    return fsum(terms)/len(terms),len(terms)


def assessment(values,audit):
    gaps = [[r['gains'][0] for r in values],[r['gains'][0]-r['gains'][1] for r in values]]
    result = []
    for j,(v,margin) in enumerate(zip(gaps,(.005,.01),strict=True)):
        n = len(v)
        total = fsum(v)
        mean = total/n
        dels = [(total-x)/(n-1) for x in v]
        bootstrap = base.reference_bootstrap if audit else base.bootstrap
        rows = [dict(group=f'{i:08d}',glyphs=1,gain_bits=x) for i,x in enumerate(v)]
        boot = bootstrap(rows,1826000+j)['summary']
        result.append(dict(mean=mean,deletion=[min(dels),max(dels)],range=[boot['low'],boot['high']],
                           passes=min(mean,*dels)>margin and boot['low']>0))
    # A fixed numerical guard gives exact-zero effects half credit in both phases.
    win = sum(1 if x>1e-12 else 0 if x< -1e-12 else .5 for x in gaps[1])/len(values)
    return dict(true_gain=result[0],matched_advantage=result[1],win_fraction=win,
                passes=all(r['passes'] for r in result) and win>=.60)


def evaluate(raw,run_bytes,audit,budget,checkpoint,owned):
    rows,lineage = historical.historical.paired_runs(BytesIO(raw),BytesIO(run_bytes),audit,budget,not owned)
    expansions,examples,bg,interior = project(rows,budget)
    del rows
    checkpoint(dict(stage='INPUT',counts=lineage['statuses'],interior=interior))
    selected,sizes = candidate_triples(expansions,examples,audit,budget)
    values,pages = [],set()
    denom = [[z.total()+len(z)+1 for z in q] for q in bg]
    for (a,b,c),samples in selected:
        budget()
        assert len(samples)==6
        assert all(half(p)==i%2 for i,z in enumerate(samples) for p,_,_ in z)
        pages.update(p for z in samples for p,_,_ in z)
        values.append(dict(visible_sha=[digest('form',w) for w in (a,b,c)],
                           expanded_sha=[digest('expansion',next(iter(expansions[w]))) for w in (a,c)],
                           sample_sha=digest('samples',[[[p,r] for p,r,_ in z] for z in samples]),
                           neighbors=4*sum(len(z) for z in samples[:2]),sizes=[len(z) for z in samples[:2]]))
    n = sum(r['neighbors'] for r in values)
    support = len(values)>=20 and len(pages)>=20 and n>=400
    checkpoint(dict(stage='MATCH',sizes=sizes,pages=len(pages),neighbors=n,support=support))
    state = 'UNASSESSABLE_HISTORICAL_VARIANT_CONTEXT'
    decision = {}
    if support:
        for (_,samples),receipt in zip(selected,values,strict=True):
            gains = [score(samples[:2],samples[j:j+2],bg,denom,audit) for j in (2,4)]
            assert all(count==receipt['neighbors'] for _,count in gains)
            receipt['gains'] = [value for value,_ in gains]
        decision = assessment(values,audit)
        state = 'HISTORICAL_VARIANT_CONTEXT_CALIBRATED' if decision['passes'] else 'HISTORICAL_VARIANT_CONTEXT_UNRESOLVED'
    return dict(outcome=state,decision=dict(status=state,**decision),views={},sizes=sizes,support=support,
                pages=len(pages),neighbors_per_arm=n,interior=interior,ambiguous=sum(len(z)>1 for z in expansions.values()),
                lineage=lineage,triples=values)


def fixture():
    records,runs = [],[]
    def add(p,facs,dipl):
        j = len(runs)
        ids = []
        for f,d in zip(facs,dipl,strict=True):
            i = len(records)
            rid = f'owned{i}'
            ids.append(rid)
            changed = f!=d
            records.append(dict(record_id=rid,byte_start=i,page_event_path=p,line_event_path=f'l{j}',
                status='accepted',facs=f,dipl=d,**{'class':'marked_changed' if changed else 'unchanged'},
                outside_chunks=['',''] if changed else [f],
                spans=[dict(facs=dict(text=f),dipl=dict(text=d))] if changed else []))
        runs.append(dict(run_id=f'run{j}',record_ids=ids,page_event_path=p,line_event_path=f'l{j}'))
    for j in range(123):
        p = f'ownedpage{j}'
        for k in range(24):
            prefix = chr(0x100+k)*2
            for i,suffix in enumerate('abc'):
                focal = prefix+suffix
                truth = prefix+'expanded' if i<2 else focal
                around = ('west','east') if i<2 else ('north','south')
                add(p,[around[0],focal,around[1]],[around[0],truth,around[1]])
        for _ in range(89):
            add(p,['ordinary','background','words'],['ordinary','background','words'])
    assert len(records)>=59158
    return tuple(b''.join(map(encode,q)) for q in (records,runs))


def qualify():
    p = next(f'p{i}' for i in range(40) if half(f'p{i}')==0)
    q = next(f'q{i}' for i in range(40) if half(f'q{i}')==1)
    assert p!=q and half(p)!=half(q)
    for audit in (False,True):
        a = Counter(x=2,y=1)
        b = Counter(x=1)
        v = sum(probability(w,b,1,a,6,audit) for w in ('x','y','z'))
        assert abs(v-1)<1e-12
        bg = [[a,a],[a,a]]
        selected = [[[p,'p',('x','x')]],[[q,'q',('x','x')]]]
        other = [[[p,'u',('y','y')]],[[q,'v',('y','y')]]]
        assert score(selected,selected,bg,[[6,6],[6,6]],audit)==(0.,8)
        assert score(selected,other,bg,[[6,6],[6,6]],audit)[0]<0
        assert score([selected[0],other[1]],[other[0],selected[1]],bg,[[6,6],[6,6]],audit)[0]>0
        es = {w:{d} for w,d in (('aa','A'),('ab','A'),('ac','B'),('a','C'))}
        es['ad'] = {'A','D'}
        pools = {w:{x:('0',x,('x','y')) for x in (f'p{i}' for i in range(30))} for w in es}
        candidates,sizes = candidate_triples(es,pools,audit,lambda:None)
        assert len(candidates)==1 and sizes['eligible_types']==4 and sizes['candidates']==2
        assert set(candidates[0][0])=={'aa','ab','ac'}


def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,historical.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,h in sources.items():
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='HISTORICAL_E013_DERIVED')))
                journal.flush()
                consumed.append(path)
                inputs.append(historical.read(path,h))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,audit,budget,checkpoint,owned)
        budget()
        return historical.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    sources = {}
    for name,data in zip(('alignment','runs'),fixture(),strict=True):
        path = f'{out}/{name}.jsonl.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(data,mtime=0))
        sources[path] = base.sha(path)
    for audit in (False,True):
        receipt = run_once(sources,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['support'] and r['sizes']['selected']==24 and r['lineage']['original_pages']==123
    assert r['decision']['matched_advantage']['passes'] and r['decision']['win_fraction']==1
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['normalization and distinct-context penalty','ambiguity and unmatched width refusal',
                'distinct page halves','same-expansion direction and output at full invented size']))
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
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()
