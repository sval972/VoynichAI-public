"""Learn segmentation switching weights from genuinely excluded inner groups."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1911 as prior

switching,free,markers = prior.switching,prior.free,prior.markers
base,page,encode = prior.base,prior.page,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1912'
REG = 'data/metadata/E1912_registration.json'
PROTOCOL = 'experiments/E1912_NESTED_SEGMENTATION_SHARING_PROTOCOL.md'
CODE = 'tools/E1912.py'
MODES,COMPONENTS = prior.MODES,prior.COMPONENTS


def split_roles(entries):
    partitions = defaultdict(dict)
    ownership = {}
    for locus,row in entries.items():
        group,fold = row['group'],row['fold']
        assert ownership.setdefault(group,fold)==fold
        partitions[fold][locus] = row
    return partitions


def training_geometry(entries):
    grouped = defaultdict(list)
    for l,r in entries.items():
        grouped[r['group']].append(l)
    chosen = [(g,l) for g,s in sorted(grouped.items()) for l in
              sorted(s,key=lambda l:(sha256(encode(['E1911',l])).digest(),l))[:3]]
    return dict(groups=len(grouped),lines=len(chosen),identity_sha=sha256(encode(chosen)).hexdigest())


def nested_weights(entries,flat,audit,budget,checkpoint):
    partitions = {name:split_roles(src) for name,src in entries.items()}
    folds = sorted(next(iter(partitions.values())))
    assert len(folds)==5 and all(set(folds)==set(z) for z in partitions.values())
    samples = {h:{name:{} for name in entries} for h in folds}
    traces = []
    for a,b in combinations(folds,2):
        for name,src in entries.items():
            by_fold = partitions[name]
            fit = [r for r in src.values() if r['fold'] not in (a,b)]
            fit_groups = {r['group'] for r in fit}
            law = free.PosteriorLaw(fit,[r for r in flat[name] if r['fold'] not in (a,b)],audit)
            targets = {}
            for outer,inner in ((a,b),(b,a)):
                target = by_fold[inner]
                outer_groups = {r['group'] for r in by_fold[outer].values()}
                scored,info = prior.training_scores(target,law,audit,budget)
                assert set(scored).isdisjoint(fit_groups|outer_groups) and fit_groups.isdisjoint(outer_groups)
                assert info==training_geometry(target)
                assert set(scored).isdisjoint(samples[outer][name])
                samples[outer][name].update(scored)
                targets[str(outer)] = dict(inner=inner,**info)
            law.log_symbol.cache_clear()
            del law
            gc.collect()
            record = dict(view=name,excluded_folds=[a,b],fitting_groups=len(fit_groups),fitting_lines=len(fit),targets=targets)
            traces.append(record)
            checkpoint(dict(stage='INNER_PREDICTIONS',**record))
    result = {}
    for h in folds:
        info = {}
        for name,src in entries.items():
            eligible = {l:r for l,r in src.items() if r['fold']!=h}
            roster = training_geometry(eligible)
            scored = samples[h][name]
            assert set(scored)=={r['group'] for r in eligible.values()}
            assert sum(map(len,scored.values()))==roster['lines']
            info[name] = roster
        result[str(h)] = dict(before_probability=prior.fit_weight(samples[h]),sources=info)
        checkpoint(dict(stage='NESTED_WEIGHT',fold=h,**result[str(h)]))
    return result,traces


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    flat = {name:markers.spelling.project(src,audit,budget) for name,src in entries.items()}
    weights,inner = nested_weights(entries,flat,audit,budget,checkpoint)
    views = {}
    for name,src in entries.items():
        ledger,fits = {},{}
        for held in sorted({r['fold'] for r in src.values()}):
            fit,law = prior.fold_member(src,flat[name],held,audit)
            weight = weights[str(held)]['before_probability']
            stock = {w for r in fit.values() for w in r['tokens']}
            query = defaultdict(list)
            for r in src.values():
                if r['fold']==held:
                    query[r['group']].append(r['tokens'])
            assert set(query).isdisjoint({r['group'] for r in fit.values()}) and set(query).isdisjoint(ledger)
            for g in sorted(query):
                r = switching.score_group(query[g],law,stock,audit,budget)
                ledger[g] = r | dict(before_probability=weight,score=prior.group_log(r['complete_scores'],weight))
            info = dict(fit_lines=len(fit),query_lines=sum(map(len,query.values())),
                        groups=len(query),edge_opportunities=law.edge_opportunities)
            fits[str(held)] = info
            law.log_symbol.cache_clear()
            del law
            gc.collect()
            checkpoint(dict(view=name,fold=held,**info))
        lines = sum(z['moments']['OBSERVED']['lines'] for z in ledger.values())
        pair_groups = sum(z['moments']['OBSERVED']['line_pairs']>0 for z in ledger.values())
        support = lines>=200 and pair_groups>=25 and all(f['edge_opportunities']>=500 for f in fits.values())
        geometry = [(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in src.items()]
        views[name] = dict(ledger=ledger,fits=fits,lines=lines,groups=len(ledger),recurrence_groups=pair_groups,
            support=support,geometry=sha256(encode(geometry)).hexdigest(),
            scores={m:fsum(r['score'][m] for r in ledger.values())/len(ledger) for m in (*MODES,*COMPONENTS)})
    eligible = all(v['support'] for v in views.values()) and all(
        t['groups']>=25 for w in weights.values() for t in w['sources'].values())
    forecast,calibration = prior.study_scores(views,eligible,audit)
    winners = [mode for mode in MODES if all(all(e['passes'] for e in v[mode].values()) for v in forecast.values())]
    calibrated = [mode for mode in MODES if all(all(e['within'] for e in v[mode].values()) for v in calibration.values())]
    assert len(winners)<=1
    status = 'UNASSESSABLE' if not eligible else 'OPEN'
    if winners:
        status = winners[0]+('_JOINT' if winners[0] in calibrated else '_SCORE_ONLY')
    return dict(outcome='NESTED_SEGMENTATION_SHARING_'+status,views=views,forecast=forecast,
        calibration=calibration,weights=weights,inner=inner,winners=winners,calibrated=calibrated,
        source_policy_counts=policy)


def qualify():
    prior.qualify()
    lines = {str(i):dict(group=str(i//4),fold=i//4,tokens=['a','b','c']) for i in range(20)}
    roles = split_roles(lines)
    assert list(map(len,roles.values()))==[4]*5
    assert training_geometry(lines)['lines']==15
    for a,b in combinations(roles,2):
        given = {l:r for l,r in lines.items() if r['fold'] not in (a,b)}
        assert not (given.keys()&roles[a].keys() or given.keys()&roles[b].keys())
        assert len(given)==12
    forced = {'a':dict(group='single',fold=0),'b':dict(group='single',fold=1)}
    try:
        split_roles(forced)
    except AssertionError:
        pass
    else:
        raise AssertionError('accepted a physical group in both folds')


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in markers.fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert len(result['inner'])==20 and len(result['weights'])==5 and all(v['support'] for v in result['views'].values())
        assert all(w['sources']['ZL_EVA']['groups']>=25 and w['sources']['IT_EVA']['groups']>=25
                   for w in result['weights'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['paired-fold routing and group collision refusal','unchanged three-line sample',
                'independent normalizers and optimizer','both full-size invented phases']))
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
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
