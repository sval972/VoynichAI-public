"""Compare matched cross-group context donors for q/y variants."""

from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, groupby
from math import fsum
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import context_transfer as model
from tools import E1575 as common
from tools.context_transfer_checks import qualify, key as owned_key

base, archive, encode = common.base, common.archive, common.encode
OUT = 'results/E1578'
REG = 'data/metadata/E1578_registration.json'
PROTOCOL = 'experiments/E1578_CONTEXT_TRANSFER_PROTOCOL.md'
SOURCES = {phase: {p: h for p,h in paths.items() if p != common.profiles.META}
           for phase,paths in common.SOURCES.items()}
CONTRASTS = (('TRANSFER','BASE'), ('EXACT','BASE'), ('TRANSFER','EXACT'))


def line_sites(frame, key, budget):
    for row in frame:
        budget()
        yield from model.sites(row, common.tokens(row), key)


def cell_key(site):
    return site.group, site.page, site.anchor_scaffold, site.cell


def case_pairs(sites, donors, audit, budget):
    if audit:
        cells = ((key, list(group)) for key,group in groupby(sorted(sites,key=cell_key), cell_key))
    else:
        grouped = defaultdict(list)
        for site in sites:
            grouped[cell_key(site)].append(site)
        cells = sorted(grouped.items())
    # Fit-derived common availability can prioritize geometry. No score or
    # target orientation enters the priority or any tie break.
    by_page = defaultdict(list)
    dispositions = Counter()
    for key, cell in cells:
        budget()
        for a,b in combinations(sorted(cell,key=lambda s:s.target_id),2):
            if a.source_index == b.source_index or a.anchor == b.anchor:
                dispositions['same_line_or_anchor'] += 1
            elif a.target == b.target:
                dispositions['same_target'] += 1
            elif not all(model.remote(x.anchor,y.target) for x in (a,b) for y in (a,b)):
                dispositions['near_pairing'] += 1
            else:
                support = sum(bool(donors.pools(s.anchor,s.cell)) for s in (a,b))
                by_page[key[:2]].append((-support, key, a.target_id, b.target_id, a, b))
    selected = []
    for page, candidates in sorted(by_page.items()):
        used = set()
        for _,_,a_id,b_id,a,b in sorted(candidates,key=lambda item:item[:4]):
            if a_id in used or b_id in used:
                dispositions['already_used'] += 1
                continue
            used.update((a_id,b_id))
            selected.append((a,b))
    return selected, dispositions


def prepare(frame, key, audit, budget):
    cases, dispositions = [], Counter()
    observed_sites = {f: list(line_sites([r for r in frame if r['fold']==f],key,budget)) for f in range(5)}
    unmapped = sum(key(w) is None for r in frame for w in common.tokens(r))
    for fold, sites in observed_sites.items():
        training = (s for f,rows in observed_sites.items() if f!=fold for s in rows)
        donors = model.Donors(training)
        pairs, rejected = case_pairs(sites, donors, audit, budget)
        dispositions.update(rejected)
        for a,b in pairs:
            budget()
            low,high = sorted((a.target,b.target))
            result = model.assignment(donors, replace(a,target=low), replace(b,target=high), audit)
            row = dict(fold=fold, group=a.group, page=a.page, sites=(a.target_id,b.target_id),
                       anchor_scaffold=a.anchor_scaffold, cell=a.cell)
            if result is None:
                cases.append(row | dict(status='TWO_UNFAMILIAR'))
                continue
            probabilities, masses, groups = result
            cases.append(row | dict(status='ASSESSABLE', ascending=a.target==low,
                                    odds={law:str(p) for law,p in probabilities.items()},
                                    matched_masses=masses, matched_groups=groups))
    scored = [r for r in cases if r['status']=='ASSESSABLE']
    informative = [r for r in scored if len(set(r['odds'].values()))>1]
    rival = [r for r in scored if r['odds']['EXACT']!=r['odds']['TRANSFER']]
    counts = dict(candidate_sites=sum(map(len,observed_sites.values())), selected=len(cases),
                  assessable=len(scored), informative=len(informative),
                  informative_groups=len({r['group'] for r in informative}), rival=len(rival),
                  rival_groups=len({r['group'] for r in rival}), unmapped=unmapped,
                  candidate_dispositions=dict(dispositions))
    counts['passes'] = (not unmapped and counts['informative']>=60 and counts['informative_groups']>=15
                        and counts['rival']>=40 and counts['rival_groups']>=12)
    return cases, counts


def summarize(cases, audit, seed):
    grouped = defaultdict(list)
    for row in cases:
        if row['status']!='ASSESSABLE':
            continue
        p = {law:Fraction(value) for law,value in row['odds'].items()}
        if not row['ascending']:
            p = {law:1-value for law,value in p.items()}
        grouped[row['group']].append(model.score(p))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    answer = {}
    for left,right in CONTRASTS:
        rows = [dict(group=g,glyphs=len(events),gain_bits=fsum(e[left]-e[right] for e in events))
                for g,events in sorted(grouped.items())]
        answer[left+'_minus_'+right] = sampler(rows, seed)
    return answer


def decision(results):
    def contrast(view,name):
        return view[name]['summary']

    def transfer(v):
        base = contrast(v,'TRANSFER_minus_BASE')
        return base['mean']>.01 and base['low']>0 and contrast(v,'TRANSFER_minus_EXACT')['low']>-.01

    def exact(v):
        base = contrast(v,'EXACT_minus_BASE')
        relative = contrast(v,'TRANSFER_minus_EXACT')
        return base['mean']>.01 and base['low']>0 and relative['mean']<-.01 and relative['high']<0

    if all(map(transfer,results.values())):
        return 'CROSS_VARIANT_CONTEXT_TRANSFER'
    if all(map(exact,results.values())):
        return 'EXACT_CONTEXT_PREFERRED'
    return 'UNRESOLVED_REMOTE_CONTEXT'


def evaluate(read, audit, budget, checkpoint):
    split = base.load('data/metadata/folio_split.json')
    folds = base.load('data/metadata/E005_development_folds.json')['folds']
    bundle = read(common.RULES)
    assert bundle['format']=='frozen-canonical-group-count-rules-v1' and bundle['no_protected_source']
    snapshot = bundle['maps']
    maps = common.grouping.compile_snapshot(snapshot)
    cases, support = {}, {}
    for view in base.VIEWS:
        frame = common.source_rows(read(f'results/E1165/v1/{view}/frame.json.gz'),split,folds)
        assert (len(frame),sum(r['K']-1 for r in frame),len({r['group'] for r in frame}))==common.EXPECTED[view]
        key = common.key_function(snapshot,maps,view,audit)
        cases[view], support[view] = prepare(frame,key,audit,budget)
        checkpoint(dict(stage='SUPPORT',view=view,**support[view]))
    if not all(r['passes'] for r in support.values()):
        # Keep identity and support certificates without observed assignments or
        # paired score quantities on the unassessable outcome.
        identities = {v:[{k:x for k,x in r.items() if k not in ('odds','ascending')} for r in rows]
                      for v,rows in cases.items()}
        return dict(outcome='UNASSESSABLE_REMOTE_CONTEXT_SUPPORT',support=support,cases=identities)
    results = {v:summarize(rows,audit,1578000+100_000*i) for i,(v,rows) in enumerate(cases.items())}
    return dict(outcome=decision(results),support=support,cases=cases,comparisons=results)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1578.py')))
    start = time.monotonic()
    try:
        checks = qualify()
        def fixture(groups, flip):
            lines = ('z aaa zz ddd','z bbb zz eee',
                     'z qaaa zz eee' if flip else 'z qaaa zz ddd',
                     'z qbbb zz ddd' if flip else 'z qbbb zz eee')
            return [dict(group=f'owned{i}',page=f'owned{i}r',fold=i%5,source_index=4*i+j,line=line)
                    for i in range(groups) for j,line in enumerate(lines)]
        invariant, specific = fixture(20,False), fixture(40,True)
        for audit in (False,True):
            cases, support = prepare(invariant,owned_key,audit,lambda:None)
            assert support['selected']==40 and support['informative']==40 and support['rival']==0
            assert not support['passes']
            scores = summarize(cases,audit,1578000)
            assert decision({'OWNED':scores})=='CROSS_VARIANT_CONTEXT_TRANSFER'
            cases, support = prepare(specific,owned_key,audit,lambda:None)
            assert support['selected']==80 and support['rival']==80 and support['passes']
            scores = summarize(cases,audit,1578000)
            outcome = decision({'OWNED':scores})
            assert outcome=='EXACT_CONTEXT_PREFERRED'
            receipt = common.lifecycle.finalize(dict(outcome=outcome,owned_only=True,cases=cases,
                support=support,scores=scores),audit,'0'*40,folder+'/finalizer',[],0.,0)
        checks.update(seconds=time.monotonic()-start,actual_selector_fit_summary_and_finalizers=True,
                      owned_gate_refusal_and_admission=True,maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                                                       source_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['sources'] == SOURCES and all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, 'tools/E1578.py', 'src/statistics/context_transfer.py'):
        assert sha256(subprocess.check_output(['git', 'show', f'{freeze}:{p}'], cwd=ROOT)).hexdigest() == base.sha(p)
    allowed = SOURCES[phase]
    with (ROOT/OUT/f'{phase}_started.json').open('x', encoding='utf8') as file:
        file.write(encode(dict(freeze_commit=freeze, sources=allowed, role='TRAIN_ONLY')).decode())
    start = time.monotonic()
    peak, consumed = 0, []

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak, common.working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x', encoding='utf8') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('x', encoding='utf8') as progress:
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                consumed.append(path)
                journal.write(encode(dict(path=path, sha256=allowed[path], role='TRAIN_OR_FROZEN_RULES')).decode())
                journal.flush()
                if path.endswith('.gz'):
                    raw = archive.read_once(path, allowed[path], cap=16*1024**2)
                else:
                    raw = (ROOT/path).read_bytes()
                    assert len(raw) <= 8*1024**2 and sha256(raw).hexdigest() == allowed[path]
                return json.loads(raw)

            def checkpoint(row):
                progress.write(encode(row).decode())
                progress.flush()
                assert progress.tell() < 4*1024**2

            result = evaluate(read, audit, budget, checkpoint)
        assert set(consumed) == set(allowed)
        budget()
        assert len(encode(result)) <= 8*1024**2, 'OUTPUT_CAP'
        print(json.dumps(common.lifecycle.finalize(result, audit, freeze, OUT, consumed,
                                                    time.monotonic()-start, peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, error=str(error),
                                                              consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()
