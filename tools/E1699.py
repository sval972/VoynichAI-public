"""Bound typed run duration after arbitrary visible uncertainty changes."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1697 as aligned

page,base,edits,encode = aligned.page,aligned.base,aligned.edits,aligned.encode
SOURCE = aligned.SOURCE
OUT = 'results/E1699'
REG = 'data/metadata/E1699_registration.json'
PROTOCOL = 'experiments/E1699_VISIBLE_UNCERTAINTY_RUN_FLOOR_PROTOCOL.md'
CODE = 'tools/E1699.py'
SIGNS = ('i','e')
BUDGETS = ('MAX','SUM')


def runs(word,sign,audit):
    if audit:
        offset = 0
        spans = []
        for c,glyphs in groupby(word):
            n = sum(1 for _ in glyphs)
            if c==sign:
                spans.append((offset,offset+n))
            offset += n
    else:
        spans = [(m.start(),m.end()) for m in re.finditer(sign+'+',word)]
    internal = [b-a for a,b in spans if a>0 and b<len(word)]
    edge = sum(b-a for a,b in spans if a==0 or b==len(word))
    return internal,edge


def project(entries,lineage,audit,budget):
    groups = {s:defaultdict(lambda:[0]*5) for s in SIGNS}
    totals = Counter()
    receipts = []
    for line in lineage['receipts']:
        budget()
        l,g = line['locus'],line['group']
        a,b = [entries[v][l]['tokens'] for v in edits.VIEWS]
        used_a,used_b = set(),set()
        anchored = {s:[] for s in SIGNS}
        loose = {s:0 for s in SIGNS}
        discordant,unmapped = [0,0],0
        for i,j,h1,h2,_,_ in line['matched']:
            assert i not in used_a and j not in used_b
            used_a.add(i)
            used_b.add(j)
            x,y = a[i],b[j]
            assert (edits.word_hash(x),edits.word_hash(y))==(h1,h2)
            if x==y:
                totals['exact_matches'] += 1
                for s in SIGNS:
                    observed,edge = runs(x,s,audit)
                    anchored[s].extend([i,j,n] for n in observed)
                    loose[s] += edge
            else:
                totals['discordant_matches'] += 1
                discordant[0] += max(len(x),len(y))
                discordant[1] += len(x)+len(y)
        left = [len(w) for i,w in enumerate(a[1:],1) if i not in used_a]
        right = [len(w) for j,w in enumerate(b[1:],1) if j not in used_b]
        unmapped = sum(left)+sum(right)
        totals['unmapped_ZL'] += len(left)
        totals['unmapped_IT'] += len(right)
        receipts.append(dict(locus=l,group=g,discordant_chars=discordant,unmapped_chars=[sum(left),sum(right)],
                             anchored=anchored,edge_chars=loose))
        for s in SIGNS:
            lengths = [n for _,_,n in anchored[s]]
            vals = [len(lengths),sum(n>=2 for n in lengths),sum(n>=3 for n in lengths),
                    unmapped+discordant[0]+loose[s],unmapped+discordant[1]+2*loose[s]]
            groups[s][g] = [a+b for a,b in zip(groups[s][g],vals,strict=True)]
    return groups,dict(totals),receipts


def reduced(n,a,b,budget):
    choices = []
    for u in range(budget+1):
        triples = min(u,(budget-u)//2)
        for v in sorted({0,triples}):
            choices.append((Fraction(2*(a+v),n+u),-Fraction(b+v,n+u),(u,v,v)))
    return choices


def envelope(choices):
    by_slope = {}
    for m,b,state in choices:
        by_slope[m] = min(by_slope.get(m,(b,state)),(b,state))
    active,starts = [],[]
    for m,(b,state) in sorted(by_slope.items(),reverse=True):
        while active:
            prev_m,prev_b,_ = active[-1]
            cut = (b-prev_b)/(prev_m-m)
            if len(active)==1 or cut>starts[-1]:
                break
            active.pop()
            starts.pop()
        active.append((m,b,state))
        starts.append(cut if len(active)>1 else None)
    return active,starts[1:]


def value(candidate,t):
    m,b,_ = candidate
    return m*t+b


def optimum(all_choices,audit,budget):
    hulls = {}
    for g,choices in all_choices.items():
        budget()
        lines,starts = envelope(choices)
        hulls[g] = lines,starts
        if audit:
            for t in sorted({Fraction(),Fraction(1),*[x for x in starts if 0<x<1]}):
                assert value(lines[bisect_right(starts,t)],t)==min(value(c,t) for c in choices)
    bounds = sorted({Fraction(),Fraction(1),*[t for _,ts in hulls.values() for t in ts if 0<t<1]})
    best = None
    for left,right in zip(bounds,bounds[1:]):
        budget()
        mid = (left+right)/2
        rows = [ls[bisect_right(starts,mid)] for ls,starts in hulls.values()]
        m,b = (sum(r[i] for r in rows)/len(rows) for i in (0,1))
        t = min(right,max(left,m/2))
        score = m*t+b-t*t
        if best is None or (score,-t)>(best[0],-best[1]):
            best = score,t
    gap,t = best
    picked = {}
    for g,choices in all_choices.items():
        c = min(choices,key=lambda c:(value(c,t),c[2]))
        actual = value(c,t)
        lines,starts = hulls[g]
        assert actual==value(lines[bisect_right(starts,t)],t)
        picked[g] = c[2],actual-t*t
    assert sum(v for _,v in picked.values())/len(picked)==gap
    return gap,t,picked,len(bounds)


def assess(groups,sign_index,budget_index,audit,budget):
    by_group = {}
    for g,(n,a,b,x,y) in sorted(groups.items()):
        if n:
            limit = (x,y)[budget_index]
            by_group[g] = reduced(n,a,b,limit)
    exact,t,certificates,bounds = optimum(by_group,audit,budget)
    rows = [dict(group=g,glyphs=1,gain_bits=float(c),choice=list(state),contribution=str(c))
            for g,(state,c) in certificates.items()]
    boot = base.reference_bootstrap if audit else base.bootstrap
    r = boot(rows,1699000+2*sign_index+budget_index)
    r['summary']['negative_groups'] = sum(d['gain_bits']<-1e-10 for d in rows)
    decision = exact>Fraction(3,100) and r['summary']['low']>1e-10
    return r | dict(passes=decision,exact=str(exact),dual=str(t),breakpoints=bounds,certificates=rows)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_RUN_ALIGNMENT_COST',alignment=lineage,source_policy_counts=policy)
    groups,totals,receipts = project(entries,lineage,audit,budget)
    assert owned or (totals['exact_matches'],totals['discordant_matches'])==(4665,190)
    signs = {}
    for i,s in enumerate(SIGNS):
        data = groups[s]
        n = sum(a[0] for a in data.values())
        kept = {g:r for g,r in data.items() if r[0]}
        support = dict(anchored=n,groups=len(kept),max_budget=sum(r[3] for r in kept.values()),
                       sum_budget=sum(r[4] for r in kept.values()))
        result = dict(groups=dict(data),support=support,unanchored_groups=sorted(set(data)-set(kept)))
        if n>=200 and len(kept)>=20:
            result['bounds'] = {name:assess(data,i,j,audit,budget) for j,name in enumerate(BUDGETS)}
            result['passes'] = all(r['passes'] for r in result['bounds'].values())
        else:
            result['passes'] = False
        signs[s] = result
        checkpoint(dict(sign=s,support=support,passes=result['passes']))
    decision = {s:r['passes'] for s,r in signs.items()}
    outcome = ('RUN_FLOOR_BOTH_SIGNS' if all(decision.values()) else
               'I_RUN_VISIBLE_UNCERTAINTY_OBSTRUCTION' if decision['i'] else
               'E_RUN_VISIBLE_UNCERTAINTY_OBSTRUCTION' if decision['e'] else 'UNRESOLVED_RUN_UNCERTAINTY')
    if not any('bounds' in r for r in signs.values()):
        outcome = 'UNASSESSABLE_RUN_UNCERTAINTY'
    return dict(outcome=outcome,decision=decision,signs=signs,alignment=lineage,projection=totals,
                lines=receipts,source_policy_counts=policy)


def qualify():
    assert len(aligned.edit.coverage.setup.layout_metadata())==2
    for audit in (False,True):
        assert runs('iiaiiinii','i',audit)==([3],4)
        assert runs('ieeie','e',audit)==([2],1)
        assert runs('ii','i',audit)==([],2)
        entries = {'ZL_EVA':{'f1r.1':{'tokens':['first','daiin','aee','i']}},
                   'IT_EVA':{'f1r.1':{'tokens':['first','daiin','aeee','e']}}}
        pairs = [[1,1,edits.word_hash('daiin'),edits.word_hash('daiin'),'MATCHED',[]],
                 [2,2,edits.word_hash('aee'),edits.word_hash('aeee'),'MATCHED',[]]]
        g,_,_ = project(entries,dict(receipts=[dict(locus='f1r.1',group='f1',matched=pairs)]),audit,lambda:None)
        assert g['i']['f1']==[1,1,0,6,9]
        assert g['e']['f1']==[0,0,0,6,9]
        fixed = optimum({'x':reduced(4,3,1,0)},audit,lambda:None)
        assert fixed[:2]==(Fraction(5,16),Fraction(3,4))
        full,small = {},{}
        for n,a,b,B in ((4,3,1,5),(3,2,0,7),(5,5,2,4)):
            key = str(n)
            full[key] = [(Fraction(2*(a+v),n+u),-Fraction(b+w,n+u),(u,v,w))
                         for u in range(B+1) for v in range(u+1) for w in range(v+1) if u+v+w<=B]
            small[key] = reduced(n,a,b,B)
            for t in (Fraction(),Fraction(1,5),Fraction(1,2),Fraction(7,8),Fraction(1)):
                assert min(value(c,t) for c in full[key])==min(value(c,t) for c in small[key])
        assert optimum(full,audit,lambda:None)[:2]==optimum(small,audit,lambda:None)[:2]


def fixture():
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in aligned.fixture():
        words = list(row['tokens'])
        i = row['source_line_start']
        words[1] = 'daiin' if i%3 else 'dain'
        words[3] = 'deeeol' if i%3 else 'deol'
        units = [['A'+codes[aligned.edit.ALPHABET.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['alignment']['lines']==682 and all(len(v['bounds'])==2 for v in r['signs'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['run anchors and edge budgets','brute-force moment envelope','exact native metadata loader',
                '682 invented common lines','complete rational certificate and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        qualify()
        print('LAYOUT_AND_FORMULAS_PASS')
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
