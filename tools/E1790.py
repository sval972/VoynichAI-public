"""Bound shared grammar-core rates among aligned cross-line one-edit pairs."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1781 as prior
from tools import E1503_math as grammar

base, page, edits, aligned, encode = prior.base, prior.page, prior.edits, prior.aligned, prior.encode
matched, aligned_scope, bound = prior.matched, prior.aligned_scope, prior.bound
STRUCTURE = 'results/E1494/normal_structure.json'
STRUCTURE_SHA = 'f54528ac8a049cd1ae74e3a1a45ffbd01a2e74e8bcd14ca702c9b7b00b3b342d'
SOURCE = prior.SOURCE | {STRUCTURE: STRUCTURE_SHA}
OUT = 'results/E1790'
REG = 'data/metadata/E1790_registration.json'
PROTOCOL = 'experiments/E1790_CORE_EDIT_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1790.py'
KINDS = ('PRESERVED', 'CHANGED', 'UNRESOLVED')
STRATA = tuple((operation, location) for operation in prior.OPS for location in prior.KINDS)


def classify(edge, features, audit):
    a, b = edge
    op, site, positions, _, _ = prior.classify(a, b, audit)
    u, v = features[a]['block'], features[b]['block']
    kind = 'UNRESOLVED' if u is None or v is None else 'PRESERVED' if u == v else 'CHANGED'
    return (op, site), kind, positions


def law_shares(law, tags):
    p, q = law['p'], law['q']
    iid, edit = Counter(), Counter()
    for (a, b), (stratum, kind, _) in tags.items():
        if a in p and b in p and kind != 'UNRESOLVED':
            iid[stratum, kind] += 2*p[a]*p[b]
            edit[stratum, kind] += 2*q.get((a, b), 0)
    return {s:[law[s, 'PRESERVED']/(law[s, 'PRESERVED']+law[s, 'CHANGED'])
               if law[s, 'PRESERVED']+law[s, 'CHANGED'] else None for law in (iid, edit)]
            for s in STRATA}


def project(rows, sites, stock, shares, adjacency, tags, audit, budget):
    pages, identity = defaultdict(dict), {}
    for r in rows:
        p, g, locus, w = (r[k] for k in ('page', 'group', 'locus', 'word'))
        assert identity.setdefault(p, g) == g
        if (locus, r['i']) in sites and w in stock:
            line = pages[p].setdefault(locus, defaultdict(Counter))
            line[r['role'], int(bool(r['kind']))][w] += 1
    groups, ledger = defaultdict(lambda: defaultdict(list)), []
    for p, lines in sorted(pages.items()):
        budget()
        for cell in sorted(set().union(*(set(z) for z in lines.values()))):
            x = prior.counts([z[cell] for z in lines.values() if cell in z], adjacency, tags, audit)
            for s in STRATA:
                keep, change, unclear = (x[s, k] for k in KINDS)
                if not keep+change+unclear:
                    continue
                q = shares[cell][s]
                assert q[0] is not None or not keep+change
                available = [z for z in q if z is not None]
                lo, hi = (min(available), max(available)) if available else (F(0), F(0))
                groups[identity[p]][s].append((keep, change, unclear, lo*(keep+change), hi*(keep+change)))
                ledger.append(dict(page=p, role=cell[0], kind=cell[1], stratum=list(s),
                                   counts=[keep, change, unclear],
                                   shares=[None if v is None else str(v) for v in q]))
    return dict(groups), ledger


def total(rows):
    return tuple(sum(r[i] for r in rows) for i in range(5))


def panel(rows):
    result = prior.panel(rows)
    if result:
        result['status'] = {'OPEN': 'OPEN', 'EDGE_EXCESS': 'PRESERVATION_EXCESS',
                            'INNER_EXCESS': 'PRESERVATION_DEFICIT'}[result['status']]
    return result


def summarize(groups):
    totals = {g:total([r for rows in z.values() for r in rows]) for g, z in sorted(groups.items())}
    a, b, c, _, _ = total(list(totals.values()))
    active = sum(r[0]+r[1] > 0 for r in totals.values())
    support = active >= 20 and a+b >= 200 and min(a,b) >= 25
    panels = {}
    if support:
        for omit in (None, *totals):
            panels[omit or 'FULL'] = panel([r for g, r in totals.items() if g != omit])
    diagnostics = {}
    for s in STRATA:
        values = [total(z[s]) for z in groups.values() if s in z]
        diagnostics['|'.join(s)] = dict(counts=list(total(values)[:3]), panel=panel(values))
    return dict(support=support, counts=[a,b,c], panels=panels, diagnostics=diagnostics,
                groups=active, groups_with_any_edit=len(totals))


def evaluate(raw, g, split, folds, audit, budget, checkpoint, owned):
    assert grammar.UNIT in g['rules'] and g['root'] == 'NormalWord'
    if not owned:
        assert len(g['rules']) == 32 and sum(map(len, g['rules'].values())) == 96
    structure = grammar.SpanStructure(g['rules'], g['root'], audit)
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    rows = {v:matched.whole.project(r, audit, budget) for v, r in entries.items()}
    _, lineage = aligned.alignment(entries, audit, budget, owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT', decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={}, alignment=lineage, source_policy_counts=policy)
    sites, identities = aligned_scope.match_slots(rows, lineage)
    result, ledgers = {v:{} for v in rows}, {v:[] for v in rows}
    graph_identity, features, training = {}, {}, {}
    for k in sorted({r['fold'] for rs in rows.values() for r in rs}):
        stock, adjacency, laws, receipt = prior.prior.prepare(rows, {k}, audit, budget)
        training[str(k)] = receipt
        for w in sorted(stock-features.keys()):
            budget()
            features[w] = grammar.feature(w, structure)
        edges = sorted((a,b) for a, bs in adjacency.items() for b in bs if a < b)
        tags = {edge:classify(edge, features, audit) for edge in edges}
        tag_records = [[edits.word_hash(a), edits.word_hash(b), list(s), tag, list(indices)]
                       for (a,b), (s,tag,indices) in tags.items()]
        graph_identity[str(k)] = dict(edges=len(tags), sha=sha256(encode(tag_records)).hexdigest(),
                                      counts=dict(sorted(Counter(kind for _,kind,_ in tags.values()).items())))
        for v, rs in rows.items():
            shares = {cell:law_shares(q, tags) for cell, q in laws[v].items()}
            groups, ledger = project([r for r in rs if r['fold'] == k], sites[v],
                                     stock, shares, adjacency, tags, audit, budget)
            assert not result[v].keys() & groups.keys()
            result[v].update(groups)
            ledgers[v].extend(ledger)
        checkpoint(dict(fold=k, edges=len(tags), features=len(features)))
    views = {v:summarize(z) | dict(ledger=ledgers[v]) for v,z in result.items()}
    a,b = views.values()
    assert a['counts'] == b['counts']
    assert {k:r['counts'] for k,r in a['diagnostics'].items()} == {k:r['counts'] for k,r in b['diagnostics'].items()}
    status = 'UNASSESSABLE'
    if all(v['support'] for v in views.values()):
        panels = [p for v in views.values() for p in v['panels'].values()]
        kinds = {p['status'] for p in panels}
        status = 'UNRESOLVED'
        if len(kinds) == 1 and all(p['stable'] for p in panels):
            status = {'OPEN': 'COMPONENT_MIX_OPEN', 'PRESERVATION_EXCESS': 'ROBUST_CORE_PRESERVATION_EXCESS',
                      'PRESERVATION_DEFICIT': 'ROBUST_CORE_PRESERVATION_DEFICIT'}[kinds.pop()]
    feature_ledger = [[edits.word_hash(w), r['reason'], r['spans'],
                       None if r['block'] is None else edits.word_hash(r['block'])]
                      for w,r in sorted(features.items())]
    return dict(outcome=status, decision=dict(status=status), views=views, graph_identity=graph_identity,
                training=training, feature_ledger=feature_ledger, source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'], agreed_roles=len(identities)))


def invented_grammar():
    return dict(root='NormalWord', rules={'NormalWord':[['Crust','MantleCore','Crust'],[]],
                'Crust':[['q'],[]], 'MantleCore':[['A','A']], 'A':[['a'],['b']]})


def qualify():
    g = invented_grammar()
    for audit in (False, True):
        parser = grammar.SpanStructure(g['rules'], g['root'], audit)
        features = {w:grammar.feature(w, parser) for w in ('aa','ab','qaa','qoa')}
        assert classify(('aa','qaa'), features, audit)[1] == 'PRESERVED'
        assert classify(('aa','ab'), features, audit)[1] == 'CHANGED'
        assert classify(('qaa','qoa'), features, audit)[1] == 'UNRESOLVED'
        tags = {e:classify(e, features, audit) for e in (('aa','qaa'),('aa','ab'),('qaa','qoa'))}
        p = {w:F(1,4) for w in features}
        assert law_shares(dict(p=p,q={}),tags)['LENGTH_CHANGE','EDGE'] == [F(1), None]
        z = panel([(9,1,4,F(2),F(3)),(8,2,1,F(2),F(4))])
        assert z['status'] == 'PRESERVATION_EXCESS' and z['observed'] == '17/20'
    prior.qualify()


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned, sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            def start_read(path, digest):
                journal.write(encode(dict(path=path, sha256=digest)))
                journal.flush()
                consumed.append(path)
            (path,digest),(structure,h) = sources.items()
            start_read(path,digest)
            raw = edits.read_archive(path,digest,True)
            start_read(structure,h)
            with (ROOT/structure).open('rb') as source:
                blob = source.read(1024**2+1)
            assert len(blob) <= 1024**2 and sha256(blob).hexdigest() == h
            g = json.loads(blob)
            result = evaluate(raw, g, split, folds, audit, budget, checkpoint, owned)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic()-start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',
                   dict(freeze=freeze, error_type=type(error).__name__, error=str(error),
                        consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path, 'xb') as f:
        for r, split, folds in bound.fixture():
            f.write(encode(r))
    g = out+'/invented_structure.json'
    base.write(g, invented_grammar())
    sources = {path:base.sha(path), g:base.sha(g)}
    for audit in (False, True):
        receipt = run_once(sources, split, folds, out, audit, '0'*40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    z = base.readgz(out+'/producer.json.gz')
    assert len(z['graph_identity']) == 5 and len(z['views']) == 2
    base.write(out+'/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
               checks=['retained, changed and unresolved grammar spans', 'both frozen edit operations',
                       'zero edit-law mass', 'exact component envelope', 'two-pass invented archive audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p) == h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(
        ['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest() == base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split, folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE, split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
