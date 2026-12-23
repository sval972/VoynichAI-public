"""Evaluate recurring nonadjacent word orientation on held-out groups."""

from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import nonadjacent_order as model
from tools import E1575 as common
from tools.nonadjacent_order_checks import qualify

base, archive, encode = common.base, common.archive, common.encode
OUT = 'results/E1580'
REG = 'data/metadata/E1580_registration.json'
PROTOCOL = 'experiments/E1580_NONADJACENT_ORDER_PROTOCOL.md'
SOURCES = {phase:{p:h for p,h in paths.items() if p!=common.profiles.META}
           for phase,paths in common.SOURCES.items()}
ROW_KEYS = ('source_index','locus','group','page','fold')
CONTRASTS = (('PAIR','RANK'),('PAIR','SCAFFOLD'),('RANK','SCAFFOLD'))
MAX_OUTPUT = 16*1024**2
ZERO_DIAGNOSTIC = 1e-10


@lru_cache(maxsize=50_000)
def word_id(word):
    return sha256(word.encode()).hexdigest()


def prepare(frame,key,audit,budget):
    by_fold = {fold:[] for fold in range(5)}
    unmapped = 0
    for row in frame:
        budget()
        words = common.tokens(row)
        scaffolds = tuple(map(key,words))
        unmapped += scaffolds.count(None)
        events = list(model.project(words,scaffolds,audit)) if None not in scaffolds else []
        by_fold[row['fold']].append((row,len(words),sha256(encode(words)).hexdigest(),events))
    models = {}
    for fold,targets in by_fold.items():
        budget()
        fitting = ((row['group'],e) for f,rows in by_fold.items() if f!=fold
                   for row,_,_,events in rows for e in events)
        models[fold] = model.fit(fitting)
    counts = dict(lines=len(frame),unmapped=unmapped,groups=len({r['group'] for r in frame}),
                  tail_words=sum(n for rows in by_fold.values() for _,n,_,_ in rows),
                  nonadjacent=0,adjacent=0,mutable=0,repeated=0)
    groups,pairs = set(),set()
    for fold,rows in by_fold.items():
        effects = models[fold][1]
        for row,_,_,events in rows:
            budget()
            for e in events:
                counts['nonadjacent'] += e.count
                counts['adjacent'] += e.adjacent
                if e.mutable:
                    counts['mutable'] += e.count
                    if e.count and (e.a,e.b) in effects:
                        counts['repeated'] += e.count
                        groups.add(row['group'])
                        pairs.add((e.a,e.b))
    counts.update(repeated_groups=len(groups),repeated_pairs=len(pairs),
                  passes=not unmapped and counts['repeated']>=100 and len(groups)>=15 and len(pairs)>=20)
    return by_fold,models,counts


def support_rows(by_fold):
    return [{k:row[k] for k in ROW_KEYS} | dict(tail_words=n,tail_digest=digest,eligible_type_pairs=len(events))
            for rows in by_fold.values() for row,n,digest,events in rows]


def score(by_fold,models,audit,seed,budget):
    results = []
    sums = {stratum:defaultdict(list) for stratum in ('repeated','all_mutable')}
    fits = {}
    for fold,rows in by_fold.items():
        rank,effects,cert = models[fold]
        fits[str(fold)] = cert | dict(rank_digest=sha256(encode(rank)).hexdigest(),
            pair_digest=sha256(encode([[a,b,v] for (a,b),v in effects.items()])).hexdigest())
        for row,n,digest,events in rows:
            budget()
            saved = []
            for e in events:
                primary = e.mutable and (e.a,e.b) in effects
                losses = model.scores(e,rank,effects)
                saved.append(dict(ids=[word_id(e.a),word_id(e.b)],positive=e.positive,negative=e.negative,
                                  adjacent=e.adjacent,slot_counts=[e.positive_slots,e.negative_slots],
                                  primary=primary,bits=losses))
                if e.mutable and e.count:
                    sums['all_mutable'][row['group']].append((e.count,losses))
                    if primary:
                        sums['repeated'][row['group']].append((e.count,losses))
            results.append({k:row[k] for k in ROW_KEYS} | dict(tail_words=n,tail_digest=digest,events=saved))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    answer = {}
    for name,grouped in sums.items():
        answer[name] = {}
        for left,right in CONTRASTS:
            sample = [dict(group=g,glyphs=sum(n for n,_ in rows),
                           gain_bits=fsum(bits[left]-bits[right] for _,bits in rows))
                      for g,rows in sorted(grouped.items())]
            result = bootstrap(sample,seed)
            means = [r['gain_bits']/r['glyphs'] for r in sample]
            result['summary'].update(negative_groups=sum(x < -ZERO_DIAGNOSTIC for x in means),
                                     zero_groups=sum(abs(x)<=ZERO_DIAGNOSTIC for x in means))
            answer[name][left+'_minus_'+right] = result
    return dict(scores=answer,rows=results,fits=fits)


def decision(views):
    def positive(v,name):
        entry = v['scores']['repeated'][name]['summary']
        return entry['mean']>.01 and entry['low']>0

    if all(positive(v,'PAIR_minus_RANK') and positive(v,'PAIR_minus_SCAFFOLD') for v in views.values()):
        return 'PAIR_ORDER_BEYOND_TRANSITIVE_RANK'
    if all(positive(v,'RANK_minus_SCAFFOLD') and v['scores']['repeated']['PAIR_minus_RANK']['summary']['high']<.01
           for v in views.values()):
        return 'TRANSITIVE_RANK_PREDICTIVE'
    return 'UNRESOLVED_NONADJACENT_ORDER'


def evaluate(read,audit,budget,checkpoint):
    split = base.load('data/metadata/folio_split.json')
    folds = base.load('data/metadata/E005_development_folds.json')['folds']
    bundle = read(common.RULES)
    assert bundle['format']=='frozen-canonical-group-count-rules-v1' and bundle['no_protected_source']
    snapshot = bundle['maps']
    maps = common.grouping.compile_snapshot(snapshot)
    ready,gates = {},{}
    for view in base.VIEWS:
        frame = common.source_rows(read(f'results/E1165/v1/{view}/frame.json.gz'),split,folds)
        assert (len(frame),sum(r['K']-1 for r in frame),len({r['group'] for r in frame}))==common.EXPECTED[view]
        key = common.key_function(snapshot,maps,view,audit)
        rows,fits,gate = prepare(frame,key,audit,budget)
        gates[view],ready[view] = gate,(rows,fits)
        checkpoint(dict(stage='SUPPORT',view=view,**gate))
    if not all(g['passes'] for g in gates.values()):
        return dict(outcome='UNASSESSABLE_NONADJACENT_SUPPORT',support=gates,
                    rows={v:support_rows(x[0]) for v,x in ready.items()})
    views = {v:score(*items,audit,1580000+100_000*i,budget) for i,(v,items) in enumerate(ready.items())}
    return dict(outcome=decision(views),support=gates,views=views)


def finalize(result,audit,freeze,out,consumed,seconds,peak):
    encoded = encode(result)
    assert len(encoded)<=MAX_OUTPUT
    if not audit:
        return common.lifecycle.finalize(result,audit,freeze,out,consumed,seconds,peak)
    candidate = out+'/auditor_candidate.json.gz'
    assert not (ROOT/candidate).exists()
    base.write(candidate,result,True)
    receipt = dict(status='CANDIDATE_UNVERIFIED',outcome=result['outcome'],freeze_commit=freeze,
                   sources_consumed=consumed,outputs={candidate:base.sha(candidate)},seconds=seconds,
                   peak_working_set_bytes=peak)
    base.write(out+'/auditor_candidate.json',receipt)
    p = out+'/producer.json.gz'
    production = base.load(out+'/producer_complete.json')
    assert production['freeze_commit']==freeze and production['outputs']=={p:base.sha(p)}
    maximum = common.lifecycle.comparelib.strict_compare(base.readgz(candidate),base.readgz(p))
    verified = receipt | dict(status='AUDIT_PASS',maximum_audit_delta=maximum)
    base.write(out+'/auditor_complete.json',verified)
    return verified


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1580.py')))
    start = time.monotonic()
    try:
        checks = qualify()
        frame = []
        pairs = list(combinations([c*3 for c in 'abcdefgh'],2))
        for i in range(20):
            for j,(a,b) in enumerate(pairs):
                group = f'owned{i}'
                line = f'o o {a} zzz {b} y'
                frame.append(dict(group=group,page=group+'r',fold=i%5,source_index=i*len(pairs)+j,
                                  locus=group+'r.'+str(j+1),line=line,K=len(line.split())))
        key = lambda w:(len(w),len(w),*common.model.marks(w))
        for audit in (False,True):
            *_,refused = prepare(frame[:28],key,audit,lambda:None)
            assert not refused['passes']
            rows,models,admitted = prepare(frame,key,audit,lambda:None)
            assert admitted['passes'] and admitted['repeated']==560
            view = score(rows,models,audit,1580000,lambda:None)
            views = {'OWNED':view}
            receipt = finalize(dict(outcome=decision(views),views=views),audit,'0'*40,
                               folder+'/finalizer',[],0.,0)
        refused = folder+'/finalizer_refusal'
        finalize(dict(outcome='OWNED',count=3),False,'0'*40,refused,[],0.,0)
        try:
            finalize(dict(outcome='OWNED',count=4),True,'0'*40,refused,[],0.,0)
        except AssertionError:
            assert base.load(refused+'/auditor_candidate.json')['status']=='CANDIDATE_UNVERIFIED'
            assert base.readgz(refused+'/auditor_candidate.json.gz')['count']==4
            assert not (ROOT/refused/'auditor_complete.json').exists()
        else:
            raise AssertionError('Different complete audit candidate accepted')
        checks.update(seconds=time.monotonic()-start,actual_selector_fit_and_saved_candidate_finalizers=True,
                      owned_gate_refusal_and_admission=True,failed_candidate_retained=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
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
    for p in (REG, PROTOCOL, 'tools/E1580.py', 'src/statistics/nonadjacent_order.py'):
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
        print(json.dumps(finalize(result, audit, freeze, OUT, consumed,
                                                    time.monotonic()-start, peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, error=str(error),
                                                              consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()
