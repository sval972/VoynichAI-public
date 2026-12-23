"""Fixed-margin test of cross-scaffold line clustering for doubled i runs."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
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
from tools import E1716 as whole

base, page, edits, aligned, encode = whole.base, whole.page, whole.edits, whole.aligned, whole.encode
SOURCE = whole.SOURCE
OUT = 'results/E1725'
REG = 'data/metadata/E1725_registration.json'
PROTOCOL = 'experiments/E1725_CROSS_SCAFFOLD_RUN_CLUSTER_PROTOCOL.md'
CODE = 'tools/E1725.py'
WINDOWS = ('WITHIN','NEAR')
TERMS = (*WINDOWS,'DIFFERENCE')


def project(entries,audit,budget):
    rows = whole.project(entries,audit,budget)
    memberships = defaultdict(set)
    for r in rows:
        memberships[r['word']].add(r['fold'])
    numbered = [r | dict(cell=(r['page'],len(r['word']),r['role'],memberships[r['word']]=={r['fold']}),
                         scaffold=r['kind'][0],doubled=int(r['kind'][1]>=2)) for r in rows if r['kind']]
    strata = defaultdict(list)
    for j,r in enumerate(numbered):
        strata[r['cell']].append(j)
    cells = {}
    for c,ix in sorted(strata.items()):
        n = sum(numbered[j]['doubled'] for j in ix)
        cells[c] = ix,n
    pages = defaultdict(list)
    for locus,r in entries.items():
        pages[r['page']].append((r['role']['source_line_start'],locus))
    pages = {p:[l for _,l in sorted(ls)] for p,ls in pages.items()}
    return rows, numbered, cells, pages


def pairsets(rows,cells,pages,audit,budget):
    index = defaultdict(list)
    for c,(ix,n) in cells.items():
        if 0<n<len(ix):
            for j in ix:
                index[rows[j]['locus']].append(j)
    groups = defaultdict(lambda:{k:[] for k in WINDOWS})
    for lines in pages.values():
        budget()
        if audit:
            positions = [(k,j) for k,l in enumerate(lines) for j in index[l]]
            pairs = ((WINDOWS[b-a],i,j) for (a,i),(b,j) in combinations(positions,2) if b-a<=1)
        else:
            choices = [(0,l,l) for l in lines]+[(1,l,r) for l,r in zip(lines,lines[1:])]
            pairs = ((WINDOWS[k],i,j) for k,l,r in choices for i,j in
                     (product(index[l],index[r]) if k else combinations(index[l],2)))
        for w,i,j in pairs:
            a,b = rows[i],rows[j]
            assert a['group']==b['group'] and a['page']==b['page']
            if a['cell']!=b['cell'] and a['scaffold']!=b['scaffold']:
                groups[a['group']][w].append(tuple(sorted((i,j))))
    return {g:{k:sorted(x[k]) for k in WINDOWS} for g,x in sorted(groups.items())}


def moments(groups,assignment,expectation,exact=False):
    delta = [a-p for a,p in zip(assignment,expectation,strict=True)]
    values = {}
    for g,z in groups.items():
        if not all(z.values()):
            continue
        add = sum if exact else fsum
        a,b = (add(delta[i]*delta[j] for i,j in z[k])/len(z[k]) for k in WINDOWS)
        values[g] = (a,b,a-b)
    return values


def assignments(cells,n,seed,budget):
    rng = Random(seed)
    for _ in range(199):
        budget()
        row = bytearray(n)
        for indices,k in cells.values():
            if k==len(indices):
                for i in indices:
                    row[i]=1
            elif k:
                for i in rng.sample(indices,k):
                    row[i]=1
        yield row


def summarize(groups,assignment,cells,seed,audit,budget):
    n = len(assignment)
    expected = [Fraction() for _ in range(n)]
    for indices,k in cells.values():
        for j in indices:
            expected[j] = Fraction(k,len(indices))
    for z in groups.values():
        for edges in z.values():
            for i,j in edges:
                assert 0<expected[i]<1 and 0<expected[j]<1
    observed = moments(groups,assignment,expected,True)
    if not observed:
        return {}
    rank = [0]*3
    hashes = []
    values = list(observed.values())
    actual = [float(sum(q[k] for q in values)/len(values)) for k in range(3)]
    expected_float = list(map(float,expected))
    simulated = []
    for draw in assignments(cells,n,seed,budget):
        if audit:
            assert all(sum(draw[i] for i in ix)==k for ix,k in cells.values())
        hashed = sha256(draw).hexdigest()
        hashes.append(hashed)
        z = list(moments(groups,draw,expected_float).values())
        sims = [fsum(q[k] for q in z)/len(z) for k in range(3)]
        simulated.append(sims)
        for k in range(3):
            rank[k] += sims[k]>=actual[k]-1e-12
    rng = Random(seed+1)
    index = [[rng.randrange(len(values)) for _ in values] for _ in range(2000)]
    as_float = [list(map(float,x)) for x in values]
    summary = {}
    for k,label in enumerate(TERMS):
        add = fsum if audit else sum
        means = sorted(add(as_float[j][k] for j in pick)/len(values) for pick in index)
        summary[label] = dict(mean=actual[k],low=means[50],high=means[1949],upper_rank=(rank[k]+1)/200)
    return dict(terms=summary,group_exact={g:[str(x) for x in q] for g,q in observed.items()},
                assignments=hashes,simulated=simulated)


def decide(views):
    if not all(x['support']['passes'] for x in views.values()):
        return 'UNASSESSABLE'
    def gain(q,margin):
        return q['mean']>margin and q['low']>1e-10 and q['upper_rank']<=.025
    terms = [z['analysis']['terms'] for z in views.values()]
    if all(gain(q['WITHIN'],.015) and gain(q['DIFFERENCE'],.01) for q in terms):
        return 'LINE_ASSOCIATED_EXCESS'
    if all(gain(q['WITHIN'],.015) and gain(q['NEAR'],.015) and
           -.01<q['DIFFERENCE']['low']<=q['DIFFERENCE']['high']<.01 for q in terms):
        return 'WITHIN_AND_NEAR_EXCESS'
    return 'UNRESOLVED'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(view,records) in enumerate(entries.items()):
        rows,typed,cells,pages = project(records,audit,budget)
        groups = pairsets(typed,cells,pages,audit,budget)
        both = [g for g,z in groups.items() if all(z.values())]
        panels = {k:dict(pairs=sum(len(z[k]) for z in groups.values()),groups=sum(bool(z[k]) for z in groups.values()),
                         retained_pairs=sum(len(groups[g][k]) for g in both)) for k in WINDOWS}
        support = dict(words=len(rows),typed_words=len(typed),lines=len(records),
                       cells=len(cells),variable_cells=sum(0<k<len(ix) for ix,k in cells.values()),
                       both_groups=len(both),panels=panels,
                       passes=len(both)>=12 and all(q['retained_pairs']>=60 and q['groups']>=12 for q in panels.values()))
        observed = [r['doubled'] for r in typed]
        result = summarize(groups,observed,cells,1725000+100*i,audit,budget) if support['passes'] else {}
        identity = [[r['locus'],r['i'],r['group'],edits.word_hash(r['word']),r['cell'],r['doubled']] for r in typed]
        views[view] = dict(support=support,analysis=result,group_pairs={g:{k:len(v) for k,v in x.items()} for g,x in groups.items()},
                           typed_identity_sha=sha256(encode(identity)).hexdigest(),pair_sha=sha256(encode(groups)).hexdigest())
        checkpoint(dict(view=view,words=len(rows),support=support['passes']))
    status = decide(views)
    return dict(outcome=status,decision=dict(cluster=status),views=views,source_policy_counts=policy)


def qualify():
    groups = {'G':{'WITHIN':[(0,2),(1,3)],'NEAR':[(0,3),(1,2)]}}
    p = [Fraction(1,2)]*4
    possible = [(a,1-a,b,1-b) for a,b in product((0,1),repeat=2)]
    vals = [moments(groups,row,p,True)['G'] for row in possible]
    assert all(sum(q[k] for q in vals)==0 for k in range(3))
    assert moments(groups,(1,0,1,0),p,True)['G']==(Fraction(1,4),Fraction(-1,4),Fraction(1,2))
    cells = {'A':([0,1],1),'B':([2,3],1)}
    assert all(sum(r[:2])==sum(r[2:])==1 for r in assignments(cells,4,1725,lambda:None))
    assert decide({'invented':{'support':{'passes':False}}})=='UNASSESSABLE'


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    positions = Counter()
    for row,split,folds in whole.fixture():
        key = row['view'],row['locus_id'].rsplit('.',1)[0]
        positions[key] += 1
        words = list(row['tokens'])
        if positions[key]%2:
            words[1:3] = ['daiin','toiir']
        else:
            words[1:3] = ['daain','toair']
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<120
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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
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
    assert all(z['support']['passes'] and len(z['analysis']['assignments'])==199 for z in r['views'].values())
    assert r['outcome']=='LINE_ASSOCIATED_EXCESS'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['exhaustive fixed-margin reference','independent pair construction',
                       'assignment margins','planted positive and unassessable paths','full replay']))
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
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
