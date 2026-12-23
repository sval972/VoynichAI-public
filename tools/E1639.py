"""Measure a finite two-profile constraint across strict word junctions."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import fsum, sqrt
from pathlib import Path
import gzip
import json
import random
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1621 as prior

base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.prior.prior.working_set, prior.prior.prior.finalize
SOURCE, CHANNELS = prior.SOURCE, prior.CHANNELS
OUT = 'results/E1639'
REG = 'data/metadata/E1639_registration.json'
PROTOCOL = 'experiments/E1639_JUNCTION_PROFILE_DIMENSION_PROTOCOL.md'
LEFT, RIGHT = ('y','n','OTHER'), ('q','o','OTHER')


def project(entries,budget,owned):
    ledgers,events = {},{}
    for v,records in entries.items():
        ledgers[v],events[v] = [],[]
        for locus,r in sorted(records.items()):
            budget()
            words = r['tokens']
            tail = words[1:]
            loc = {k:r[k] for k in ('page','group','fold')} | dict(locus=locus)
            excluded = 0
            for i,(a,b) in enumerate(zip(words[1:-2],words[2:-1],strict=True),1):
                if not (re.fullmatch(r'[a-z]+',a) and re.fullmatch(r'[a-z]+',b)):
                    excluded += 1
                    continue
                events[v].append(loc | dict(position=i,previous_final=a[-1],next_initial=b[0],
                                            previous_sha256=edits.word_hash(a),next_sha256=edits.word_hash(b)))
            ledgers[v].append(loc | dict(conversion_identity=r['role'],tail_sha256=edits.sha256(encode(tail)).hexdigest(),
                                         words=len(tail),excluded_junctions=excluded))
    left,right = (entries[v] for v in edits.VIEWS)
    shared = set()
    for locus in left.keys() & right.keys():
        a,b = left[locus],right[locus]
        assert all(a[k]==b[k] for k in ('page','group','fold'))
        if a['tokens'][1:]==b['tokens'][1:]:
            shared.add(locus)
    shared_a,shared_b = ([r for r in events[v] if r['locus'] in shared] for v in edits.VIEWS)
    assert shared_a==shared_b and (owned or len(shared)==441)
    events['EXACT_SHARED'] = shared_a
    return ledgers,events,sorted(shared)


def counts(rows):
    groups = defaultdict(Counter)
    for r in rows:
        a,b = r['previous_final'],r['next_initial']
        groups[r['group']][(a if a in LEFT else 'OTHER', b if b in RIGHT else 'OTHER')] += 1
    return {g:[[c[a,b] for b in RIGHT] for a in LEFT] for g,c in sorted(groups.items())}


def dimensions(joint,audit=False):
    p = [[v/sum(row) for v in row] for row in joint]
    if audit:
        det = sum(p[i][0]*(p[(i+1)%3][1]*p[(i+2)%3][2] - p[(i+2)%3][1]*p[(i+1)%3][2])
                  for i in range(3))
    else:
        a,b,c = p
        det = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    length_sq = max(sum((p[i][j]-p[k][j])**2 for j in (0,1)) for i,k in ((0,1),(1,2),(2,0)))
    bound_sq = det*det/(8*length_sq) if length_sq else 0
    signed = sqrt(bound_sq) if det>=0 else -sqrt(bound_sq)
    return det,bound_sq,signed,p


def analyze(groups,seed,audit):
    mats = list(groups.values())
    weights = [sum(sum(row) for row in m) for m in mats]
    normalized = [[Fraction(c,n) for row in m for c in row] for m,n in zip(mats,weights,strict=True)]
    values = [tuple(map(float,col)) for col in zip(*normalized,strict=True)]
    balanced = [sum(col) for col in zip(*normalized,strict=True)]
    pooled = [sum(col) for col in zip(*(sum(m,[]) for m in mats),strict=True)]
    def square(flat):
        return [flat[i:i+3] for i in range(0,9,3)]
    def describe(flat):
        det,sq,bound,p = dimensions(square(list(map(Fraction,flat))),audit)
        return dict(det_exact=str(det),bound_sq_exact=str(sq),signed_floor=bound,
                    conditional_exact=[list(map(str,r)) for r in p])
    adder = sum if audit else fsum
    rng = random.Random(seed)
    indices,draws = [],[]
    for _ in range(2000):
        d = [rng.randrange(len(mats)) for _ in mats]
        indices.append(d)
        j = square([adder(c[i] for i in d) for c in values])
        assert all(sum(row)>0 for row in j), 'RESAMPLED_ENDING_UNSUPPORTED'
        draws.append(dimensions(j,audit)[2])
    ordered = sorted(draws)
    return dict(balanced=describe(balanced),pooled=describe(pooled),
                low=ordered[49],high=ordered[1949],draws=draws,indices=indices)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(80,15,80)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    ledgers,events,shared = project(entries,budget,owned)
    cells = {}
    for i,v in enumerate(CHANNELS):
        budget()
        groups = counts(events[v])
        n_left = [sum(sum(m[k]) for m in groups.values()) for k in range(3)]
        g_left = [sum(sum(m[k])>0 for m in groups.values()) for k in range(3)]
        n_right = [sum(row[k] for m in groups.values() for row in m) for k in range(3)]
        n,g,c = limits
        support = dict(row_counts=n_left,row_groups=g_left,column_counts=n_right,
                       groups=len(groups),events=sum(n_left),
                       passes=min(n_left)>=n and min(g_left)>=g and min(n_right)>=c)
        cells[v] = dict(groups=groups,support=support)
    checkpoint(dict(stage='JUNCTION_PROFILE_SUPPORT',support={v:c['support'] for v,c in cells.items()}))
    if not all(c['support']['passes'] for c in cells.values()):
        outcome = 'UNASSESSABLE_JUNCTION_PROFILE_SUPPORT'
    else:
        for i,v in enumerate(CHANNELS):
            budget()
            cells[v]['analysis'] = analyze(cells[v]['groups'],1639000+i,audit)
        seq = [c['analysis'] for c in cells.values()]
        excludes = all(c['low']>.02 for c in seq) or all(c['high']<-.02 for c in seq)
        outcome = 'TWO_FIXED_JUNCTION_PROFILES_OBSTRUCTED' if excludes else 'NO_JOINT_JUNCTION_PROFILE_OBSTRUCTION'
    return dict(outcome=outcome,cells=cells,identities=ledgers,events=events,
                exact_shared_loci=shared,source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.fixture()
    rows = []
    for line in raw.splitlines():
        r = json.loads(line)
        words = ['a','ay','qa','an','oa','aa','ba','a']
        codes = {c:'A'+str(i) for i,c in enumerate('aynqob',1)}
        units = [[codes[c] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(us)] for us in units]
        rows.append(r | dict(tokens=words,units=units,spans=spans))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        cases = [
            ([[1,0,0],[0,1,0],[0,0,1]],1,Fraction(1,16)),
            ([[0,1,0],[1,0,0],[0,0,1]],-1,Fraction(1,16)),
            ([[1,0,0],[0,1,0],[1,2,0]],0,0),
            ([[1,0,0],[1,0,0],[1,0,0]],0,0),
        ]
        for m,det,sq in cases:
            j = [[Fraction(x) for x in row] for row in m]
            for audit in (False,True):
                a,b,_,_ = dimensions(j,audit)
                assert (a,b)==(det,sq)
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1,1))
            assert r['outcome']=='TWO_FIXED_JUNCTION_PROFILES_OBSTRUCTED'
            assert all(all(e['position'] in range(1,6) for e in events) for events in r['events'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_JUNCTION_PROFILE_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,exact_noncollinear_and_collinear_controls=True,
                      degenerate_and_signed=True,independent_determinant_form=True,
                      body_and_shared_scope=True,support_refusal=True,gzip_json_lines=True,
                      complete_candidate=True,maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error)))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1639.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = edits.read_archive(p,digest,True)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
