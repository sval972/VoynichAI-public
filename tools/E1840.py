"""Test suffix-transfer capacity of observed same-page nonfinal donors."""
from collections import defaultdict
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
from tools import E1839 as earlier

base, page, edits, aligned, encode = earlier.base, earlier.page, earlier.edits, earlier.aligned, earlier.encode
matched, SOURCE = earlier.matched, earlier.SOURCE
OUT = 'results/E1840'
REG = 'data/metadata/E1840_registration.json'
PROTOCOL = 'experiments/E1840_LOCAL_SUFFIX_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1840.py'


def compatibility(query, donor, audit):
    """Return 0 for incompatible, 1 for unchanged and 2 for changed."""
    needed = max(2, len(query)-2, len(donor)-2)
    if audit:
        eligible = any(query[:cut] == donor[:cut] and cut >= 2
                       and max(len(query)-cut, len(donor)-cut) <= 2
                       for cut in range(2, min(len(query), len(donor))+1))
    else:
        eligible = min(len(query), len(donor)) >= needed and query[:needed] == donor[:needed]
    return 1+int(query != donor) if eligible else 0


def location(current, donor, spans):
    if current == donor:
        return 0
    left, right = spans[current], spans[donor]
    if right[1] < left[0]:
        return -1
    if left[1] < right[0]:
        return 1
    return None


def per_target(query, ranked, lines, spans, locus, audit):
    ci = ranked[locus]
    same, earlier = set(), set()
    counts = defaultdict(lambda: [[0]*3, [0]*3])
    for other, donors in lines.items():
        where = location(locus, other, spans)
        if where is None:
            continue
        for donor, widths, role in donors:
            if len(donor) < 2 or abs(len(query)-len(donor)) > 2:
                continue
            state = compatibility(query, donor, audit)
            if where == 0:
                same.add(state)
                continue
            if where == -1:
                earlier.add(state)
            key = abs(ci-ranked[other]), widths, role
            counts[key][int(where == 1)][state] += 1
    strata = [dict(distance=d, widths=w, role=r, states=z)
              for (d,w,r), z in sorted(counts.items()) if all(map(sum,z))]
    return dict(same=sorted(same-{0}), earlier=sorted(earlier-{0}), strata=strata)


def summarize(ledger, seed, audit):
    cap, direction = {}, {}
    sum_matched, sum_weights, sum_changes = 0, 0, [0,0]
    exact = {}
    capacities = defaultdict(int)
    for group, rows in sorted(ledger.items()):
        n = len(rows)
        weight = 0
        delta, exact_delta = F(0), F(0)
        for row in rows:
            same, prior = row['same'], row['earlier']
            union = {*same,*prior}
            for key, z in (('same', same), ('earlier', prior), ('union', union)):
                capacities[key] += int(bool(z))
                capacities[key+'_unchanged'] += int(1 in z)
                capacities[key+'_changed'] += int(2 in z)
            sum_matched += int(bool(row['strata']))
            for cell in row['strata']:
                b, a = cell['states']
                nb, na = sum(b), sum(a)
                w = min(nb, na)
                weight += w
                sum_changes[0] += b[2]
                sum_changes[1] += a[2]
                if audit:
                    delta += w*F(b[2]*na-a[2]*nb, nb*na)
                    exact_delta += w*F(b[1]*na-a[1]*nb, nb*na)
                else:
                    delta += w*(F(b[2], nb)-F(a[2], na))
                    exact_delta += w*(F(b[1], nb)-F(a[1], na))
        cap[group] = F(sum(bool(r['same'] or r['earlier']) for r in rows), n)
        if weight:
            sum_weights += weight
            direction[group], exact[group] = delta/weight, exact_delta/weight
    n = sum(map(len, ledger.values()))
    capacity = dict(groups=len(cap), targets=n, counts=dict(capacities), below_half=False)
    if len(cap) >= 2:
        occurrence = capacities['union']/n
        stats = earlier.statistics(cap, seed, audit)
        capacity.update(stats, occurrence=occurrence,
                        below_half=max(occurrence, stats['mean'], *stats['deletion'], *stats['range']) < .5)
    support = len(direction) >= 15 and sum_weights >= 300 and sum_matched >= 50 and min(sum_changes) >= 15
    result = dict(groups=len(direction), targets=sum_matched, opportunities_per_arm=sum_weights,
                  changes_earlier_later=sum_changes, support=support, status='UNASSESSABLE')
    if len(direction) >= 2:
        stats = earlier.statistics(direction, seed+1, audit)
        status = 'UNASSESSABLE'
        if support:
            status = 'OPEN'
            if min(stats['mean'], *stats['deletion']) > .02 and stats['range'][0] > 0:
                status = 'EARLIER'
            elif max(stats['mean'], *stats['deletion']) < -.02 and stats['range'][1] < 0:
                status = 'LATER'
        result.update(stats, status=status, exact_difference=float(sum(exact.values())/len(exact)))
    return dict(capacity=capacity, direction=result, ledger=ledger)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    witnesses, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for wi, (witness, entries) in enumerate(witnesses.items()):
        rows = earlier.earlier.observations(matched.whole.project(entries, audit, budget), entries)
        pages = defaultdict(list)
        sites = defaultdict(list)
        spans = {}
        word_folds = defaultdict(set)
        for locus, z in entries.items():
            spans[locus] = tuple(z['role'][k] for k in ('source_line_start','source_line_end'))
            pages[z['page']].append(locus)
            for w in z['tokens']:
                word_folds[w].add(z['fold'])
        for r in rows:
            sites[r['locus']].append(r)
        for ui, mode in enumerate(('EVA','STA1')):
            def units(r):
                return tuple(r['word'] if ui == 0 else entries[r['locus']]['units'][r['index']])
            ledger = defaultdict(list)
            for p, loci in sorted(pages.items()):
                budget()
                order = sorted(loci, key=lambda l: spans[l])
                assert len(set(spans[l] for l in order)) == len(order)
                ranks = {l:i for i,l in enumerate(order)}
                donors = {l:[(units(r), r['shape'][:2], r['role']) for r in sites[l] if r['role'] != 2]
                          for l in order}
                novel = [r for l in order for r in sites[l] if r['role'] == 2 and word_folds[r['word']] == {r['fold']}]
                for r in novel:
                    result = per_target(units(r), ranks, donors, spans, r['locus'], audit)
                    ledger[r['group']].append(dict(locus=r['locus'], index=r['index'], **result))
                checkpoint(dict(witness=witness, mode=mode, page=p, lines=len(order), novel_finals=len(novel)))
            views[witness+'_'+mode] = summarize(ledger, 1840000+4*wi+2*ui, audit)
    assert len(views) == 4
    status = {z['direction']['status'] for z in views.values()}
    direction = 'OPEN'
    if status in ({'EARLIER'}, {'LATER'}):
        direction = next(iter(status))
    elif 'UNASSESSABLE' in status:
        direction = 'UNASSESSABLE'
    small = all(z['capacity']['below_half'] for z in views.values())
    outcome = 'LOCAL_MAJORITY_EXCLUDED' if small else 'LOCAL_MAJORITY_OPEN'
    return dict(outcome=outcome, decision=dict(status=outcome, direction=direction),
                views=views, source_policy_counts=policy)


def qualify():
    for audit in (False, True):
        for a,b,want in (('dalo','dal',2), ('dalo','daloe',2), ('dalo','dalo',1),
                         ('dalo','doll',0), ('dalo','d',0), ('dalo','daloeee',0)):
            assert compatibility(a,b,audit) == want
        ranks = dict(e=0,q=1,l=2)
        spans = dict(e=(1,3),q=(4,4),l=(5,6))
        lines = dict(e=[('dalo',(4,4),1)], q=[('dall',(4,4),0)], l=[('doll',(4,4),1)])
        z = per_target('dalo',ranks,lines,spans,'q',audit)
        assert z['same'] == [2] and z['earlier'] == [1]
        assert z['strata'][0]['states'] == [[0,1,0],[1,0,0]]
        assert location('q','e',spans | dict(e=(1,4))) is None
        for order in (1,-1):
            states = [[3,0,5],[8,0,1]][::order]
            rows = [dict(same=[],earlier=[2],strata=[dict(states=states)]) for _ in range(5)]
            q = summarize({str(i):rows for i in range(20)},1840000,audit)
            assert q['direction']['opportunities_per_arm'] == 800
            assert q['direction']['status'] == ('EARLIER' if order == 1 else 'LATER')
            assert q['capacity']['occurrence'] == 1


fixture = earlier.fixture



def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==4 and all(p['capacity']['groups'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['enumerated suffix compatibility and exact copies','earlier and later span order','matched stratum orientation','both full invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
