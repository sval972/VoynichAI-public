"""Condition line-terminal run length on exact spelling and page."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from math import lcm
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1702 as flank

base, page, encode = flank.base, flank.page, flank.encode
SOURCE = flank.SOURCE
OUT = 'results/E1707'
REG = 'data/metadata/E1707_registration.json'
PROTOCOL = 'experiments/E1707_TERMINAL_RUN_LENGTH_CHOICE_PROTOCOL.md'
CODE = 'tools/E1707.py'
SIGNS = flank.prior.SIGNS
VIEWS = flank.edits.VIEWS


def location_rows(records, audit, budget):
    for row in flank.run_records(records, audit, budget):
        locus, i, group, _, _, sign, start, n, cell, _, _ = row
        word = records[locus]['tokens'][i]
        key = sha256(encode([word[:start], word[start+n:]])).hexdigest()
        yield sign, (group, records[locus]['page'], key, locus, i, n, cell[-1])


def one_per_line(rows):
    candidates = defaultdict(list)
    for r in rows:
        candidates[r[:4]].append(r)
    selected, removed = [], []
    for key, options in sorted(candidates.items()):
        ranked = sorted(options, key=lambda r:(sha256(encode(r[3:5])).hexdigest(), r[4]))
        selected.append(ranked[0])
        removed.extend([r[:5] for r in ranked[1:]])
    return selected, removed


def midranks(lengths):
    hist = Counter(lengths)
    total, lower = len(lengths), 0
    scores = {}
    for n,c in sorted(hist.items()):
        scores[n] = 2*lower + c - total
        lower += c
    return [scores[n] for n in lengths]


def direct(lengths, roles):
    return sum((x > y) - (x < y) for x,a in zip(lengths, roles, strict=True) if a
               for y,b in zip(lengths, roles, strict=True) if not b)


def assess(rows, panel, seed, audit, budget):
    selected, removed = one_per_line(rows)
    cells = defaultdict(list)
    for r in selected:
        cells[r[:3]].append(r)
    active, ledger = [], []
    dispositions, group_pairs, observed = Counter(), Counter(), Counter()
    for (g,p,key), events in sorted(cells.items()):
        lengths, roles = [r[5] for r in events], [r[6] for r in events]
        if not any(roles) or all(roles):
            dispositions['ONE_ROLE'] += 1
            continue
        if len(set(lengths)) == 1:
            dispositions['ONE_LENGTH'] += 1
            continue
        ranks = midranks(lengths)
        final = [i for i,x in enumerate(roles) if x]
        t = sum(ranks[i] for i in final)
        if audit:
            assert t == direct(lengths, roles)
        n = len(final)*(len(roles)-len(final))
        group_pairs[g] += n
        observed[g] += t
        active.append((g,lengths,roles,ranks,final))
        dispositions['ACTIVE'] += 1
        ledger.append(dict(group=g,page=p,scaffold=key,observed=t,pairs=n,events=[r[3:] for r in events]))
    n,g = group_pairs.total(),len(group_pairs)
    limits = (40,10) if panel == 'FULL' else (20,8)
    passes = n >= limits[0] and g >= limits[1]
    result = dict(support=dict(pairs=n,groups=g,passes=passes),dispositions=dict(dispositions),
                  selected_sha=sha256(encode([r[:5] for r in selected])).hexdigest(),
                  removed=removed,cells=ledger,group_pairs=dict(sorted(group_pairs.items())))
    if not passes:
        return result
    scale = lcm(*group_pairs.values())
    weights = {g:scale//n for g,n in group_pairs.items()}
    actual = sum(weights[g]*x for g,x in observed.items())
    rng, draws = Random(seed), []
    for j in range(1999):
        if j % 50 == 0:
            budget()
        total = 0
        for group,lengths,roles,ranks,final in active:
            order = list(range(len(ranks)))
            rng.shuffle(order)
            score = sum(ranks[order[i]] for i in final)
            if audit and j < 25:
                assert score == direct([lengths[i] for i in order], roles)
            total += weights[group]*score
        draws.append(total)
    tail = 1 + sum(abs(x)>=abs(actual) for x in draws)
    return result | dict(delta=str(Fraction(actual,scale*g)),rank=str(Fraction(tail,2000)),
                         denominator=scale*g,draws=draws,observed=dict(sorted(observed.items())))


def decision(views):
    panels = [x[p] for x in views.values() for p in ('FULL','ANCHOR')]
    if not all(p['support']['passes'] for p in panels):
        return 'UNASSESSABLE_TERMINAL_SUPPORT'
    for direction,name in ((1,'TERMINAL_LONGER'),(-1,'TERMINAL_SHORTER')):
        if all(direction*Fraction(p['delta'])>0 for p in panels) and all(
                direction*Fraction(v['FULL']['delta'])>=Fraction(1,10)
                and Fraction(v['FULL']['rank'])<=Fraction(1,20) for v in views.values()):
            return name
    return 'UNRESOLVED_TERMINAL_LENGTH'


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy = flank.edits.parse_records(raw,split,folds,audit,budget,owned)
    _,lineage = flank.aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT')
    anchors = [set(),set()]
    counts = Counter()
    for line in lineage['receipts']:
        l = line['locus']
        a,b = (entries[v][l]['tokens'] for v in VIEWS)
        for i,j,x,y,_,_ in line['matched']:
            if x == y:
                assert a[i]==b[j]
                counts['exact'] += 1
                if (i==len(a)-1)==(j==len(b)-1):
                    anchors[0].add((l,i))
                    anchors[1].add((l,j))
                    counts['role_agrees'] += 1
                else:
                    counts['role_disagrees'] += 1
    assert owned or counts['exact']==4665
    results = {s:{} for s in SIGNS}
    for i,v in enumerate(VIEWS):
        projection = list(location_rows(entries[v],audit,budget))
        for j,s in enumerate(SIGNS):
            rows = [r for sign,r in projection if sign==s]
            selections = {'FULL':rows,'ANCHOR':[r for r in rows if r[3:5] in anchors[i]]}
            results[s][v] = {}
            for k,(panel,subset) in enumerate(selections.items()):
                result = assess(subset,panel,1707000+100*i+10*j+k,audit,budget)
                results[s][v][panel] = result
                checkpoint(dict(view=v,sign=s,panel=panel,support=result['support']))
    flags = {s:decision(v) for s,v in results.items()}
    return dict(outcome=flags['i'],decisions=flags,signs=results,alignment=dict(counts),
                source_policy_counts=policy)


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = flank.aligned.edit.ALPHABET
    for row,split,folds in flank.prior.bound.fixture():
        words = list(row['tokens'])
        role = ((row['source_line_start']-1)//45)%4
        words[1],words[3],words[-1] = 'daro','dalo','dalo'
        if role==0:
            words[1] = 'dain'
        elif role==1:
            words[-1] = 'daiin'
        elif role==2:
            words[1] = 'deel'
        else:
            words[-1] = 'del'
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def qualify():
    roles = [True,False,False,True,False]
    results = []
    for lengths in sorted(set(permutations([1,1,2,3,3]))):
        score = sum(x for x,r in zip(midranks(lengths),roles,strict=True) if r)
        assert score==direct(lengths,roles)
        results.append(score)
    assert sum(results)==0 and min(results)<0<max(results)
    assert len(flank.aligned.edit.coverage.setup.layout_metadata())==2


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
            result = evaluate(flank.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,
                   error_type=type(error).__name__,error=str(error),consumed=consumed,remaining_passes_retired=True))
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
    assert r['decisions']=={'i':'TERMINAL_LONGER','e':'TERMINAL_SHORTER'}
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact rank ties and permutation center','actual layout loader',
                'opposed directions in invented views and anchor panels','audited draws']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = flank.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
