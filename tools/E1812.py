"""Transfer substitution preferences from recorded disagreements to held lines."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1807 as aligned_slots, E1810 as score

prior,agreement = score.prior,score.agreement
base,page,edits,aligned,encode = score.base,score.page,score.edits,score.aligned,score.encode
matched,bound,learned = score.matched,score.bound,score.learned
SOURCE,RUNTIME = score.SOURCE,score.RUNTIME
OUT = 'results/E1812'
REG = 'data/metadata/E1812_registration.json'
PROTOCOL = 'experiments/E1812_DISAGREEMENT_TO_SUBSTITUTION_TRANSFER_PROTOCOL.md'
CODE = 'tools/E1812.py'
STRENGTH = 20


def interior(template):
    n,i,_ = template
    return 0<i<n-1


def disagreement(slots,mapping,edges):
    unique = {(g,*sorted(mapping[w] for w in words)) for _,g,_,_,words in slots
              if all(w in mapping for w in words)}
    exposure,changes = Counter(),Counter()
    templates,groups = set(),set()
    complete = 0
    for g,a,b in sorted(unique):
        if len(a)!=len(b) or len(a)<3:
            continue
        complete += 1
        exposure.update(a[1:-1])
        exposure.update(b[1:-1])
        item = edges.get((a,b))
        if item is not None and interior(item[0]):
            template,pair = item
            changes[pair] += 1
            templates.add(template)
            groups.add(g)
    return exposure,changes,templates,dict(pairs=changes.total(),groups=len(groups),exposure_pairs=complete,
                                          exposure_symbols=exposure.total(),blocked_templates=len(templates))


def estimates(exposure,changes,alphabet,audit):
    letters = {a:exposure[a]+1 for a in sorted(alphabet)}
    pairs = {(a,b):letters[a]*letters[b] for a,b in combinations(letters,2)}
    denom = sum(pairs.values())
    observed_end = Counter()
    for (a,b),n in changes.items():
        observed_end.update({a:n,b:n})
    background = {p:F(n,denom) for p,n in pairs.items()}
    if audit:
        endpoints = {a:sum(q for p,q in background.items() if a in p)/2 for a in letters}
    else:
        total = sum(letters.values())
        endpoints = {a:F(n*(total-n),2*denom) for a,n in letters.items()}
    assert sum(background.values())==sum(endpoints.values())==1
    n = changes.total()
    pair_p = {p:(changes[p]+STRENGTH*q)/(n+STRENGTH) for p,q in background.items()}
    end_p = {a:(observed_end[a]+2*STRENGTH*q)/(2*n+2*STRENGTH) for a,q in endpoints.items()}
    assert sum(pair_p.values())==sum(end_p.values())==1
    return [{('s',a):log(end_p[a]/q) for a,q in endpoints.items()},
            {('p',*p):log(pair_p[p]/q) for p,q in background.items()}]


def eligible_test(counts,pool,blocked):
    return [(g,k,p,n) for (_,g,k,p),n in sorted(counts.items())
            if interior(k[1]) and k[1] not in blocked and k in pool and p in pool[k]]


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        out = 'UNASSESSABLE_ALIGNMENT'
        return dict(outcome=out,decision=dict(status=out),views={},alignment=lineage,source_policy_counts=policy)
    slots,excluded = aligned_slots.aligned_slots(rows,lineage)
    sites,scope = agreement.shared_tails(*entries.values(),audit)
    common = {l for l,_ in sites}
    page_slots = prior.tails.common_lines(entries)
    groups = {v:{} for v in rows}
    templates = {v:set() for v in rows}
    receipts = {}
    for held in sorted({r['fold'] for z in rows.values() for r in z}):
        budget()
        fits,test = {},{}
        for v,z in rows.items():
            train = [r for r in z if r['fold']!=held]
            test[v] = [r for r in z if r['fold']==held]
            assert not ({r['group'] for r in train}&{r['group'] for r in test[v]})
            fits[v],_ = matched.prior.fit(train,audit,budget)
        stock = set.intersection(*(r['stock'] for r in fits.values()))
        form = {w:prior.spelling(w,audit) for w in sorted(stock)}
        stage = {w:a for w,(a,_) in form.items()}
        mapping = {w:b for w,(_,b) in form.items()}
        graph = edits.model.edges({w:w for w in set(mapping.values())},audit,budget)
        edges = score.signatures(graph)
        training = [q for f,z in slots.items() if f!=held for q in z]
        assert not ({q[1] for q in training}&{r['group'] for z in test.values() for r in z})
        exposure,changes,blocked,receipt = disagreement(training,mapping,edges)
        qualifies = receipt['pairs']>=15 and receipt['groups']>=8
        receipt['qualified'] = qualifies
        if qualifies:
            alphabet = set(''.join(sorted(set(mapping.values()))))
            model = estimates(exposure,changes,alphabet,audit)
            receipt['changes'] = [[list(p),n] for p,n in sorted(changes.items())]
            receipt['coefficients'] = [[[list(k),x] for k,x in m.items()] for m in model]
            laws = {v:{c:{w:max(1,round(x*score.SCALE)) for w,x in prior.normalized.pushforward(p,mapping,audit).items()}
                        for c,p in learned.marginal(f,stock,audit).items()} for v,f in fits.items()}
            pools = score.alternative_pools(laws,edges)
            pages = [(held,g,[l for l,_ in lines if l in common])
                     for (g,_),lines in sorted(page_slots[held].items())]
            obs = [score.observed(z,stock,mapping,stage,pages,edges,audit,budget) for z in test.values()]
            assert obs[0]==obs[1]
            pool = next(iter(pools.values()))
            cases = eligible_test(obs[0],pool,blocked)
            receipt['held_before_mask'] = obs[0].total()
            receipt['held_events'] = sum(n for _,_,_,n in cases)
            receipt['held_templates'] = len({k[1] for _,k,_,_ in cases})
            for v,p in pools.items():
                assert not (groups[v].keys()&{g for g,_,_,_ in cases})
                groups[v].update(score.compare(cases,p,model,audit))
                templates[v].update(k[1] for _,k,_,_ in cases)
        receipts[str(held)] = receipt
        checkpoint(dict(fold=held,pairs=receipt['pairs'],groups=receipt['groups'],qualified=qualifies))
    views = {v:score.summarize(z,templates[v],1812000+i,audit) for i,(v,z) in enumerate(groups.items())}
    out = 'UNASSESSABLE_DISAGREEMENT_TRANSFER'
    if all(r['qualified'] for r in receipts.values()) and all(r['support'] for r in views.values()):
        out = 'UNRESOLVED_DISAGREEMENT_TRANSFER'
        def wins(m,z):
            comparisons = [z['contrasts'][m+'-'+a] for a in score.MODELS if a!=m]
            return z['calibration'][m]['passes'] and all(q['mean']>.02 and q['range'][0]>0
                       and q['deletion'][0]>0 for q in comparisons)
        for m in ('SIGN','PAIR'):
            if all(wins(m,z) for z in views.values()):
                out = m+'_DISAGREEMENT_TRANSFER_FAVORED'
    return dict(outcome=out,decision=dict(status=out),views=views,fits=receipts,agreement=scope,
                alignment=dict(lines=lineage['lines'],exclusions=dict(excluded)),source_policy_counts=policy)


def qualify():
    forms = ('daa','dba','dda','dea')
    stock = dict(zip(forms,forms,strict=True))
    edges = score.signatures(set(combinations(forms,2)))
    slots = [('p','g','a',('r',0),('daa','dba')),('p','g','b',('r',0),('dba','daa'))]
    x,c,t,z = disagreement(slots,stock,edges)
    assert x==Counter(a=1,b=1) and c==Counter({('a','b'):1})
    assert t=={(3,1,'da')} and z['pairs']==1 and z['groups']==1
    a,b = [estimates(dict.fromkeys('abde',12),Counter({('a','b'):60,('d','e'):60}),set('abde'),k)
           for k in (False,True)]
    assert a==b and all(x==0 for x in a[0].values())
    pairs = list(combinations('abde',2))
    k = (('r',0),(3,1,'zz'))
    q = score.compare([('held',k,p,50 if p in (('a','b'),('d','e')) else 1) for p in pairs],
                      {k:dict.fromkeys(pairs,1)},a,True)['held']
    assert q['score'][2]>q['score'][1]+q['n']*.1
    records = Counter({(0,'g',k,('a','b')):1})
    assert eligible_test(records,{k:dict.fromkeys(pairs,1)},{k[1]})==[]
    assert len(eligible_test(records,{k:dict.fromkeys(pairs,1)},set()))==1


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fits'])==5 and len(r['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
         checks=['deduplication and exact exposure law','pair-specific known answer and proper scoring',
                 'held template exclusion','full invented audit']))
    print(out+'/qualification.json')


def main():
    runtime = dict(interpreter=Path(sys.executable).relative_to(ROOT).as_posix(),
                   python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__)
    assert base.load(RUNTIME)==runtime
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
