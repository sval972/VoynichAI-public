"""Test novelty sensitivity to the assignment of whole physical groups to folds."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from math import comb, fsum, lcm, prod
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1674 as prior

base,edits,model,encode = prior.base,prior.edits,prior.model,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1675'
REG = 'data/metadata/E1675_registration.json'
PROTOCOL = 'experiments/E1675_FOLD_COMPOSITION_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1675.py'


def incidence(rows,audit):
    if audit:
        pairs = sorted({(r['word'],r['group']) for r in rows})
        buckets = defaultdict(list)
        for word,group in pairs:
            buckets[word].append(group)
    else:
        buckets = defaultdict(set)
        for row in rows:
            buckets[row['word']].add(row['group'])
    return {w:tuple(sorted(g)) for w,g in buckets.items()}


def draw_probability(n,k,r,audit):
    if r>k:
        return Fraction()
    if audit:
        return prod((Fraction(k-j,n-j) for j in range(r)),start=Fraction(1))
    return Fraction(comb(k,r),comb(n,r))


def expectation(groups,strata,slots,audit):
    by = Counter(strata[g] for g in groups)
    labels = sorted({label for row in slots for label in row})
    return sum((prod(draw_probability(sum(slots[s].values()),slots[s][f],count,audit)
                     for s,count in by.items()) for f in labels),start=Fraction())


def same_fold(groups,folds):
    f = folds[groups[0]]
    return all(folds[g]==f for g in groups[1:])


def assignments(group_lists,folds,audit):
    rng = Random(1675100)
    for _ in range(199):
        result = {}
        for group_list in group_lists:
            labels = [folds[g] for g in group_list]
            if audit:
                for j in range(len(labels)-1,0,-1):
                    k = rng.randrange(j+1)
                    labels[j],labels[k] = labels[k],labels[j]
            else:
                rng.shuffle(labels)
            result.update(zip(group_list,labels,strict=True))
        yield result


def project(rows,queries,strata,slots,folds,audit):
    words = incidence(rows,audit)
    groups = defaultdict(Counter)
    for w,r,_ in queries:
        assert r['novel']==same_fold(words[w],folds)
        groups[r['group']][w] += 1
    used = set().union(*(set(c) for c in groups.values()))
    probabilities = {w:expectation(words[w],strata,slots,audit) for w in sorted(used)}
    support = dict(words=len(queries),groups=len(groups),
                   variable=sum(n for row in groups.values() for w,n in row.items() if 0<probabilities[w]<1))
    roster = [[edits.word_hash(w),list(words[w]),str(probabilities[w])] for w in sorted(used)]
    return words,groups,probabilities,support,roster


def score(words,groups,probabilities,folds,permuted,audit,index,budget):
    boot = base.reference_bootstrap if audit else base.bootstrap
    summaries = []
    lengths = {g:row.total() for g,row in groups.items()}
    for g,row in sorted(groups.items()):
        exact = sum((n*probabilities[w] for w,n in row.items()),start=Fraction())
        actual = sum(n for w,n in row.items() if same_fold(words[w],folds))
        only_group = sum(n for w,n in row.items() if len(words[w])==1)
        summaries.append(dict(group=g,n=lengths[g],actual=actual,reference_exact=str(exact),
                              reference=float(exact),single_group=only_group))
    rows = [dict(group=r['group'],glyphs=r['n'],gain_bits=1000*(r['actual']-r['reference'])) for r in summaries]
    equal = boot(rows,1675000+index)
    n = len(summaries)
    scale = lcm(*(n*r['n'] for r in summaries))
    weights = {r['group']:scale//(n*r['n']) for r in summaries}
    actual_int = sum(weights[r['group']]*r['actual'] for r in summaries)
    used = sorted(probabilities)
    tail,draws = 0,[]
    for i,p in enumerate(permuted):
        if i%10==0:
            budget()
        novel = {w for w in used if same_fold(words[w],p)}
        new_counts = [sum(c[w] for w in c if w in novel) for _,c in sorted(groups.items())]
        value = sum(weights[g]*k for g,k in zip(sorted(groups),new_counts,strict=True))
        tail += value>=actual_int
        draws.append([1000*value/scale,new_counts])
    expected = 1000*fsum(r['reference']/r['n'] for r in summaries)/n
    actual = 1000*actual_int/scale
    leave_one = 1000*fsum(r['single_group']/r['n'] for r in summaries)/n
    assert abs(actual-expected-equal['summary']['mean'])<1e-10
    return dict(ranges=equal,tail=tail,draws=draws,groups=summaries,
                actual=actual,expected=expected,leave_one_group=leave_one)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(1000,20,200)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    cohorts,roster_sizes = {},Counter()
    for v in edits.VIEWS:
        words,ledger,coverage = prior.prior.prior.previous.project(entries[v],budget)
        queries,rejected,_,_,stocks = prior.prior.prior.prepare(words,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==prior.prior.EXPECTED[v]
        roster_sizes.update(r['group'] for r in words)
        identities = [[r['locus'],r['position'],r['group'],r['fold'],r['role'],r['shape'],r['word_sha256'],r['novel']]
                      for _,r,_ in queries]
        cohorts[v] = words,queries,dict(identities=ledger,coverage=coverage,rejected=rejected,
                                     stock=stocks,queries=identities)
    roster = sorted(roster_sizes,key=lambda g:(roster_sizes[g],g))
    strata = {g:(4*i)//len(roster) for i,g in enumerate(roster)}
    group_lists = [sorted(g for g in roster if strata[g]==s) for s in range(4)]
    slots = [Counter(folds[g] for g in gs) for gs in group_lists]
    views,prepared = {},{}
    for v,(words,queries,out) in cohorts.items():
        incidence_map,groups,probabilities,support,records = project(words,queries,strata,slots,folds,audit)
        checkpoint(dict(view=v,support=support))
        views[v] = out | dict(support=support,incidence=records)
        prepared[v] = incidence_map,groups,probabilities
    result = dict(views=views,strata=[[g,strata[g],roster_sizes[g],folds[g]] for g in roster],
                  label_counts=[dict(s) for s in slots],source_policy_counts=policy)
    if any(any(v['support'][k]<m for k,m in zip(('words','groups','variable'),limits,strict=True))
           for v in views.values()):
        return result | dict(outcome='UNASSESSABLE_FOLD_COMPOSITION')
    perms = list(assignments(group_lists,folds,audit))
    result['assignment_hashes'] = [sha256(encode(sorted(p.items()))).hexdigest() for p in perms]
    for i,v in enumerate(edits.VIEWS):
        views[v]['score'] = score(*prepared[v],folds,perms,audit,i,budget)
    estimates = [(q['score']['ranges']['summary'],q['score']['tail']) for q in views.values()]
    material = all(r['mean']>20 and r['low']>1e-10 and tail==0 for r,tail in estimates)
    small = all(-20<r['low']<=r['high']<20 for r,_ in estimates)
    outcome = 'FOLD_NOVELTY_EXCESS' if material else 'SMALL_FOLD_NOVELTY_DIFFERENCE' if small else 'UNRESOLVED_FOLD_COMPOSITION'
    return result | dict(outcome=outcome)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,prior.prior.prior.previous.prior.prior.prior.working_set())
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
        return prior.prior.prior.previous.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    parts = [['a','b','c'],['d','e','f']]
    strata = {g:i for i,x in enumerate(parts) for g in x}
    original = dict(a=0,b=0,c=1,d=0,e=1,f=1)
    counts = [Counter(original[g] for g in row) for row in parts]
    worlds = [dict(zip('abcdef',a+b,strict=True)) for a,b in product(permutations((0,0,1)),permutations((0,1,1)))]
    for group in (('a',),('a','b'),('a','d'),('a','b','c'),('a','e','f')):
        exact = Fraction(sum(same_fold(group,w) for w in worlds),len(worlds))
        assert all(expectation(group,strata,counts,mode)==exact for mode in (False,True))
    assert list(assignments(parts,original,False))==list(assignments(parts,original,True))


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in prior.prior.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['queries']) for v in r['views'].values())==17676
    assert len(r['assignment_hashes'])==199
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact stratum law exhaustive','two incidence and shuffle paths','original membership','17,676 queries',
                'all 199 shared assignments','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    source = prior.prior.prior.owned_source
    split,folds = base.load(source.SPLIT),base.load(source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
