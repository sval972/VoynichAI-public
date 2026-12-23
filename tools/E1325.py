"""Compare complementary frozen detailed-context row placements on TRAIN."""

from collections import defaultdict
import json
from math import fsum, log
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1324 as frozen

original, role = frozen.original, frozen.role
base, archive, frames = role.base, role.archive, role.frames
FULL, ROLE = role.FULL, role.ROLE
ONSET, CONT = 'DETAILED_ONSET', 'DETAILED_CONTINUATION'
REG = 'data/metadata/E1325_registration.json'
OUT = 'results/E1325'
CONTRASTS = {
    'onset_minus_continuation': {ONSET:1, CONT:-1},
    'full_minus_role': {FULL:1, ROLE:-1},
    'onset_minus_role': {ONSET:1, ROLE:-1},
    'continuation_minus_role': {CONT:1, ROLE:-1},
    'full_minus_onset': {FULL:1, ONSET:-1},
    'full_minus_continuation': {FULL:1, CONT:-1},
    'interaction': {FULL:1, ROLE:1, ONSET:-1, CONT:-1},
}


class HybridRows:
    def __init__(self, onset, continuation):
        self.onset = onset
        self.continuation = continuation
        self.glyphs = onset.glyphs
        assert self.glyphs == continuation.glyphs
        self.first = onset.first

    def row(self, context):
        if context == (role.START, role.START):
            return self.first
        if role.role(context) == 'POST_SPACE':
            return self.onset.row(context)
        return self.continuation.row(context)


def check_placement(hybrid, onset, continuation):
    assert hybrid.first == onset.first == hybrid.row((role.START,role.START))
    for b in hybrid.glyphs:
        assert hybrid.row((b,' ')) == onset.row((b,' '))
        for a in (role.START, ' ', *hybrid.glyphs):
            assert hybrid.row((a,b)) == continuation.row((a,b))


def prepare(fold, saved, audit, deadline):
    assert fold['newfit'] is False and fold['prior_A'] == fold['kernels']['prior_A']
    models = {m:{} for m in (FULL, ROLE, ONSET, CONT)}
    snapshot = fold['global_snapshot']
    for c in original.CLASSES:
        profile = fold['profiles'][c]
        endpoint = fold['kernels']['models'][FULL][c]
        models[FULL][c] = original.previous.engine(profile, endpoint, audit)
        full = models[FULL][c][0]
        broad = role.RoleRows(role.LineOracle(snapshot) if audit else role.FrozenRows(snapshot), saved[c])
        if audit:
            role.audit_fit(snapshot, profile, broad, saved[c])
        onset = HybridRows(full,broad)
        continuation = HybridRows(broad,full)
        if audit:
            check_placement(onset,full,broad)
            check_placement(continuation,broad,full)
        for model,law in ((ROLE,broad),(ONSET,onset),(CONT,continuation)):
            if audit:
                engine, kernel = role.audit_engine(law, deadline)
            else:
                engine = role.sampler(law)
                kernel = role.spelling.kernel(engine)
            models[model][c] = law, engine, kernel
    return models


def group_logs(scores, prior, audit):
    logs = {}
    for m,values in scores.items():
        full, shape = (original.train.mixture([r[i] for r in values], prior, audit) for i in (0,1))
        assert full <= shape+1e-8
        logs[m] = dict(spelling=full, lengths=shape, conditional=full-shape)
    gains = {k:{event:fsum(w*logs[m][event] for m,w in terms.items())/log(2)
                for event in ('spelling','lengths','conditional')}
             for k,terms in CONTRASTS.items()}
    return logs, gains


def assemble(lines, engines, priors, audit, budget):
    groups = defaultdict(list)
    for line in lines:
        groups[line['group']].append(line)
    output = []
    for group, records in sorted(groups.items()):
        fold = records[0]['fold']
        assert all(r['fold']==fold for r in records)
        scores, glyphs = defaultdict(list), 0
        for record in sorted(records,key=lambda r:r['source_index']):
            budget()
            row = role.spelling.project(record['line'])
            assert row['K'] == record['K']
            glyphs += row['observed_glyphs']
            for model, classes in engines[fold].items():
                _, spell, lengths = original.previous.score_line(row, classes, audit)
                scores[model].append((spell,lengths))
        logs, gains = group_logs(scores, priors[fold], audit)
        output.append(dict(group=group, fold=fold, lines=len(records), glyphs=glyphs, logs=logs, contrasts=gains))
    return output


def decide(summaries):
    primary = [s['onset_minus_continuation']['conditional'] for s in summaries.values()]
    assert len(primary)==2
    if all(r['mean']>.005 and r['low']>0 for r in primary):
        return 'DETAILED_ONSET_ADVANTAGE'
    if all(r['mean']<-.005 and r['high']<0 for r in primary):
        return 'DETAILED_CONTINUATION_ADVANTAGE'
    if all(r['low']>=-.005 and r['high']<=.005 for r in primary):
        return 'WITHIN_ONSET_CONTINUATION_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, phase, split, folds, fitting, reference, deadline, budget):
    bundle = read(original.BUNDLE)
    saved = read(frozen.role_path(phase))
    assert bundle['parameter_only'] is True and bundle['protected_source_reads']==0
    assert saved['outcome']=='UNRESOLVED'
    summaries, views = {}, {}
    for i,view in enumerate(base.VIEWS):
        lines = read(role.FRAME[view])
        support = frames.validate_frame(lines, split, folds, base.ALPHABET)
        assert (support['lines'],support['groups'])==role.EXPECTED[view][:2]
        assert all(r['group'] not in fitting[view][str(r['fold'])] for r in lines)
        fits = bundle['models'][view]
        assert [f['fold'] for f in fits]==list(range(5))
        weights = saved['views'][view]['fits']
        assert set(weights)==set(map(str,range(5)))
        engines = []
        for f in fits:
            j = f['fold']
            assert all(split[g]['split']=='train' and folds[g]!=j for g in fitting[view][str(j)])
            engines.append(prepare(f, weights[str(j)], audit, deadline))
            budget()
        groups = assemble(lines, engines, [f['prior_A'] for f in fits], audit, budget)
        support['tail_glyphs'] = sum(g['glyphs'] for g in groups)
        assert support['tail_glyphs']==role.EXPECTED[view][2]
        draws = {name:original.train.summarize([dict(glyphs=g['glyphs'], gains_bits=g['contrasts'][name])
                                                for g in groups], 1325000+i, audit)
                 for name in CONTRASTS}
        summaries[view] = {k:v['summary'] for k,v in draws.items()}
        for event in ('spelling','conditional'):
            mean = summaries[view]['full_minus_role'][event]['mean']
            assert abs(mean-reference[view][event])<1e-8
        views[view] = dict(groups=groups, draws=draws, support=support)
    return dict(outcome=decide(summaries), views=views, summaries=summaries)


def main(audit, preflight):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    closure = base.load(frozen.CLOSURE)
    assert closure['status']=='COMPLETE_AUDITED_EXACT_SCOPE_CLOSED' and closure['protected_source_passes']==0
    assert reg['passes_per_file']==dict(producer=1,auditor=1)
    assert set(reg['sources'])=={original.BUNDLE,*role.FRAME.values()}
    assert all(frames.SOURCES[p]==digest for p,digest in reg['sources'].items())
    assert reg['role_archives'][phase]==closure[phase]['outputs']
    assert set(reg['role_archives'][phase])=={frozen.role_path(phase)}
    sources = reg['sources'] | reg['role_archives'][phase]
    for path,digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/','tools/','experiments/','src/','logs/','tests/'))
        assert base.sha(path)==digest, path
    if preflight:
        print(f'{phase}: four exact derived TRAIN inputs bound')
        return
    base.write(f'{OUT}/{phase}_started.json', dict(sources=sources,one_pass_each=True))
    start = time.monotonic()
    deadline = start+480
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()<deadline

    def read(path):
        budget()
        assert path in sources and path not in consumed
        name = ('TRAIN_models' if path==original.BUNDLE else 'TRAIN_role_weights'
                if path==frozen.role_path(phase) else Path(path).parent.name)
        base.write(f'{OUT}/{phase}/{name}_source_started.json', dict(path=path,digest=sources[path]))
        consumed.append(path)
        return json.loads(archive.read_once(path,sources[path]))

    try:
        saved = None
        if audit:
            producer = f'{OUT}/producer.json.gz'
            receipt = base.load(f'{OUT}/producer_complete.json')
            assert receipt['status']=='COMPLETE'
            saved = json.loads(archive.read_once(producer,receipt['outputs'][producer]))
        split = base.load(original.scope.SPLIT)
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        fitting = base.load(original.FIT)['fit_groups']
        result = run(audit, read, phase, split, folds, fitting, reg['reference_means'], deadline, budget)
        assert set(consumed)==set(sources)
        if audit:
            base.near(result,saved,'onset and continuation context')
        output = f'{OUT}/{phase}.json.gz'
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summaries=result['summaries'], support={v:r['support'] for v,r in result['views'].items()},
                       outputs=outputs, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json',receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,
                   error=str(error),outputs=outputs,sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
