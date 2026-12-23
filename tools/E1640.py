"""Enclose the run-duration discrepancy over recorded gap alternatives."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product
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
from tools import E1621 as prior

base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.prior.prior.working_set, prior.prior.prior.finalize
SOURCE, SIGNS = prior.SOURCE, prior.SIGNS
OUT = 'results/E1640'
REG = 'data/metadata/E1640_registration.json'
PROTOCOL = 'experiments/E1640_RECORDED_GAP_RUN_PROTOCOL.md'
POLICIES = ('ZL|uncertain-join-v1','ZL|uncertain-split-v1')
COHORTS = ('ALL_PAIRED','VARIABLE_TAIL')
ANCHORS = dict(i=Fraction(7,10),e=Fraction(1,4))


def parse(raw,split,folds,budget,owned):
    records = {p:{} for p in POLICIES}
    dispositions = Counter()
    for line in raw.splitlines():
        if not line.strip():
            continue
        budget()
        r = json.loads(line)
        src,p = r['view'].split('|')
        assert src==r['source'] and p in edits.projection.POLICIES
        assert (r['alphabet'],r['source_sha256'])==edits.projection.SOURCE_INFO[src]
        locus,group,fold = r['locus_id'],r['folio_group'],r['fold']
        page = locus.rsplit('.',1)[0]
        assert r['split']=='train' and split[group]['split']=='train' and fold==folds[group] and page in split[group]['pages']
        dispositions[r['view']] += 1
        if r['view'] not in POLICIES:
            continue
        assert locus not in records[r['view']]
        assert 0<r['source_line_start']<=r['source_line_end']
        assert r['span_coordinates']=='policy-normalized token codepoint offsets'
        words = r['tokens']
        assert words and all(re.fullmatch('[a-z]+',w) for w in words)
        role = {k:r[k] for k in edits.ROLE_FIELDS if k!='view'}
        records[r['view']][locus] = (role,words)
    assert owned or dispositions==edits.POLICY_COUNTS
    return [records[p] for p in POLICIES],dict(sorted(dispositions.items()))


def project(join,split,audit,budget):
    lines,runs = [],[]
    for locus in sorted(join.keys() | split.keys()):
        budget()
        entry = dict(locus=locus)
        for p,records in (('join',join),('split',split)):
            if locus in records:
                role,words = records[locus]
                entry[p] = dict(role=role,token_digest=edits.sha256(encode(words)).hexdigest(),words=len(words))
        lines.append(entry)
        if locus not in join or locus not in split:
            entry['status'] = 'JOIN_ONLY' if locus in join else 'SPLIT_ONLY'
            continue
        (a_role,a_words),(b_role,b_words) = join[locus],split[locus]
        a,b = ''.join(a_words),''.join(b_words)
        fixed,split_cuts = (set(list(accumulate(map(len,w)))[:-1]) for w in (a_words,b_words))
        if a_role!=b_role or a!=b or not fixed<=split_cuts:
            entry['status'] = 'DISCORDANT_PAIR'
            continue
        start = len(a_words[0])
        optional = sorted(c for c in split_cuts-fixed if c>start)
        fixed_tail = sorted(c for c in fixed if c>start)
        variable = bool(optional)
        entry.update(status='VARIABLE_TAIL' if variable else 'FIXED_TAIL',
                     prefix_length=start,excluded_prefix_sha256=edits.word_hash(a[:start]),
                     first_boundaries_differ=start!=len(b_words[0]),
                     paired_tail_sha256=edits.word_hash(a[start:]),fixed=fixed_tail,optional=optional)
        endpoints = [start,*fixed_tail,len(a)]
        for first,last in zip(endpoints,endpoints[1:]):
            for sign,offset,n in prior.word_runs(a[first:last],audit):
                begin = first+offset
                cuts = [c-begin for c in optional if begin<c<begin+n]
                runs.append(dict(locus=locus,group=a_role['folio_group'],start=begin,sign=sign,
                                 length=n,cuts=cuts,variable_tail=variable))
    return lines,runs


def tally(lengths):
    return len(lengths),sum(x>=2 for x in lengths),sum(x>=3 for x in lengths)


def add(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


def best(frontier,x,r):
    n,a,b = x
    incumbent = frontier.get(n)
    if incumbent is None or (2*r*a-b,a,b)<(2*r*incumbent[1]-incumbent[2],incumbent[1],incumbent[2]):
        frontier[n] = x


def options(length,cuts,r,audit):
    boundaries = [0,*cuts,length]
    if audit:
        boundaries.reverse()
    solved = [{0:(0,0,0)}]
    for j,end in enumerate(boundaries[1:],1):
        frontier = {}
        for k,start in enumerate(boundaries[:j]):
            segment = tally([abs(end-start)])
            for a in solved[k].values():
                best(frontier,add(a,segment),r)
        solved.append(frontier)
    return solved[-1]


def reduce_group(rows,r,audit,budget):
    fixed = (0,0,0)
    joined = (0,0,0)
    split = (0,0,0)
    variables = []
    for row in rows:
        n,cuts = row['length'],row['cuts']
        one = tally([n])
        joined = add(joined,one)
        if cuts:
            bounds = [0,*cuts,n]
            split = add(split,tally([b-a for a,b in zip(bounds,bounds[1:])]))
            variables.append(options(n,cuts,r,audit))
        else:
            fixed = add(fixed,one)
            split = add(split,one)
    frontier = {fixed[0]:fixed}
    for candidate in variables:
        budget()
        combined = {}
        for a,b in product(frontier.values(),candidate.values()):
            best(combined,add(a,b),r)
        frontier = combined
    feasible = [v for _,v in sorted(frontier.items())]
    assert feasible[0]==joined and feasible[-1]==split
    def ratio(x):
        n,a,b = x
        return (2*r*a-b)/n
    winner = min(feasible,key=lambda x:(ratio(x),*x))
    return dict(join=joined,split=split,witness=winner,minimum_linear_exact=str(ratio(winner)),frontier=feasible)


def analyze(groups,r,seed,audit,budget):
    parts = {g:reduce_group(rows,r,audit,budget) for g,rows in sorted(groups.items())}
    n = len(parts)
    values = [Fraction(d['minimum_linear_exact']) for d in parts.values()]
    lower = sum(values)/n-r*r
    all_draws,indices = [],[]
    rng = random.Random(seed)
    adder = sum if audit else fsum
    floats = list(map(float,values))
    for _ in range(2000):
        d = [rng.randrange(n) for _ in range(n)]
        indices.append(d)
        all_draws.append(adder(floats[j] for j in d)/n-float(r*r))
    ordered = sorted(all_draws)
    comparisons = {}
    for key in ('join','split','witness'):
        m = [d[key] for d in parts.values()]
        s2,s3 = (sum(Fraction(t[j],t[0]) for t in m)/n for j in (1,2))
        comparisons[key] = dict(s2_exact=str(s2),s3_exact=str(s3),discrepancy_exact=str(s2*s2-s3))
    upper = Fraction(comparisons['witness']['discrepancy_exact'])
    assert upper-lower==(Fraction(comparisons['witness']['s2_exact'])-r)**2
    return dict(groups=parts,lower_exact=str(lower),upper_exact=str(upper),comparisons=comparisons,
                low=ordered[49],high=ordered[1949],draws=all_draws,indices=indices,
                obstruction=lower>Fraction(3,100) and ordered[49]>1e-10)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(200,20)):
    paired,policies = parse(raw,split,folds,budget,owned)
    lines,runs = project(*paired,audit,budget)
    cells = {}
    for i,cohort in enumerate(COHORTS):
        cells[cohort] = {}
        for j,sign in enumerate(SIGNS):
            groups = defaultdict(list)
            for row in runs:
                if row['sign']==sign and (i==0 or row['variable_tail']):
                    groups[row['group']].append(row)
            n,m = sum(map(len,groups.values())),len(groups)
            support = dict(join_runs=n,groups=m,alterable=sum(bool(r['cuts']) for rows in groups.values() for r in rows),
                           alterable_groups=sum(any(r['cuts'] for r in rows) for rows in groups.values()),
                           passes=n>=limits[0] and m>=limits[1])
            result = dict(support=support)
            if support['passes']:
                result['analysis'] = analyze(groups,ANCHORS[sign],1640000+10*i+j,audit,budget)
            cells[cohort][sign] = result
        checkpoint(dict(stage='GAP_RUN_COHORT',cohort=cohort,support={s:r['support'] for s,r in cells[cohort].items()}))
    decisions = {}
    for sign in SIGNS:
        comp = [c[sign] for c in cells.values()]
        decisions[sign] = ('UNASSESSABLE_SUPPORT' if not all(r['support']['passes'] for r in comp)
                           else 'ALL_RECORDED_GAP_CHOICES_OBSTRUCTED' if all(r['analysis']['obstruction'] for r in comp)
                           else 'NO_JOINT_GAP_RUN_OBSTRUCTION')
    return dict(outcome='RECORDED_GAP_RUN_DECISIONS',decisions=decisions,cells=cells,
                line_ledger=lines,run_components=runs,source_policy_counts=policies)


def fixture():
    raw,split,folds = prior.fixture()
    rows = []
    for line in raw.splitlines():
        row = json.loads(line)
        if row['source']!='ZL' or row['view']!='ZL|strict-v1':
            continue
        for view,words in zip(POLICIES,(['ab','aiia','eela','aiia','z'],['a','b','ai','ia','ee','la','aiia','z']),strict=True):
            rows.append(row | dict(view=view,tokens=words))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        for r in ANCHORS.values():
            for n in range(1,8):
                for allowed in product((False,True),repeat=n-1):
                    cuts = [k for k,yes in enumerate(allowed,1) if yes]
                    exact = {}
                    for select in product((False,True),repeat=len(cuts)):
                        bounds = [0,*(c for c,yes in zip(cuts,select,strict=True) if yes),n]
                        best(exact,tally([b-a for a,b in zip(bounds,bounds[1:])]),r)
                    assert options(n,cuts,r,False)==options(n,cuts,r,True)==exact
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1))
            assert all(x['prefix_length']==2 and x['first_boundaries_differ'] for x in r['line_ledger'])
            assert all(x['start']>=2 for x in r['run_components'])
            assert all(c['i']['support']['alterable']>0 and c['e']['support']['alterable']==0 for c in r['cells'].values())
            assert all(Fraction(c['i']['analysis']['comparisons']['witness']['discrepancy_exact'])<1 for c in r['cells'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True)
        assert set(refused['decisions'].values())=={'UNASSESSABLE_SUPPORT'}
        checks = dict(status='PASS',source_payload_reads=0,exhaustive_cut_frontiers=True,
                      prefix_and_fixed_gap_invariance=True,feasible_witness_and_bound=True,
                      support_refusal=True,gzip_json_lines=True,complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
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
    for path in (REG,PROTOCOL,'tools/E1640.py'):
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
