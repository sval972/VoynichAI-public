"""Compare leaf-wide, line-independent and linked switching profile laws."""

from collections import defaultdict
from fractions import Fraction
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base

OUT = 'results/E1190'
SEAL = 'results/E1153/production_output_freeze.json'
PRIORS = 'results/E1151_preparation/TRAIN_models.json.gz'
PRIOR_HASH = '8d82bb2b8d3bdf33e0ea0e392ccfb08d52699215535b4caad85548cdd2aa0fcf'
LINE_PATH = re.compile(r'results/E1153/v1/(ZL_EVA|IT_EVA)/fold([0-4])/prediction_(\d+)\.json\.gz')
EXPECTED = {'ZL_EVA': (682, 43, 226), 'IT_EVA': (1575, 45, 1213)}
CONTRASTS = {'switch_minus_leaf': ('switch', 'leaf'), 'switch_minus_iid': ('switch', 'iid'),
             'leaf_minus_iid': ('leaf', 'iid')}
REDRAW = Fraction(1, 8)


def logsum(values):
    peak = max(values)
    return peak + math.log(math.fsum(math.exp(v - peak) for v in values))


def chain_forward(emissions, matrix, anchor):
    states = [-math.inf, -math.inf]
    states[anchor] = emissions[0][anchor]
    for ell in emissions[1:]:
        states = [ell[j] + logsum([states[i] + matrix[i][j] for i in range(2)]) for j in range(2)]
    return logsum(states)


def chain_backward(emissions, matrix, anchor):
    states = [0., 0.]
    for ell in reversed(emissions[1:]):
        states = [logsum([matrix[i][j] + ell[j] + states[j] for j in range(2)]) for i in range(2)]
    return emissions[0][anchor] + states[anchor]


def laws(chains, prior, audit):
    pi = (prior, 1 - prior)
    logpi = list(map(math.log, pi))
    transition = [[math.log((1 - REDRAW) * (i == j) + REDRAW * pi[j]) for j in range(2)] for i in range(2)]
    all_emissions = [ell for chain in chains for ell in chain]
    leaf = logsum([logpi[i] + math.fsum(ell[i] for ell in all_emissions) for i in range(2)])
    iid = math.fsum(logsum([logpi[i] + ell[i] for i in range(2)]) for ell in all_emissions)
    forward = chain_backward if audit else chain_forward
    anchors = [math.fsum(forward(chain, transition, i) for chain in chains) for i in range(2)]
    switch = logsum([logpi[i] + anchors[i] for i in range(2)])
    return dict(leaf=leaf, iid=iid, switch=switch, anchor_logp=anchors)


def chain_loci(rows, audit):
    loci = {row['locus']: row for row in rows}
    assert len(loci) == len(rows)
    next_by = {}
    for row in rows:
        predecessor = row['predecessor_locus']
        if predecessor is None:
            continue
        parent = loci[predecessor]
        page, number = row['locus'].rsplit('.', 1)
        old_page, old_number = predecessor.rsplit('.', 1)
        assert (page, int(number)) == (old_page, int(old_number) + 1)
        assert parent['page'] == row['page'] and predecessor not in next_by
        next_by[predecessor] = row['locus']
    chains = []
    if audit:
        bins = defaultdict(list)
        for locus in loci:
            root, depth = locus, 0
            while loci[root]['predecessor_locus'] is not None:
                root = loci[root]['predecessor_locus']
                depth += 1
                assert depth < len(rows)
            bins[root].append((depth, locus))
        chains = [[locus for _, locus in sorted(entries)] for entries in bins.values()]
    else:
        for root, row in loci.items():
            if row['predecessor_locus'] is not None:
                continue
            chain = [root]
            while chain[-1] in next_by:
                chain.append(next_by[chain[-1]])
            chains.append(chain)
    assert sum(map(len, chains)) == len(rows)
    return sorted(chains)


def project(record, view, fold, index, split, folds, fit_groups):
    fields = ('locus', 'page', 'group', 'fold', 'source_index', 'glyphs', 'predecessor_locus', 'analysis_role')
    row = {key: record[key] for key in fields}
    group = row['group']
    assert row['fold'] == fold == folds[group] and row['source_index'] == index
    assert row['analysis_role'] == split[group]['split'] == 'train' and row['page'] in split[group]['pages']
    assert group not in fit_groups[view][str(fold)] and 0 < row['glyphs']
    reset = record['component_log_probabilities']['RESET']
    row['reset'] = [reset[c] for c in ('A', 'B')]
    assert all(math.isfinite(value) and value <= 1e-8 for value in row['reset'])
    return row


def prepare(rows, view, audit):
    by_group = defaultdict(list)
    for row in rows:
        by_group[row['group']].append(row)
    assert len({row['source_index'] for row in rows}) == len({row['locus'] for row in rows}) == len(rows)
    chains = {group: chain_loci(records, audit) for group, records in sorted(by_group.items())}
    links = sum(row['predecessor_locus'] is not None for row in rows)
    linked_groups = sum(any(len(chain) > 1 for chain in group) for group in chains.values())
    assert (len(rows), len(chains), links) == EXPECTED[view]
    return rows, chains, dict(lines=len(rows), groups=len(chains), links=links, linked_groups=linked_groups,
                              ready=links >= 100 and linked_groups >= 10)


def evaluate(rows, chains, priors, view_index, audit):
    by_locus = {row['locus']: row for row in rows}
    groups = []
    for group, paths in chains.items():
        records = [by_locus[locus] for path in paths for locus in path]
        fold = records[0]['fold']
        assert all(row['fold'] == fold and row['group'] == group for row in records)
        data = [[by_locus[locus]['reset'] for locus in path] for path in paths]
        scores = laws(data, priors[fold], audit)
        if all(len(path) == 1 for path in paths):
            assert abs(scores['leaf'] - scores['switch']) < 1e-9
        groups.append(dict(group=group, fold=fold, glyphs=sum(row['glyphs'] for row in records),
                           lines=len(records), paths=len(paths), scores=scores))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key, (higher, lower) in CONTRASTS.items():
        gains = [dict(group=row['group'], glyphs=row['glyphs'],
                      gain_bits=(row['scores'][higher] - row['scores'][lower]) / math.log(2)) for row in groups]
        contrasts[key] = dict(groups=gains, bootstrap=sampler(gains, 1190000 + view_index))
    return dict(groups=groups, contrasts=contrasts)


def decision(summaries):
    if not summaries:
        return 'UNASSESSABLE_SUPPORT'
    checks = [v[key] for v in summaries.values() for key in ('switch_minus_leaf', 'switch_minus_iid')]
    if all(r['mean'] > .005 and r['low'] > 0 for r in checks):
        return 'SWITCH_ADVANTAGE'
    if all(v['switch_minus_leaf']['mean'] < -.005 and v['switch_minus_leaf']['high'] < 0 for v in summaries.values()):
        return 'LEAF_ADVANTAGE'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1190_registration.json')
    assert reg['passes_per_file'] == dict(producer=1, auditor=1) and reg['prior_sha256'] == PRIOR_HASH
    for path, digest in reg['bindings'].items():
        assert path == SEAL or path.startswith(('data/metadata/', 'tools/', 'experiments/', 'logs/', 'tests/', 'src/'))
        assert base.sha(path) == digest
    manifest = base.load(SEAL)['bindings']
    allowed = {path: digest for path, digest in manifest.items() if LINE_PATH.fullmatch(path)}
    assert len(allowed) == 2257 and len(reg['bindings']) < 40
    allowed[PRIORS] = PRIOR_HASH
    if audit:
        production = base.load(f'{OUT}/producer_complete.json')
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(phase=phase, source_seal=reg['bindings'][SEAL],
                                                 files=len(allowed), one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}
    decoded_bytes = output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        nonlocal decoded_bytes
        digest = allowed.pop(path)
        consumed.append(path)
        blob = (ROOT / path).read_bytes()
        assert len(blob) < 16 * 1024**2 and hashlib.sha256(blob).hexdigest() == digest
        raw = gzip.decompress(blob)
        assert len(raw) < 64 * 1024**2
        decoded_bytes += len(raw)
        budget()
        return json.loads(raw)

    def output(name, value):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            base.near(value, base.readgz(f'{OUT}/producer/{name}.json.gz'), name)
        base.write(path, value, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        fit_groups = base.load('data/metadata/E1153_preregistration.json')['fit_groups']
        bundle = read(PRIORS)['models']
        priors = {view: {entry['fold']: Fraction(entry['prior_A']) for entry in bundle[view]} for view in base.VIEWS}
        del bundle
        assert all(set(p) == set(range(5)) and all(0 < prior < 1 for prior in p.values()) for p in priors.values())
        source_rows = {view: [] for view in base.VIEWS}
        for path in sorted(allowed):
            view, fold, index = LINE_PATH.fullmatch(path).groups()
            source_rows[view].append(project(read(path), view, int(fold), int(index), split, folds, fit_groups))
        assert not allowed
        prepared, gates = {}, {}
        for view in base.VIEWS:
            rows, chains, support = prepare(source_rows[view], view, audit)
            prepared[view] = rows, chains
            gates[view] = support
            output(f'{view}_readiness', dict(rows=rows, chains=chains, support=support,
                                            priors={str(f): str(p) for f, p in priors[view].items()}))
        summaries = {}
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(base.VIEWS):
                result = evaluate(*prepared[view], priors[view], index, audit)
                output(view, result)
                summaries[view] = {key: value['bootstrap']['summary'] for key, value in result['contrasts'].items()}
        outcome = decision(summaries)
        if audit:
            base.near(summaries, production['summaries'], 'summaries')
            assert outcome == production['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries, gates=gates,
                       seconds=time.monotonic() - start, decoded_bytes=decoded_bytes, output_bytes=output_bytes,
                       consumed=len(consumed), consumed_paths_sha256=hashlib.sha256('\n'.join(consumed).encode()).hexdigest(),
                       outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
