"""Quantify repeat changes under explicitly documented abbreviation."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from math import comb
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import abbreviation_repeats as model
from tools import E1265 as historical, E1575 as common
from tools.E1580 import finalize
from tools.abbreviation_repeat_checks import qualify

base,archive,encode = common.base,common.archive,common.encode
OUT = 'results/E1581'
REG = 'data/metadata/E1581_registration.json'
PROTOCOL = 'experiments/E1581_HISTORICAL_REPEAT_PROTOCOL.md'
SOURCES = {phase:historical.SOURCES for phase in ('producer','auditor')}
MARGIN = .5
SEED = 1581000
N_DRAWS = 199


def summarize(groups,values,audit):
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    sample = [dict(group=g,glyphs=r['pairs'],gain_bits=1000*float(values[g]))
              for g,r in sorted(groups.items()) if r['pairs']]
    result = bootstrap(sample,SEED)
    means = [r['gain_bits']/r['glyphs'] for r in sample]
    result['summary'].update(negative_groups=sum(x < -1e-10 for x in means),
                             zero_groups=sum(abs(x)<=1e-10 for x in means))
    return result


def effect(summary):
    if summary['mean']>MARGIN and summary['low']>0:
        return 'INCREASE'
    if summary['mean']< -MARGIN and summary['high']<0:
        return 'DECREASE'
    if -MARGIN<=summary['low'] and summary['high']<=MARGIN:
        return 'WITHIN_MARGIN'
    return 'UNRESOLVED'


def equal_group_rate(counts,groups):
    values = [Fraction(1000*counts[g],r['pairs']) for g,r in groups.items() if r['pairs']]
    return sum(values,Fraction(0))/len(values)


def analyze(rows,history,audit,budget,checkpoint,draws=N_DRAWS,min_variable=100,min_pages=15):
    frame = model.Frame(rows)
    groups = {}
    ledger = []
    for row,(start,end) in zip(rows,frame.run_ranges,strict=True):
        budget()
        fac,dipl = (row['forms'][form] for form in historical.FORMS)
        stable,merges,splits,neither = model.pair_counts(fac,dipl,audit)
        n = comb(len(fac),2)
        assert n==stable+merges+splits+neither
        expected_stable,expected_merges,variable = model.run_reference(frame.keys[start:end],frame,audit)
        g = groups.setdefault(row['page'],dict(pairs=0,stable=0,merges=0,splits=0,neither=0,
                                               expected_stable=Fraction(0),expected_merges=Fraction(0),variable=0))
        for k,v in (('pairs',n),('stable',stable),('merges',merges),('splits',splits),('neither',neither),
                    ('expected_stable',expected_stable),('expected_merges',expected_merges),('variable',variable)):
            g[k] += v
        ledger.append({k:row[k] for k in ('run','page','line')} | dict(occurrences=len(fac),
            ids_digest=sha256(encode(row['ids'])).hexdigest(),counts=[stable,merges,splits,neither],
            expected=[str(expected_stable),str(expected_merges)],variable=variable))
    n_variable = sum(r['variable'] for r in groups.values())
    variable_pages = sum(bool(r['variable']) for r in groups.values())
    passes = n_variable>=min_variable and variable_pages>=min_pages
    support = dict(runs=len(rows),words=len(frame.written),pages=len(groups),pairs=sum(r['pairs'] for r in groups.values()),
                   pairs_variable=n_variable,pages_variable=variable_pages,movable_cells=len(frame.movable),
                   passes=passes)
    checkpoint(dict(stage='SUPPORT',**support))
    totals = {k:sum(r[k] for r in groups.values()) for k in ('stable','merges','splits','neither')}
    net = summarize(groups,{g:r['merges']-r['splits'] for g,r in groups.items()},audit)
    net.update(decision=effect(net['summary']))
    placement = None
    outcome = 'HISTORICAL_REPEAT_ACCOUNTING_ONLY'
    if passes:
        observed = {g:r['stable']+r['merges'] for g,r in groups.items()}
        point = equal_group_rate(observed,groups)
        delta = {g:observed[g]-r['expected_stable']-r['expected_merges'] for g,r in groups.items()}
        placement = summarize(groups,delta,audit)
        references = []
        for i in range(draws):
            budget()
            assignment = model.draw(frame,SEED+i,audit)
            assert len(assignment)==len(frame.written)
            assert all(frame.keys[i]==frame.keys[j] for i,j in enumerate(assignment))
            per_page = Counter()
            for g,(a,b) in zip(frame.groups,frame.run_ranges,strict=True):
                per_page[g] += model.surface_count(frame.written[j] for j in assignment[a:b])
            value = equal_group_rate(per_page,groups)
            digest = sha256(encode(assignment)).hexdigest()
            references.append(dict(seed=SEED+i,hash=digest,exact_rate=str(value),page_counts=dict(per_page)))
            checkpoint(dict(stage='SHUFFLE',draw=i,hash=digest,exact_rate=str(value)))
        rates = [Fraction(r['exact_rate']) for r in references]
        rank = dict(at_least=sum(x>=point for x in rates),at_most=sum(x<=point for x in rates))
        decision = effect(placement['summary'])
        if (decision=='INCREASE' and rank['at_least']) or (decision=='DECREASE' and rank['at_most']):
            decision = 'UNRESOLVED'
        placement.update(decision=decision,observed_exact_rate=str(point),rank=rank,references=references,
                         min_exact_rate=str(min(rates)),max_exact_rate=str(max(rates)))
        outcome = 'HISTORICAL_REPEAT_AND_PLACEMENT_ASSESSED'
    page_rows = {g:{k:str(v) if isinstance(v,Fraction) else v for k,v in r.items()} for g,r in groups.items()}
    return dict(outcome=outcome,support=support,source_history=history,totals=totals,
                run_counts=ledger,pages=page_rows,representation=net,placement=placement)


def evaluate(read,audit,budget,checkpoint):
    inputs = [BytesIO(read(p)) for p in (historical.historical.SOURCE,historical.RUNS)]
    rows,history = historical.paired_runs(*inputs,audit,budget,True)
    return analyze(rows,history,audit,budget,checkpoint)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1581.py')))
    start = time.monotonic()
    try:
        checks = qualify()
        alignment,runs = [],[]
        for i,(fac,dipl) in enumerate((('axxd','abbd'),('eyyf','ebbf'),('axyf','abcf'))):
            page,line = 'owned',str(i)
            ids = []
            for written,expanded in zip(fac,dipl,strict=True):
                rid = str(len(alignment))
                ids.append(rid)
                marked = written!=expanded
                alignment.append(dict(record_id=rid,byte_start=len(alignment)*3,page_event_path=page,
                    line_event_path=line,status='accepted',facs=written,dipl=expanded,
                    **{'class':'marked_changed' if marked else 'unchanged'},
                    outside_chunks=['',''] if marked else [written],
                    spans=[dict(facs=dict(text=written),dipl=dict(text=expanded))] if marked else []))
            runs.append(dict(run_id='run'+str(i),record_ids=ids,page_event_path=page,line_event_path=line))
        for audit in (False,True):
            rows,history = historical.paired_runs(map(encode,alignment),map(encode,runs),audit,lambda:None,False)
            refused = analyze(rows,history,audit,lambda:None,lambda row:None,draws=3)
            assert not refused['support']['passes'] and refused['placement'] is None
            result = analyze(rows,history,audit,lambda:None,lambda row:None,draws=3,min_variable=1,min_pages=1)
            assert result['support']['passes'] and len(result['placement']['references'])==3
            assert result['totals']['stable']==2 and result['support']['pairs']==18
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        checks.update(seconds=time.monotonic()-start,actual_intake_analysis_and_finalizers=True,
                      owned_refusal_and_admission=True,maximum_owned_delta=receipt['maximum_audit_delta'])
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
    for p in (REG, PROTOCOL, 'tools/E1581.py', 'src/statistics/abbreviation_repeats.py'):
        assert sha256(subprocess.check_output(['git', 'show', f'{freeze}:{p}'], cwd=ROOT)).hexdigest() == base.sha(p)
    allowed = SOURCES[phase]
    with (ROOT/OUT/f'{phase}_started.json').open('x', encoding='utf8') as file:
        file.write(encode(dict(freeze_commit=freeze, sources=allowed, role='DERIVED_HISTORICAL_ONLY')).decode())
    start = time.monotonic()
    peak, consumed = 0, []

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 300, 'TIME_CAP'
        peak = max(peak, common.working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x', encoding='utf8') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('x', encoding='utf8') as progress:
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                consumed.append(path)
                journal.write(encode(dict(path=path, sha256=allowed[path], role='DERIVED_HISTORICAL_ONLY')).decode())
                journal.flush()
                if path.endswith('.gz'):
                    raw = archive.read_once(path, allowed[path], cap=192*1024**2)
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
        print(json.dumps(finalize(result, audit, freeze, OUT, consumed,
                                                    time.monotonic()-start, peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, error=str(error),
                                                              consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()
