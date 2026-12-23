"""Certify shared repeat positions without choosing a witness alignment."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.common_repeat_alignment import shared_repeats
from tools import E1551 as reference, E1575 as common
from tools.E1580 import finalize
from tools.common_repeat_checks import qualify

base,archive,encode = common.base,common.archive,common.encode
OUT = 'results/E1582'
REG = 'data/metadata/E1582_registration.json'
PROTOCOL = 'experiments/E1582_COMMON_REPEAT_PROTOCOL.md'
OLD = 'results/E1551/producer.json.gz'
OLD_SHA = '5aadec888480b0b50401cdc2294a62cda51e18bd4de67008a0a9a15328f6a05a'
FRAMES = reference.science.FRAMES
SOURCES = {phase:FRAMES | {OLD:OLD_SHA} for phase in ('producer','auditor')}
VIEWS = base.VIEWS
CELL_LIMIT = 250_000
TOTAL_LIMIT = 15_000_000
SEED = 1582000


def read_container(path,digest):
    return json.loads(archive.read_once(path,digest,cap=32*1024**2))


def bounded_cells(paired):
    sizes = [(1+sum(map(len,common.tokens(a))))*(1+sum(map(len,common.tokens(b))))
             for a,b in paired]
    return dict(largest=max(sizes,default=0),total=sum(sizes),
                passes=max(sizes,default=0)<=CELL_LIMIT and sum(sizes)<=TOTAL_LIMIT)


def replay_counts(words,prior,record):
    for k in ('source_index','page','locus','group','fold'):
        assert prior[k]==record[k]
    assert prior['words']==len(words) and prior['opportunities']==len(words)-1
    assert prior['tail_digest']==sha256(encode(words)).hexdigest()
    expected = [i for i,w in enumerate(words) if w in words[:i]]
    assert prior['observed_repeat_events']==len(expected)
    assert [r['position'] for r in prior['targets'] if r['event']]==expected
    return expected


def group_cells(groups,old,view,audit):
    outcome = {}
    for fitted in VIEWS:
        label = fitted+'__'+view
        g0 = old['cells'][label]['groups']
        assert g0.keys()==groups.keys()
        entries = {}
        for group,row in groups.items():
            frozen = g0[group]
            assert frozen['opportunities']==row['opportunities'] and frozen['observed_repeat_events']==row['ordinary']
            upper = Fraction.from_float(frozen['upper_expected']['six'])
            gap = 1000*(row['guaranteed']-upper)/row['opportunities']
            entries[group] = dict(gap_lower=reference.science.float_lower(gap),gap_bound_fraction=str(gap),
                                  six_upper=str(upper),ordinary=row['ordinary'],guaranteed=row['guaranteed'],
                                  possible=row['possible'],opportunities=row['opportunities'])
        outcome[label] = dict(groups=entries,bootstrap=reference.science.exact_bootstrap(entries,SEED,audit))
    return outcome


def rates(groups):
    return {k:str(sum((Fraction(1000*r[k],r['opportunities']) for r in groups.values()),Fraction(0))/len(groups))
            for k in ('ordinary','guaranteed','possible')}


def analyze(frames,old,audit,budget,checkpoint,owned=False):
    data,alignment = reference.match(frames,audit)
    assert old['outcome']=='MATCHED_REFIT_FOUR_CELL_ROBUST_OBSTRUCTION' and old['alignment']==alignment
    pairs = list(zip(*(data[v] for v in VIEWS),strict=True))
    sizes = bounded_cells(pairs)
    checkpoint(dict(stage='SUPPORT',support=alignment['summary'],alignment_cells=sizes))
    if not sizes['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT_CELLS',alignment=alignment,alignment_cells=sizes)
    index = {name:{r['source_index']:r for r in cell['rows']} for name,cell in old['cells'].items()}
    assert set(index)=={a+'__'+b for a in VIEWS for b in VIEWS}
    assert all(len(index[name])==len(old['cells'][name]['rows'])==len(pairs) for name in index)
    groups = {v:{} for v in VIEWS}
    rows = []
    for a,b in pairs:
        budget()
        words = [common.tokens(r) for r in (a,b)]
        distance,total,one,two = shared_repeats(*words,audit)
        record = dict(page=a['page'],locus=a['locus'],group=a['group'],fold=a['fold'],
                      distance=distance,minimum_paths=str(total),views={})
        for v,r,ws,events in zip(VIEWS,(a,b),words,(one,two),strict=True):
            for fitted in VIEWS:
                expected = replay_counts(ws,index[fitted+'__'+v][r['source_index']],r)
                assert expected==[i for i,_,_ in events]
            g = groups[v].setdefault(r['group'],dict(ordinary=0,guaranteed=0,possible=0,opportunities=0))
            g['ordinary'] += len(events)
            g['guaranteed'] += sum(count==total for _,count,_ in events)
            g['possible'] += sum(count>0 for _,count,_ in events)
            g['opportunities'] += len(ws)-1
            record['views'][v] = dict(source_index=r['source_index'],opportunities=len(ws)-1,
                tail_digest=sha256(encode(ws)).hexdigest(),repeat_targets=[dict(index=i,shared_paths=str(count),
                possible_target_partners=partners) for i,count,partners in events])
        rows.append(record)
    views = {v:dict(groups=gs,rates_exact=rates(gs),totals={k:sum(r[k] for r in gs.values())
                 for k in ('ordinary','guaranteed','possible','opportunities')}) for v,gs in groups.items()}
    if not owned:
        assert [(x['totals']['ordinary'],x['totals']['opportunities']) for x in views.values()]==[(174,4289),(181,4344)]
    cells = {k:x for v,gs in groups.items() for k,x in group_cells(gs,old,v,audit).items()}
    means = all(Fraction(x['bootstrap']['summary']['mean_bound_fraction'])>2 for x in cells.values())
    robust = all(Fraction(x['bootstrap']['summary']['low_bound_fraction'])>2 for x in cells.values())
    outcome = ('COMMON_POSITION_REPEAT_OBSTRUCTION' if robust else 'COMMON_POSITION_COHORT_OBSTRUCTION'
               if means else 'COMMON_POSITION_OBSTRUCTION_UNRESOLVED')
    return dict(outcome=outcome,views=views,cells=cells,rows=rows,alignment=alignment,alignment_cells=sizes)


def evaluate(read,audit,budget,checkpoint):
    split = base.load('data/metadata/folio_split.json')
    folds = base.load('data/metadata/E005_development_folds.json')['folds']
    frames = {v:common.source_rows(read(f'results/E1165/v1/{v}/frame.json.gz'),split,folds) for v in VIEWS}
    assert [(len(rows),sum(r['K']-1 for r in rows),len({r['group'] for r in rows})) for rows in frames.values()]==[
        (682,5000,43),(1575,12676,45)]
    old = read(OLD)
    result = analyze(frames,old,audit,budget,checkpoint)
    assert result['alignment']['summary']['shared_loci']==679 and result['alignment']['summary']['groups']==43
    return result


def fixture():
    forms = (('a','a','a'),('a','a','a','a'))
    frames = {v:[dict(source_index=i,page='f8r',locus='f8r.1',group='f8',fold=0,
                      line='o '+' '.join(words),K=len(words)+1,glyphs=1+sum(map(len,words))) ]
              for i,(v,words) in enumerate(zip(VIEWS,forms,strict=True))}
    data,alignment = reference.match(frames,False)
    cells = {}
    for fitted in VIEWS:
        for view in VIEWS:
            r = data[view][0]
            words = common.tokens(r)
            count = len(words)-1
            record = {k:r[k] for k in ('source_index','page','locus','group','fold')} | dict(
                words=len(words),opportunities=count,tail_digest=sha256(encode(words)).hexdigest(),
                observed_repeat_events=count,targets=[dict(position=i,event=1) for i in range(1,len(words))])
            cells[fitted+'__'+view] = dict(rows=[record],groups={'f8':dict(opportunities=count,
                observed_repeat_events=count,upper_expected={'six':.1})})
    return frames,dict(outcome='MATCHED_REFIT_FOUR_CELL_ROBUST_OBSTRUCTION',cells=cells,alignment=alignment)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1582.py')))
    start = time.monotonic()
    try:
        checks = qualify()
        frames,old = fixture()
        source = folder+'/reference.json.gz'
        base.write(source,old,True)
        digest = base.sha(source)
        frame_paths = {v:folder+'/'+v+'.json.gz' for v in VIEWS}
        for v,p in frame_paths.items():
            base.write(p,frames[v],True)
        try:
            read_container(source,'0'*64)
        except AssertionError:
            pass
        else:
            raise AssertionError('Wrong compressed archive digest accepted')
        malformed = folder+'/owned_wrong_framing.json.gz'
        (ROOT/malformed).write_bytes(gzip.compress(b'{"record":1}\n{"record":2}\n',mtime=0))
        try:
            read_container(malformed,base.sha(malformed))
        except json.JSONDecodeError:
            pass
        else:
            raise AssertionError('Multi-document JSON Lines accepted')
        for audit in (False,True):
            decoded = read_container(source,digest)
            assert decoded==old
            split,folds = {'f8':dict(split='train',pages=['f8r'])},{'f8':0}
            prepared = {v:common.source_rows(read_container(p,base.sha(p)),split,folds)
                        for v,p in frame_paths.items()}
            result = analyze(prepared,decoded,audit,lambda:None,lambda row:None,True)
            assert result['views'][VIEWS[0]]['totals']['guaranteed']==2
            assert result['views'][VIEWS[1]]['totals']['guaranteed']==0
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
            decoded['cells'][VIEWS[0]+'__'+VIEWS[0]]['rows'][0]['tail_digest'] = '0'*64
            try:
                analyze(prepared,decoded,audit,lambda:None,lambda row:None,True)
            except AssertionError:
                pass
            else:
                raise AssertionError('Mismatched archived tail accepted')
        checks.update(seconds=time.monotonic()-start,actual_gzip_digest_decoder_checked=True,
                      wrong_framing_refused=True,archive_join_corruption_refused=True,
                      saved_candidate_finalizers=True,maximum_owned_delta=receipt['maximum_audit_delta'])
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
    for p in (REG, PROTOCOL, 'tools/E1582.py', 'src/statistics/common_repeat_alignment.py'):
        assert sha256(subprocess.check_output(['git', 'show', f'{freeze}:{p}'], cwd=ROOT)).hexdigest() == base.sha(p)
    allowed = SOURCES[phase]
    with (ROOT/OUT/f'{phase}_started.json').open('x', encoding='utf8') as file:
        file.write(encode(dict(freeze_commit=freeze, sources=allowed, role='TRAIN_ONLY')).decode())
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
                journal.write(encode(dict(path=path, sha256=allowed[path], role='TRAIN_OR_FROZEN_RULES')).decode())
                journal.flush()
                return read_container(path,allowed[path])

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
