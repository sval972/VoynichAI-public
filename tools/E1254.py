"""Assess q switching under both original uncertain-gap TRAIN policies."""

from collections import defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import uncertain_local_position as layout
from tools import E1168_io as source
from tools import E1240 as native
from tools import E1252 as switching

base, opened = switching.base, switching.opened
OUT = 'results/E1254'
SOURCES = {source.SOURCE: source.HASH}
POLICIES = layout.POLICIES


def line_order(rows):
    pages = defaultdict(list)
    for row in sorted(rows, key=lambda r: r['source_index']):
        pages[row['page']].append(row['locus'])
    return dict(pages)


def archive(frame, occurrences, rejected):
    pages = {row['source_index']: row['page'] for row in frame}
    by_page = defaultdict(list)
    empty = []
    for row in occurrences:
        if row['locus'] in rejected:
            continue
        word = row['word']
        marked = word[0] == 'q'
        skeleton = word[1:] if marked else word
        entry = dict(native.occurrence_id(row), page=pages[row['source_index']], base=list(skeleton),
                     role='LAST' if row['terminal'] else 'SECOND' if row['position'] == 1 else 'INTERIOR',
                     previous_y=row['previous'] == 'y', q=marked)
        if skeleton:
            assert word[-1] == skeleton[-1]
            by_page[entry['page']].append(entry)
        else:
            empty.append(entry)
    return dict(pages=[dict(page=p, slots=rows) for p, rows in sorted(by_page.items())], empty=empty,
                support=dict(eligible=sum(map(len, by_page.values()))))


def paired_projection(packet, scope, split, audit, budget):
    frame = layout.project(packet, scope, split, audit)
    assert frame['readiness']['ready']
    assert line_order(frame['rows'][POLICIES[0]]) == line_order(frame['rows'][POLICIES[1]])
    projections, excluded = {}, {}
    for policy in POLICIES:
        budget()
        observations, excluded_lines = native.project(frame['rows'][policy], audit)
        projections[policy] = observations
        excluded[policy] = {r['locus']: r['reason'] for r in excluded_lines}
        assert len(excluded[policy]) == len(excluded_lines)
    rejected = set().union(*(set(v) for v in excluded.values()))
    archives = {p: archive(frame['rows'][p], projections[p], rejected) for p in POLICIES}
    rows_by_policy = {p: {r['locus']: r for r in frame['rows'][p]} for p in POLICIES}
    dispositions = []
    for initial in frame['rows'][POLICIES[0]]:
        locus = initial['locus']
        policy_state = {}
        for policy in POLICIES:
            row = rows_by_policy[policy][locus]
            policy_state[policy] = dict(source_index=row['source_index'], words=row['K'],
                                        excluded_reason=excluded[policy].get(locus))
        dispositions.append(dict(locus=locus, page=initial['page'], group=initial['group'], fold=initial['fold'],
                                 admitted=locus not in rejected, policies=policy_state))
    assert len(dispositions)-sum(r['admitted'] for r in dispositions) == len(rejected)
    return archives, dict(original_readiness=frame['readiness'], original_excluded=frame['excluded'],
                          dispositions=dispositions, paired_admitted=len(dispositions)-len(rejected),
                          policy_exclusion_counts={p: len(v) for p, v in excluded.items()})


def run(packet, scope, split, audit, budget):
    archives, population = paired_projection(packet, scope, split, audit, budget)
    results = {p: switching.prepare(archives[p], audit, budget) for p in POLICIES}
    outcome, summaries = switching.analyze(results, budget)
    return dict(outcome=outcome, summaries=summaries, population=population, policies=results,
                support={policy: result['support'] for policy, result in results.items()})


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1254_registration.json')
    assert reg['sources'] == SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert reg['policies'] == list(POLICIES)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    metadata = base.load('data/metadata/E1168_preregistration.json')
    assert metadata['sources'] == SOURCES and metadata['scope'] == reg['scope']
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=SOURCES, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    try:
        split = base.load('data/metadata/folio_split.json')
        consumed.append(source.SOURCE)
        packet = json.loads(opened.archive.read_once(source.SOURCE, source.HASH))
        result = run(packet, reg['scope'], split, audit, budget)
        if audit:
            base.near(result, base.readgz(producer_path), 'both-policy q switching')
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        population = {k: result['population'][k] for k in ('paired_admitted', 'policy_exclusion_counts')}
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], population=population, support=result['support'],
                       outputs=outputs, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_q_uncertain_spacing import fixture
    packet, scope, split = fixture()
    produced = run(packet, scope, split, False, lambda: None)
    audited = run(packet, scope, split, True, lambda: None)
    assert json.loads(json.dumps(produced)) == audited
    assert produced['outcome'] == 'COORDINATED_SWITCH_SUPPORTED'
    print('Real entry point and paired-policy producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
