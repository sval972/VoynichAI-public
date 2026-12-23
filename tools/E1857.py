"""Bound familiar-word fusion with no changes to recorded signs."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1839 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
matched,SOURCE = earlier.matched,earlier.SOURCE
OUT = 'results/E1857'
REG = 'data/metadata/E1857_registration.json'
PROTOCOL = 'experiments/E1857_FAMILIAR_WORD_FUSION_PROTOCOL.md'
CODE = 'tools/E1857.py'


def partitions(word,stock,audit):
    if audit:
        states = [{0}]+[set() for _ in word]
        for j in range(1,len(word)+1):
            for i in range(j):
                if word[i:j] in stock:
                    states[j].update(k+1 for k in states[i] if k<3)
        return tuple(k in states[-1] for k in (2,3))
    cuts = range(1,len(word))
    answer = []
    for pieces in (2,3):
        answer.append(any(all(word[a:b] in stock for a,b in zip((0,*z),(*z,len(word)),strict=True))
                          for z in combinations(cuts,pieces-1)))
    return tuple(answer)


def stock_for(lines,ui):
    stock,consecutive = set(),[set(),set()]
    for row in lines:
        forms = tuple(map(tuple,row['tokens' if ui==0 else 'units']))
        stock.update(forms)
        for i in range(len(forms)):
            for j in (2,3):
                if i+j<=len(forms):
                    consecutive[j-2].add(sum(forms[i:i+j],()))
    return stock,consecutive


def state(word,stock,adjacent,audit):
    available = partitions(word,stock,audit)
    observed = tuple(word in z for z in adjacent)
    assert all(not o or a for a,o in zip(available,observed,strict=True))
    return sum(1<<i for i,b in enumerate(available+observed) if b)


def capacity(groups,seed,audit):
    counts = sum(groups.values(),Counter())
    n = counts.total()
    total = {k:sum(x for mask,x in counts.items() if mask&k)
             for k in (1,2,3,4,8,12)}
    out = dict(groups=len(groups),novel_finals=n,support=len(groups)>=20 and n>=150,
               counts=total,states=dict(counts),ledger={g:dict(z) for g,z in groups.items()},
               majority_excluded=False)
    if len(groups)<2:
        return out
    values = {g:F(sum(v for mask,v in c.items() if mask&3),c.total()) for g,c in groups.items()}
    rates = earlier.statistics(values,seed,audit)
    pooled = F(total[3],n)
    passed = out['support'] and max(float(pooled),rates['mean'],*rates['deletion'],*rates['range'])<.5
    return out|rates|dict(occurrence=float(pooled),majority_excluded=passed)


def specificity(strata,seed,audit):
    groups = defaultdict(list)
    totals = [0,0]
    for (g,widths),arms in sorted(strata.items()):
        count = [z.total() for z in arms]
        w = min(count)
        if w==0:
            continue
        hits = [sum(n for mask,n in z.items() if mask&3) for z in arms]
        totals = [a+b for a,b in zip(totals,hits,strict=True)]
        x = F(hits[1],count[1])-F(hits[0],count[0])
        groups[g].append((w,x,widths,count,hits))
    weight = sum(w for z in groups.values() for w,*_ in z)
    support = len(groups)>=15 and weight>=100 and min(totals)>=20
    out = dict(groups=len(groups),shared_weight=weight,hits_body_final=totals,support=support,
        status='UNASSESSABLE',ledger={g:[[w,str(x),k,n,h] for w,x,k,n,h in z] for g,z in groups.items()})
    if len(groups)<2:
        return out
    means = {g:sum(w*x for w,x,*_ in z)/sum(w for w,*_ in z) for g,z in groups.items()}
    stats = earlier.statistics(means,seed,audit)
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if min(stats['mean'],*stats['deletion'])>.05 and stats['range'][0]>0:
            status = 'POSITIVE'
        elif max(stats['mean'],*stats['deletion'])<-.05 and stats['range'][1]<0:
            status = 'NEGATIVE'
    return out|stats|dict(status=status)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for wi,(v,lines) in enumerate(entries.items()):
        obs = earlier.earlier.observations(matched.whole.project(lines,audit,budget),lines)
        for ui,mode in enumerate(('EVA','STA1')):
            groups = defaultdict(Counter)
            strata = defaultdict(lambda:[Counter(),Counter()])
            coverage = {}
            for held in sorted({z['fold'] for z in obs}):
                budget()
                train = [z for z in lines.values() if z['fold']!=held]
                forbidden = {w for z in train for w in z['tokens']}
                vocab,ordered = stock_for(train,ui)
                cache = {}
                novel = finals = 0
                for r in obs:
                    w = r['word']
                    if r['fold']!=held or w in forbidden:
                        continue
                    units = tuple(w if ui==0 else lines[r['locus']]['units'][r['index']])
                    if units not in cache:
                        cache[units] = state(units,vocab,ordered,audit)
                    x = cache[units]
                    final = int(r['role']==2)
                    novel += 1
                    if final:
                        groups[r['group']][x] += 1
                        finals += 1
                    strata[r['group'],r['shape'][:2]][final][x] += 1
                receipt = dict(novel=novel,finals=finals,stock=len(vocab),sequences=list(map(len,ordered)))
                coverage[str(held)] = receipt
                checkpoint(dict(view=v,mode=mode,fold=held,**receipt))
            seed = 1857000+4*wi+2*ui
            views[v+'_'+mode] = dict(capacity=capacity(groups,seed,audit),
                                     specificity=specificity(strata,seed+1,audit),coverage=coverage)
    statuses = {z['specificity']['status'] for z in views.values()}
    location = next(iter(statuses)) if len(statuses)==1 else 'UNASSESSABLE' if 'UNASSESSABLE' in statuses else 'OPEN'
    cap = 'MAJORITY_EXCLUDED' if all(z['capacity']['majority_excluded'] for z in views.values()) else 'MAJORITY_OPEN'
    outcome = 'FAMILIAR_WORD_FUSION_'+cap
    return dict(outcome=outcome,decision=dict(status=outcome,specificity=location),
                views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        s,a = stock_for([dict(tokens=('d','al','o','z'),units=('d','al','o','z'))],0)
        assert state(tuple('dalo'),s,a,audit)==10
        assert state(tuple('zdal'),s,a,audit)==2
        assert state(tuple('xz'),s,a,audit)==0
        for direction,want in ((1,'POSITIVE'),(-1,'NEGATIVE')):
            arms = [Counter({0:7,1:3}),Counter({0:2,2:8})][::direction]
            cases = {(str(i),(4,4)):arms for i in range(16)}
            assert specificity(cases,1857000,audit)['status']==want


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for row,split,folds in earlier.fixture():
        w = list(row['tokens'])
        w[1] = 'da'
        if len(w)>3:
            w[2] = 'fghkm'[row['source_line_start']%5]
        w[-1] = 'da'+'fghkm'[row['fold']]
        units = [['A'+codes[alphabet.index(c)] for c in t] for t in w]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(t)] for t in units]
        yield row|dict(tokens=w,units=units,spans=spans),split,folds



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
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==4 and all(p['capacity']['counts']['3'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact two and three cut enumeration','adjacent source sequence and fold isolation','matched placement controls','both full invented phases']))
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
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
