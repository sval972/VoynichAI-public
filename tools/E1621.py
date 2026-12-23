"""Test the first two survival constraints of a geometric run mixture."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from math import fsum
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
from tools import E1617 as prior

base,encode,edits = prior.base,prior.encode,prior.edits
OUT = 'results/E1621'
REG = 'data/metadata/E1621_registration.json'
PROTOCOL = 'experiments/E1621_RUN_DURATION_PROTOCOL.md'
SOURCE = prior.SOURCE
SIGNS = ('i','e')
CHANNELS = ('ZL_EVA','IT_EVA','EXACT_SHARED')


def word_runs(word,audit):
    if audit:
        return [(m.group()[0],m.start(),len(m.group())) for m in re.finditer(r'i+|e+',word)]
    start = 0
    result = []
    for glyph,run in groupby(word):
        n = sum(1 for _ in run)
        if glyph in SIGNS:
            result.append((glyph,start,n))
        start += n
    return result


def project(entries,audit,budget):
    ledgers,observations = {},{}
    for v,records in entries.items():
        lines,runs = [],[]
        for locus,r in sorted(records.items()):
            budget()
            words = r['tokens'][1:]
            ident = {k:r[k] for k in ('page','group','fold')}
            loc = ident | dict(locus=locus)
            excluded = 0
            for i,w in enumerate(words,1):
                if not re.fullmatch(r'[a-z]+',w):
                    excluded += 1
                    continue
                digest = edits.word_hash(w)
                for glyph,start,n in word_runs(w,audit):
                    runs.append(loc | dict(position=i,word_sha256=digest,glyph=glyph,start=start,count=n))
            lines.append(loc | dict(conversion_identity=r['role'],tail_sha256=edits.sha256(encode(words)).hexdigest(),
                                    words=len(words),excluded_words=excluded))
        ledgers[v],observations[v] = lines,runs
    left,right = (entries[v] for v in edits.VIEWS)
    common = set()
    for locus in sorted(left.keys() & right.keys()):
        a,b = left[locus],right[locus]
        assert all(a[k]==b[k] for k in ('page','group','fold'))
        if a['tokens'][1:]==b['tokens'][1:]:
            common.add(locus)
    shared_a,shared_b = ([r for r in observations[v] if r['locus'] in common] for v in edits.VIEWS)
    assert shared_a==shared_b
    observations['EXACT_SHARED'] = shared_a
    return ledgers,observations,sorted(common)


def discrepancy(s2,s3):
    return s2*s2-s3


def count_groups(rows,glyph):
    groups = defaultdict(Counter)
    for r in rows:
        if r['glyph']==glyph:
            groups[r['group']][r['count']] += 1
    return {g:dict(sorted(c.items())) for g,c in sorted(groups.items())}


def moments(counts):
    n = sum(counts.values())
    return tuple(Fraction(sum(c for k,c in counts.items() if k>=threshold),n) for threshold in (2,3))


def analyze(groups,seed,audit):
    moments_by_group = [moments(c) for c in groups.values()]
    n = len(moments_by_group)
    s2,s3 = (sum(p[i] for p in moments_by_group)/n for i in (0,1))
    exact = discrepancy(s2,s3)
    pooled = Counter()
    for c in groups.values():
        pooled.update(c)
    p2,p3 = moments(pooled)
    x,y = zip(*[tuple(map(float,p)) for p in moments_by_group],strict=True)
    rng = random.Random(seed)
    indices,draws = [],[]
    adder = sum if audit else fsum
    for _ in range(2000):
        d = [rng.randrange(n) for _ in range(n)]
        indices.append(d)
        draws.append(discrepancy(adder(x[j] for j in d)/n,adder(y[j] for j in d)/n))
    ordered = sorted(draws)
    return dict(s2_exact=str(s2),s3_exact=str(s3),delta_exact=str(exact),delta=float(exact),
                pooled_s2_exact=str(p2),pooled_s3_exact=str(p3),pooled_delta_exact=str(discrepancy(p2,p3)),
                pooled_histogram=dict(sorted(pooled.items())),tv_floor_exact=str(max(exact,0)/3),
                low=ordered[49],high=ordered[1949],draws=draws,indices=indices,
                obstruction=exact>Fraction(3,100) and ordered[49]>1e-10)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=((200,20),(120,15))):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    ledgers,observations,common = project(entries,audit,budget)
    assert owned or len(common)==441
    cells = {}
    for v in CHANNELS:
        cells[v] = {}
        for glyph in SIGNS:
            counts = count_groups(observations[v],glyph)
            n,g = sum(sum(c.values()) for c in counts.values()),len(counts)
            min_n,min_g = limits[v=='EXACT_SHARED']
            cells[v][glyph] = dict(groups=counts,support=dict(runs=n,groups=g,passes=n>=min_n and g>=min_g))
    checkpoint(dict(stage='RUN_DURATION_SUPPORT',views={v:{k:c['support'] for k,c in d.items()} for v,d in cells.items()}))
    for i,v in enumerate(CHANNELS):
        for j,glyph in enumerate(SIGNS):
            r = cells[v][glyph]
            if r['support']['passes']:
                r['analysis'] = analyze(r['groups'],1621000+10*i+j,audit)
    flags = {}
    for glyph in SIGNS:
        rs = [cells[v][glyph] for v in CHANNELS]
        if not all(r['support']['passes'] for r in rs):
            flags[glyph] = 'UNASSESSABLE_RUN_DURATION_SUPPORT'
        elif all(r['analysis']['obstruction'] for r in rs):
            flags[glyph] = 'STATIONARY_RUN_MIXTURE_OBSTRUCTED'
        else:
            flags[glyph] = 'NO_JOINT_STATIONARY_RUN_OBSTRUCTION'
    outcome = ('BOTH_RUN_TYPES_OBSTRUCT_STATIONARY_MIXTURE' if len(set(flags.values()))==1
               and flags[SIGNS[0]]=='STATIONARY_RUN_MIXTURE_OBSTRUCTED' else 'RUN_TYPE_SPECIFIC_DECISIONS')
    return dict(outcome=outcome,decisions=flags,cells=cells,identities=ledgers,runs=observations,
                exact_shared_loci=common,source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.fixture()
    rows = []
    for line in raw.splitlines():
        r = json.loads(line)
        words = ['a','aiiee','iiie','eii','eiie','eeeeee']
        seq = [['A'+str('aei'.index(c)+1) for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(units)] for units in seq]
        rows.append(r | dict(tokens=words,units=seq,spans=spans))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        weights = (Fraction(1,4),Fraction(3,4))
        parameters = (Fraction(1,5),Fraction(4,5))
        s2,s3 = [sum(w*p**k for w,p in zip(weights,parameters,strict=True)) for k in (1,2)]
        assert discrepancy(s2,s3)<0
        assert discrepancy(Fraction(3,5),Fraction(9,25))==0
        assert discrepancy(*moments({2:12}))==1
        assert word_runs('ieiieee',False)==word_runs('ieiieee',True)==[('i',0,1),('e',1,1),('i',2,2),('e',4,3)]
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,((1,1),(1,1)))
            assert all(c['i']['analysis']['obstruction'] for c in r['cells'].values())
            assert all(c['e']['analysis']['pooled_histogram'][6]>0 for c in r['cells'].values())
            receipt = prior.prior.finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True,((10000,20),(10000,15)))
        assert set(refused['decisions'].values())=={'UNASSESSABLE_RUN_DURATION_SUPPORT'}
        checks = dict(status='PASS',source_payload_reads=0,mixture_and_constant_controls=True,
                      exact_duration_obstruction=True,retains_long_and_edge_runs=True,
                      paired_scope_and_support_refusal=True,gzip_json_lines=True,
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
    for path in (REG,PROTOCOL,'tools/E1621.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,prior.prior.working_set())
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
        print(json.dumps(prior.prior.finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
