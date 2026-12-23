"""Match exact-word companion contexts to a separate Currier-matched group."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1723 as annotation, E1741 as prior

whole, familiar, base = prior.whole, prior.familiar, prior.base
page, edits, aligned, encode = prior.page, prior.edits, prior.aligned, prior.encode
SOURCE = annotation.SOURCE
OUT = 'results/E1767'
REG = 'data/metadata/E1767_registration.json'
PROTOCOL = 'experiments/E1767_COMPANION_VERSUS_CURRIER_PROTOCOL.md'
CODE = 'tools/E1767.py'
MODES = ('BASE', 'COMPANION', 'OTHER')
CONTRASTS = ((1, 0), (2, 0), (1, 2), (2, 1))
CAP = 64


def cell(row, stock):
    return row['role'], int(bool(row['kind'])), row['word'] not in stock


def choose_group(companion, candidates, target, audit):
    def key(g):
        foreign = candidates[g]
        if audit:
            overlap = sum(min(len(companion[k]), len(foreign[k]), CAP) for k in companion.keys() & foreign.keys())
        else:
            overlap = sum(min(len(v), len(foreign.get(k, ())), CAP) for k, v in companion.items())
        return -overlap, sha256(encode([target, g])).digest(), g
    return min(candidates, key=key) if candidates else None


def matched_context(locus, role, companion, foreign, fit, audit):
    table, receipts = {}, []
    for c in (0, 1):
        for novel in (False, True):
            a, b = (d.get((role, c, novel), ()) for d in (companion, foreign))
            n = min(CAP, len(a), len(b))
            if not n:
                continue
            a, b = (prior.select(r, n, locus, audit) for r in (a, b))
            counts = [Counter(r['word'] for r in rs) for rs in (a, b)]
            mass = prior.cell_mass(fit, role, c, novel)
            assert 0 < mass <= 1 and all(h.total() == n for h in counts)
            table[c, novel] = counts, n, mass
            receipts.append(dict(kind=c, novel=novel, count=n, union_types=len(counts[0].keys() | counts[1].keys()),
                                 selected=[sha256(encode([prior.donor_identity(r) for r in rs])).hexdigest()
                                           for rs in (a, b)]))
    return table, receipts


def mix(p, active, w, audit):
    if active is None:
        return [p] * 3, [False, False]
    counts, n, mass = active
    weight = prior.WEIGHT
    if audit:
        pairs = [(1-weight)*p + weight * (mass*h[w]/n) for h in counts]
    else:
        pairs = [(1-weight)*p + (weight*mass/n)*h[w] for h in counts]
    return [p, *pairs], [w in h for h in counts]


def summarize(groups, seed, audit):
    summary = dict(words=sum(map(len, groups.values())), groups=len(groups), contrasts={})
    boot = base.reference_bootstrap if audit else base.bootstrap
    if not groups:
        return summary
    for a, b in CONTRASTS:
        r = [dict(group=g, glyphs=len(rows), gain_bits=fsum(t[a]-t[b] for t in rows)) for g, rows in sorted(groups.items())]
        scores = [x['gain_bits']/x['glyphs'] for x in r]
        stat = boot(r, seed)['summary']
        if len(scores) > 1:
            deletions = [(fsum(scores)-x)/(len(scores)-1) for x in scores]
            stat['deletion'] = [min(deletions), max(deletions)]
        stat['group_scores'] = {x['group']: m for x, m in zip(r, scores, strict=True)}
        summary['contrasts'][MODES[a]+'-'+MODES[b]] = stat
    return summary


def score(rows, fits, labels, seed, audit, budget):
    pages, group_cells, peers = defaultdict(list), defaultdict(lambda: defaultdict(list)), defaultdict(set)
    for r in rows:
        pages[r['page']].append(r)
        g, fold = r['group'], r['fold']
        if labels[g] in annotation.LABELS:
            peers[fold, labels[g]].add(g)
            group_cells[g][cell(r, fits[fold]['stock'])].append(r)
    context_ledger, choices, ledger, hits = [], {}, [], Counter()
    panels = {k: defaultdict(list) for k in ('COMPARABLE', 'ACTIVE', 'NOVEL')}
    for p, targets in sorted(pages.items()):
        budget()
        g, fold = targets[0]['group'], targets[0]['fold']
        assert all((r['group'], r['fold']) == (g, fold) for r in targets)
        label, fit = labels[g], fits[fold]
        if label not in annotation.LABELS:
            choices[p] = dict(group=g, reason='UNCLASSIFIED')
            continue
        companion = {k: [r for r in items if r['page'] != p] for k, items in group_cells[g].items()}
        candidates = {h: group_cells[h] for h in sorted(peers[fold, label]-{g})}
        other = choose_group(companion, candidates, p, audit)
        foreign = candidates[other] if other is not None else {}
        overlap = sum(min(CAP, len(v), len(foreign.get(k, ()))) for k, v in companion.items())
        choices[p] = dict(group=g, fold=fold, label=label, other=other, foreign_candidates=len(candidates), overlap=overlap)
        if not overlap:
            continue
        assert other != g and labels[other] == label
        assert all(r['group'] == g and r['page'] != p and r['fold'] == fold for rs in companion.values() for r in rs)
        assert all(r['group'] == other and r['page'] != p and r['fold'] == fold for rs in foreign.values() for r in rs)
        tables = {}
        for r in targets:
            locus, role, w = (r[k] for k in ('locus', 'role', 'word'))
            key = locus, role
            if key not in tables:
                tables[key], receipts = matched_context(locus, role, companion, foreign, fit, audit)
                context_ledger.append(dict(locus=locus, role=role, cells=receipts))
            table = tables[key]
            if not table:
                continue
            raw, novel = familiar.probabilities(fit, r, audit)
            active = table.get((int(bool(r['kind'])), novel))
            q, match = mix(raw[3], active, w, audit)
            bits = list(map(log2, q))
            panels['COMPARABLE'][g].append(bits)
            if active:
                panels['ACTIVE'][g].append(bits)
            if novel:
                panels['NOVEL'][g].append(bits)
            hits[''.join('1' if m else '0' for m in match)] += 1
            ledger.append(dict(locus=locus, i=r['i'], word_sha=edits.word_hash(w),
                               probabilities=q, donor_hits=match, active=bool(active)))
    forecasts = {k: summarize(rs, seed+j, audit) for j, (k, rs) in enumerate(panels.items())}
    a, b = (forecasts[k] for k in ('COMPARABLE', 'ACTIVE'))
    return dict(forecasts=forecasts, support=a['words']>=500 and a['groups']>=20 and b['words']>=200 and b['groups']>=15,
                hits=dict(hits), choices=choices, contexts=context_ledger, ledger=ledger,
                other_group_use=dict(sorted(Counter(r['other'] for r in choices.values() if r.get('overlap')).items())))


def decision(views):
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE'
    panels = [z['forecasts']['COMPARABLE']['contrasts'] for z in views.values()]
    def passes(t):
        return t['mean'] > .02 and t['low'] > 1e-10
    for a, b in (('COMPANION', 'OTHER'), ('OTHER', 'COMPANION')):
        if all(passes(r[a+'-BASE']) and passes(r[a+'-'+b]) for r in panels):
            return a+'_ADVANTAGE'
    if all(passes(r['OTHER-BASE']) and r['COMPANION-OTHER']['low']>-.01 and r['COMPANION-OTHER']['high']<.01
           for r in panels):
        return 'BROAD_CATEGORY_SUFFICIENT'
    return 'UNRESOLVED'


def evaluate(raw, frame, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for i, (v, recs) in enumerate(entries.items()):
        labels, join_sha = annotation.annotate(v, recs, frame)
        rows = whole.project(recs, audit, budget)
        fits, training = {}, {}
        for j in sorted({r['fold'] for r in rows}):
            budget()
            build = [r for r in rows if r['fold'] != j]
            assert not ({r['group'] for r in build} & {r['group'] for r in rows if r['fold'] == j})
            fits[j], training[str(j)] = prior.prior.fit(build, audit, budget)
        z = score(rows, fits, labels, 1767000+100*i, audit, budget)
        views[v] = z | dict(training=training, join_sha=join_sha, category_groups=dict(Counter(labels.values())))
        checkpoint(dict(view=v, support=z['support'], words=len(rows)))
    status = decision(views)
    return dict(outcome=status, decision=dict(context=status), views=views, source_policy_counts=policy)


def qualify():
    prior.qualify()
    x = {('END', 0, False): [1, 2], ('END', 1, True): [3]}
    y = {('END', 0, False): [5], ('END', 1, True): [6]}
    z = {('END', 0, False): [4, 5, 6, 7]}
    for audit in (False, True):
        assert choose_group(x, {'y': y, 'q': {}}, 'p', audit) == 'y'
        assert choose_group(x, {'y': y, 'z': z}, 'p', audit) == choose_group(x, {'z': z, 'y': y}, 'p', not audit)
        q = [mix(p, ([Counter(a=1), Counter(b=1)], 1, .25), w, audit)[0]
             for p, w in ((.1, 'a'), (.15, 'b'))]
        assert all(abs(fsum(r)-.25)<1e-12 for r in zip(*q, strict=True))
    def panel(a, b, d, lo, hi, support=True):
        scores = {MODES[i]+'-'+MODES[j]: dict(mean=m, low=l, high=h)
                  for (i, j), (m, l, h) in zip(CONTRASTS, [(a, a-.01, a+.01), (b, b-.01, b+.01),
                                                            (d, lo, hi), (-d, -hi, -lo)], strict=True)}
        return {'v': dict(support=support, forecasts={'COMPARABLE': dict(contrasts=scores)})}
    assert decision(panel(.08, .02, .06, .02, .08)) == 'COMPANION_ADVANTAGE'
    assert decision(panel(.02, .08, -.06, -.08, -.02)) == 'OTHER_ADVANTAGE'
    assert decision(panel(.07, .07, 0., -.008, .008)) == 'BROAD_CATEGORY_SUFFICIENT'
    assert decision(panel(.07, .07, 0., -.02, .02)) == 'UNRESOLVED'
    assert decision(panel(.08, .02, .06, .02, .08, False)) == 'UNASSESSABLE'


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 180
    try:
        (text_path, digest), (meta_path, meta_digest) = list(sources.items())
        base.write(f'{out}/{phase}_metadata_journal.json', dict(path=meta_path, sha256=meta_digest))
        consumed.append(meta_path)
        frame_bytes = (ROOT/meta_path).read_bytes()
        assert len(frame_bytes) < 8*1024**2 and sha256(frame_bytes).hexdigest() == meta_digest
        frame = json.loads(frame_bytes)
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=text_path, sha256=digest))
            consumed.append(text_path)
            result = evaluate(edits.read_archive(text_path, digest, True), frame, split, folds, audit, budget, checkpoint, owned)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic()-start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(freeze=freeze, error_type=type(error).__name__,
                   error=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(native_payload_reads=0))
    qualify()
    path, meta = out+'/invented.jsonl.gz', out+'/invented_annotation.json'
    joins, teachers, classification = [], defaultdict(dict), {}
    with gzip.open(ROOT/path, 'xb') as f:
        for row, split, folds in prior.fixture():
            f.write(encode(row))
            if not row['view'].endswith('|strict-v1'):
                continue
            source, group, locus = (row[k] for k in ('source', 'folio_group', 'locus_id'))
            if group not in teachers[source]:
                i = len(teachers[source])
                label = None if i == 0 else annotation.LABELS[(i//5)%2]
                teachers[source][group] = label
                classification[source+':'+group] = dict(source=source, group=group, teacher=label, records=1,
                    L_codes=[label] if label else [], L_states={'known': 1} if label else {'unknown': 1},
                    reason='ALL_KNOWN_SAME' if label else 'UNKNOWN_OR_MIXED')
            joins.append(dict(view=source+'_EVA', source_index=len(joins), locus=locus, page=locus.rsplit('.',1)[0],
                              group=group, fold=row['fold']))
    base.write(meta, dict(passes=True, joins=joins, teachers=dict(teachers), classification=classification))
    sources = {p: base.sha(p) for p in (path, meta)}
    for audit in (False, True):
        receipt = run_once(sources, split, folds, out, audit, '0'*40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] and z['category_groups']['UNCLASSIFIED'] for z in r['views'].values())
    base.write(out+'/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
        checks=['Currier exact joins and unknown refusal', 'foreign overlap and order-invariant ties', 'equal donor counts',
                'normalized mixture and decisions', 'full invented companion and foreign group audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    split, folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE, split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
