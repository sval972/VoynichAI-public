"""Bound a stationary run mixture after adversarial terminal censoring."""

from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from math import fsum
import gzip
import json
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1621 as prior

base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.prior.prior.working_set, prior.prior.prior.finalize
SOURCE, CHANNELS, SIGNS = prior.SOURCE, prior.CHANNELS, prior.SIGNS
OUT = 'results/E1637'
REG = 'data/metadata/E1637_registration.json'
PROTOCOL = 'experiments/E1637_EDGE_CENSORED_RUN_PROTOCOL.md'
ALLOWANCES = (0,1,2)


def gap(s2,s3,c1,c2,audit=False):
    half = Fraction(1,2)
    if audit:
        f = lambda x: (s2+x)**2 - s3-c2-x
        return min((f(x),x) for x in (0,c1,half-s2) if 0<=x<=c1)
    x = min(c1,max(0,half-s2))
    return (s2+x)**2 - s3-c2-x,x


def moments(counts,k):
    n = sum(counts.values())
    return tuple(Fraction(sum(v for (count,remaining),v in counts.items() if f(count,remaining)),n)
                 for f in (lambda c,r:c>=2,lambda c,r:c>=3,
                           lambda c,r:c==1 and r<=k,lambda c,r:c==2 and r<=k))


def mix_certificate(s2,s3):
    assert 0<=s2<=1 and s2*s2<=s3<=s2
    if s2==0:
        return dict(continuation_exact='0',weight_exact='1')
    p = s3/s2
    w = s2/p
    assert 0<=w<=1 and 0<p<=1 and w*p==s2 and w*p*p==s3
    return dict(continuation_exact=str(p),weight_exact=str(w))


def analyze(counts,seed,audit):
    n = len(counts)
    pooled = Counter()
    for c in counts.values():
        pooled.update(c)
    rng = random.Random(seed)
    indices = [[rng.randrange(n) for _ in range(n)] for _ in range(2000)]
    adder = sum if audit else fsum
    cells = []
    for k in ALLOWANCES:
        m = [moments(c,k) for c in counts.values()]
        means = [sum(col)/n for col in zip(*m,strict=True)]
        d,x = gap(*means,audit)
        s2,s3,_,c2 = means
        mixture = mix_certificate(s2+x,s3+c2+x) if d<=0 else None
        by_stat = [tuple(map(float,col)) for col in zip(*m,strict=True)]
        draws = [gap(*(adder(col[j] for j in draw)/n for col in by_stat),audit)[0] for draw in indices]
        ordered = sorted(draws)
        cells.append(dict(k=k,moments_exact=list(map(str,means)),best_lift_single_exact=str(x),
                          min_gap_exact=str(d),min_gap=float(d),pooled_min_gap_exact=str(gap(*moments(pooled,k),audit)[0]),
                          mixture=mixture,low=ordered[49],high=ordered[1949],draws=draws,
                          obstruction=d>Fraction(3,100) and ordered[49]>1e-10))
    assert all(x['min_gap']>=y['min_gap'] for x,y in zip(cells,cells[1:]))
    return dict(allowances=cells,indices=indices)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=((200,20),(120,15))):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    ledgers,rows,common = prior.project(entries,audit,budget)
    assert owned or len(common)==441
    for v in edits.VIEWS:
        for r in rows[v]:
            word = entries[v][r['locus']]['tokens'][r['position']]
            after = r['start']+r['count']
            assert after<=len(word) and word[r['start']:after]==r['glyph']*r['count']
            r['suffix'] = len(word[after:]) if audit else len(word)-after
    shared = set(common)
    assert [r for r in rows['IT_EVA'] if r['locus'] in shared]==rows['EXACT_SHARED']
    cells = {}
    for i,v in enumerate(CHANNELS):
        budget()
        cells[v] = {}
        for j,glyph in enumerate(SIGNS):
            counts = defaultdict(Counter)
            for r in rows[v]:
                if r['glyph']==glyph:
                    counts[r['group']][(r['count'],r['suffix'])] += 1
            counts = dict(sorted(counts.items()))
            total = sum(sum(c.values()) for c in counts.values())
            min_n,min_g = limits[v=='EXACT_SHARED']
            support = dict(runs=total,groups=len(counts),passes=total>=min_n and len(counts)>=min_g)
            tables = {g:[[n,k,c] for (n,k),c in sorted(d.items())] for g,d in counts.items()}
            cells[v][glyph] = dict(support=support,tables=tables)
            if support['passes']:
                cells[v][glyph]['analysis'] = analyze(counts,1637000+10*i+j,audit)
        checkpoint(dict(stage='RUN_EDGE_CENSORING_VIEW',view=v,signs={s:x['support'] for s,x in cells[v].items()}))
    decisions = {}
    for glyph in SIGNS:
        view_cells = [cells[v][glyph] for v in CHANNELS]
        if not all(c['support']['passes'] for c in view_cells):
            decisions[glyph] = dict(status='UNASSESSABLE_SUPPORT')
        else:
            excluded = [k for k in ALLOWANCES if all(c['analysis']['allowances'][k]['obstruction'] for c in view_cells)]
            decisions[glyph] = dict(status='EDGE_CENSORED_MIXTURE_OBSTRUCTED' if excluded else 'NO_JOINT_OBSTRUCTION',
                                    jointly_excluded_allowances=excluded)
    return dict(outcome='EDGE_CENSORING_DECISIONS',decisions=decisions,cells=cells,
                identities=ledgers,runs=rows,exact_shared_loci=common,source_policy_counts=policy)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        assert gap(Fraction(7,10),Fraction(1,20),Fraction(1,20),Fraction(1,5))[0]==Fraction(6,25)
        assert gap(Fraction(1,5),0,Fraction(4,5),Fraction(1,5))==(Fraction(-1,4),Fraction(3,10))
        assert gap(Fraction(1,5),0,Fraction(1,10),0)==(Fraction(-1,100),Fraction(1,10))
        assert gap(1,0,0,0)==(1,0)
        assert mix_certificate(Fraction(1,2),Fraction(1,4))['weight_exact']=='1'
        assert mix_certificate(0,0)['continuation_exact']=='0'
        for n in range(1,9):
            for a in range(n+1):
                for b in range(a+1):
                    for c in range(n-a+1):
                        for d in range(a-b+1):
                            z = tuple(Fraction(x,n) for x in (a,b,c,d))
                            q,x = gap(*z)
                            assert gap(*z,True)==(q,x)
                            if q<=0:
                                mix_certificate(z[0]+x,z[1]+z[3]+x)
        raw,split,folds = prior.fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,((1,1),(1,1)))
            assert all({u['suffix'] for u in r['runs'][v]} >= {0,1,2} for v in CHANNELS)
            assert all(r['cells'][v]['i']['analysis']['allowances'][0]['obstruction'] for v in CHANNELS)
            assert all(r['cells'][v]['i']['analysis']['allowances'][2]['mixture'] for v in CHANNELS)
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True)
        assert all(d['status']=='UNASSESSABLE_SUPPORT' for d in refused['decisions'].values())
        checks = dict(status='PASS',source_payload_reads=0,independent_endpoint_vertex_minimum=True,
                      exact_feasible_mixture_construction=True,internal_and_censored_controls=True,
                      support_refusal_and_full_shared_identity=True,gzip_json_lines=True,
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
    for path in (REG,PROTOCOL,'tools/E1637.py'):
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
