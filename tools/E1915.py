"""Test long unspaced order at fixed local glyph transition counts."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.local_typeclass import LocalTypeclass, event_counts
from tools.E1137_typeclass_oracle import TypeOracle
from tools import E1914 as context

free,partition,markers = context.free,context.partition,context.markers
base,page,encode = context.base,context.page,context.encode
held = context.held
SOURCE = held.SOURCE
OUT = 'results/E1915'
REG = 'data/metadata/E1915_registration.json'
PROTOCOL = 'experiments/E1915_UNSPACED_TRANSITION_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1915.py'
WEIGHTS = 'data/metadata/E1912_closure.json'
DRAWS = 3
HARD_SECONDS = 720


def reorder(raw,view,locus,audit,budget):
    assert ' ' not in raw
    plan = TypeOracle(raw) if audit else LocalTypeclass(raw)
    original = event_counts(raw)
    results = []
    steps = []
    for rep in range(DRAWS):
        budget()
        seed = int.from_bytes(sha256(encode(['E1915',view,locus,rep])).digest()[:8],'big')
        sample = plan.sample(Random(seed))
        z = sample['line']
        assert len(z)==len(raw) and Counter(z)==Counter(raw) and event_counts(z)==original
        assert z[:2]==raw[:2] and z[-2:]==raw[-2:] and ' ' not in z
        assert sample['typeclass_size']==plan.size and len(sample['edge_ids'])==len(raw)
        steps.append(sample['Wilson_steps'])
        results.append(z)
    report = dict(size=plan.size,changed=sum(z!=raw for z in results),wilson_steps=steps,
                  draw_sha=sha256(encode(results)).hexdigest())
    return results,report


def prepare(entries,audit,budget,checkpoint):
    plans,support,identities = {},{},{}
    for view,src in entries.items():
        draws,records = {},{}
        for locus,r in src.items():
            raw = ''.join(r['tokens'])
            draws[locus],records[locus] = reorder(raw,view,locus,audit,budget)
        changed = {l for l,r in records.items() if r['changed']}
        groups = {src[l]['group'] for l in changed}
        support[view] = dict(lines=len(src),mobile_classes=sum(z['size']>1 for z in records.values()),
            changed_lines=len(changed),changed_groups=len(groups),changed_draws=sum(z['changed'] for z in records.values()),
            passes=len(changed)>=150 and len(groups)>=25)
        checkpoint(dict(view=view,stage='UNSPACED_CLASS_SUPPORT',**support[view]))
        plans[view],identities[view] = draws,records
    return plans,support,identities


def group_rates(rows,draws,law,weight,stock,audit,budget):
    observed = free.GroupMoments()
    original = free.GroupMoments()
    shuffled = [free.GroupMoments() for _ in range(DRAWS)]
    for locus,words in rows:
        budget()
        raw = ''.join(words)
        baseline = context.prior_line(raw,law,weight,audit,budget)
        original.add(baseline,stock)
        observed.add(Counter(words),stock)
        by_string = {raw:baseline}
        for z,m in zip(draws[locus],shuffled,strict=True):
            if z not in by_string:
                by_string[z] = context.prior_line(z,law,weight,audit,budget)
            m.add(by_string[z],stock)
    return dict(observed=observed.summary(),ordered=original.summary(),shuffled=[m.summary() for m in shuffled])


def comparison(ledger,seed,audit):
    effects = {}
    for i,(metric,margin) in enumerate(free.MARGINS.items()):
        selected = {g:r for g,r in ledger.items() if r['ordered'][metric] is not None}
        d = {g:r['ordered'][metric]-fsum(x[metric] for x in r['shuffled'])/DRAWS for g,r in selected.items()}
        detail = partition.effects.effect(d,seed+i,audit)[0]
        points = [fsum(r['ordered'][metric]-r['shuffled'][j][metric] for r in selected.values())/len(selected)
                  for j in range(DRAWS)]
        values = (detail['mean'],*detail['deletion'],*detail['range'],*points)
        effects[metric] = detail | dict(replication_points=points,within=max(map(abs,values))<margin,
            positive=min(detail['mean'],detail['deletion'][0],*points)>margin and detail['range'][0]>0.,
            negative=max(detail['mean'],detail['deletion'][1],*points)<-margin and detail['range'][1]<0.,
            ordered=fsum(r['ordered'][metric] for r in selected.values())/len(selected),
            observed=fsum(r['observed'][metric] for r in selected.values())/len(selected),
            shuffled=[fsum(r['shuffled'][j][metric] for r in selected.values())/len(selected) for j in range(DRAWS)])
    return effects


def evaluate(raw,split,folds,audit,budget,checkpoint,owned,weights):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    draws,support,identities = prepare(entries,audit,budget,checkpoint)
    if not all(r['passes'] for r in support.values()):
        return dict(outcome='UNSPACED_TRANSITION_RECURRENCE_UNASSESSABLE',support=support,
                    sampling=identities,views={},source_policy_counts=policy)
    views = {}
    for i,(view,src) in enumerate(entries.items()):
        rows = markers.spelling.project(src,audit,budget)
        ledger,fits = {},{}
        for fold in sorted({r['fold'] for r in src.values()}):
            fitting,law = held.fold_member(src,rows,fold,audit)
            stock = {w for r in fitting.values() for w in r['tokens']}
            groups = defaultdict(list)
            for l,r in src.items():
                if r['fold']==fold:
                    groups[r['group']].append((l,r['tokens']))
            assert set(groups).isdisjoint({r['group'] for r in fitting.values()}) and set(groups).isdisjoint(ledger)
            for g in sorted(groups):
                ledger[g] = group_rates(groups[g],draws[view],law,weights[str(fold)],stock,audit,budget)
            info = dict(fit_lines=len(fitting),query_lines=sum(map(len,groups.values())),groups=len(groups))
            fits[str(fold)] = info
            law.log_symbol.cache_clear()
            del law
            gc.collect()
            checkpoint(dict(view=view,stage='EXPECTED_RATES',fold=fold,**info))
        views[view] = dict(ledger=ledger,fits=fits,comparison=comparison(ledger,1915000+100*i,audit))
    strong = lambda key,attribute:all(r['comparison'][key][attribute] for r in views.values())
    if strong('recurrence','positive'):
        status = 'ORDER_ADDS_WITH_STABLE_COUNT' if strong('word_count','within') else 'ORDER_ADDS'
    elif strong('recurrence','negative'):
        status = 'REORDERING_ADDS'
    elif strong('recurrence','within'):
        status = 'LOCAL_COUNTS_RETAIN_RECURRENCE'
    else:
        status = 'OPEN'
    return dict(outcome='UNSPACED_TRANSITION_RECURRENCE_'+status,support=support,sampling=identities,
                views=views,source_policy_counts=policy)


def qualify():
    context.qualify()
    raw = 'abcabdab'
    witness = 'abdabcab'
    assert event_counts(raw)==event_counts(witness) and raw!=witness
    a,ra = reorder(raw,'owned','known',False,lambda:None)
    b,rb = reorder(raw,'owned','known',True,lambda:None)
    assert a==b and ra==rb and ra['size']>1
    assert all(len(w)==len(raw) for w in a)
    same,meta = reorder('abcdef','owned','fixed',False,lambda:None)
    assert meta['size']==1 and meta['changed']==0 and same==['abcdef']*DRAWS


def run_once(path,digest,split,folds,out,audit,freeze,weights,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=HARD_SECONDS:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned,weights)
        budget()
        assert len(encode(result))<=8*1024**2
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
            for row,split,folds in context.adjacent_fixture():
                stream.write(encode(row))
        weights = {str(i):.5 for i in range(5)}
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,weights,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert len(result['views'])==2 and all(v['passes'] for v in result['support'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['unspaced mobile and immobile classes','exact class size and draw replay',
                'character conservation and same endpoints','both full-size invented phases']))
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
    weights = {k:v['before_probability'] for k,v in base.load(WEIGHTS)['learned_weights'].items()}
    assert set(weights)=={str(i) for i in range(5)} and all(0.<=w<=1. for w in weights.values())
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze,weights)))


if __name__=='__main__':
    main()
