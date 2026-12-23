"""Test pooled page composition while reallocating exact short counts among lines."""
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
from tools import E1917 as invented
from tools import E1920 as previous

base,page,encode = previous.base,previous.page,previous.encode
context,markers = previous.context,previous.markers
free,partition,held = previous.free,previous.partition,previous.held
transitions = previous.previous
SOURCE = previous.SOURCE
OUT = 'results/E1921'
REG = 'data/metadata/E1921_registration.json'
PROTOCOL = 'experiments/E1921_PAGE_POOLED_COMPOSITION_PROTOCOL.md'
CODE = 'tools/E1921.py'
WEIGHTS = previous.WEIGHTS
DRAWS = 3
HARD_SECONDS = 1200
MODELS = ('CONTROL','ALLOCATED')
CONTRASTS = (('CONTROL','ALLOCATED'),('CONTROL','observed'),('ALLOCATED','observed'))


def rng(*seed):
    return Random(int.from_bytes(sha256(encode(['E1921',*seed])).digest()[:8],'big'))


def offsets(a,b,audit):
    if audit:
        return [r for r in range(4,min(len(a),len(b))-1) if a[-r-2]==b[-r-2] and a[-r-1]==b[-r-1]]
    return [r for r in range(4,min(len(a),len(b))-1) if a[-r-2:-r]==b[-r-2:-r]]


def switch(a,b,selected,audit):
    if audit:
        left,right = list(a),list(b)
        odds = set(selected)
        parity = 0
        for r in range(min(len(a),len(b)),0,-1):
            parity ^= int(r in odds)
            if parity:
                left[-r],right[-r] = b[-r],a[-r]
        return ''.join(left),''.join(right)
    for r in selected:
        a,b = a[:-r]+b[-r:],b[:-r]+a[-r:]
    return a,b


def pooled(lines):
    total = Counter()
    for z in lines:
        total.update(event_counts(z))
    return total


def allocate(page_members,initial,view,cohort,audit,budget):
    result = dict(initial)
    log = {}
    for page_id,members in sorted(page_members.items()):
        budget()
        candidates = defaultdict(list)
        for l in sorted(members):
            candidates[initial[l][-2:]].append(l)
        pairs = []
        for terminal,order in sorted(candidates.items()):
            rng('page-pairing',view,page_id,terminal,cohort).shuffle(order)
            for first,second in zip(order[::2],order[1::2]):
                a,b = initial[first],initial[second]
                cuts = offsets(a,b,audit)
                choice = rng('suffix-coins',view,first,second,cohort)
                selected = [r for r in cuts if choice.getrandbits(1)]
                x,y = switch(a,b,selected,audit)
                assert offsets(x,y,audit)==cuts
                for u,v in ((a,x),(b,y)):
                    assert (len(u),u[:2],u[-2:])==(len(v),v[:2],v[-2:])
                result[first],result[second] = x,y
                pairs.append((first,second,cuts,selected))
        assert pooled(initial[l] for l in members)==pooled(result[l] for l in members)
        log[page_id] = dict(pairs=len(pairs),eligible=sum(len(r[2]) for r in pairs),
            selected=sum(len(r[3]) for r in pairs),sha=sha256(encode(pairs)).hexdigest())
    return result,log


def draw(plan,random_state,counts):
    z = plan.sample(random_state)
    assert z['typeclass_size']==plan.size and len(z['edge_ids'])==len(z['line'])
    assert event_counts(z['line'])==counts
    return z['line']


def cohorts(src,texts,pages,view,audit,budget):
    plan_type = TypeOracle if audit else LocalTypeclass
    plans,events = {},{}
    for l,s in texts.items():
        budget()
        events[l] = event_counts(s)
        plans[l] = plan_type(s)
    samples = {l:{m:[] for m in MODELS} for l in texts}
    moved = {l:[] for l in texts}
    swaps = []
    for j in range(DRAWS):
        first = {}
        for l in texts:
            budget()
            first[l] = draw(plans[l],rng('initial',view,l,j),events[l])
        allocated,log = allocate(pages,first,view,j,audit,budget)
        swaps.append(log)
        for l in texts:
            budget()
            s = texts[l]
            v = allocated[l]
            replacement = event_counts(v)
            assert len(v)==len(s) and v[:2]==s[:2] and v[-2:]==s[-2:]
            distance = (replacement-events[l]).total()
            assert distance==(events[l]-replacement).total()
            moved[l].append(distance)
            control = draw(plans[l],rng('final',view,l,j),events[l])
            altered = draw(plan_type(v),rng('final',view,l,j),replacement) if distance else control
            samples[l]['CONTROL'].append(control)
            samples[l]['ALLOCATED'].append(altered)
        for ls in pages.values():
            assert pooled(samples[l]['CONTROL'][-1] for l in ls)==pooled(samples[l]['ALLOCATED'][-1] for l in ls)
    hits = {l for l,d in moved.items() if max(d)>=3}
    n_groups = len({src[l]['group'] for l in hits})
    support = dict(lines=len(src),pages=len(pages),changed_lines=sum(max(d)>0 for d in moved.values()),
        three_event_lines=len(hits),three_event_groups=n_groups,total_moved_events=sum(map(sum,moved.values())),
        passes=len(hits)>=120 and n_groups>=25)
    return samples,swaps,moved,support

def contrast(ledger,seed,audit):
    differences = {}
    for i,(a,b) in enumerate(CONTRASTS):
        values = {}
        for j,(metric,margin) in enumerate(free.MARGINS.items()):
            points = {}
            for g,r in ledger.items():
                if r['ordered'][metric] is None:
                    continue
                x = [item[metric] for item in r[a]]
                y = [r[b][metric]]*DRAWS if b=='observed' else [item[metric] for item in r[b]]
                points[g] = [p-q for p,q in zip(x,y,strict=True)]
            d = {g:fsum(z)/DRAWS for g,z in points.items()}
            stats = partition.effects.effect(d,seed+10*i+j,audit)[0]
            cohort = [fsum(z[k] for z in points.values())/len(points) for k in range(DRAWS)]
            values[metric] = stats | dict(cohort=cohort,
                positive=min(stats['mean'],stats['deletion'][0],*cohort)>margin and stats['range'][0]>0.,
                negative=max(stats['mean'],stats['deletion'][1],*cohort)<-margin and stats['range'][1]<0.,
                equivalent=max(map(abs,(stats['mean'],*stats['deletion'],*stats['range'],*cohort)))<margin)
        differences[a+'-'+b] = values
    return differences


def group_summary(loci,src,generated,weights,law,stock,audit,budget):
    recorded,ordered = free.GroupMoments(),free.GroupMoments()
    synthetic = {name:[free.GroupMoments() for _ in range(DRAWS)] for name in MODELS}
    for l in loci:
        budget()
        words = src[l]['tokens']
        original = ''.join(words)
        recorded.add(Counter(words),stock)
        inferred = {original:context.prior_line(original,law,weights,audit,budget)}
        ordered.add(inferred[original],stock)
        for name,cohorts in synthetic.items():
            for z,m in zip(generated[l][name],cohorts,strict=True):
                if z not in inferred:
                    inferred[z] = context.prior_line(z,law,weights,audit,budget)
                m.add(inferred[z],stock)
    return dict(observed=recorded.summary(),ordered=ordered.summary(),
        **{name:[z.summary() for z in values] for name,values in synthetic.items()})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned,weights):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,frames = {},{}
    for view,src in entries.items():
        texts = transitions.projection(src)
        assert all(len(t)>=3 and ' ' not in t for t in texts.values())
        pages = defaultdict(list)
        for l,r in src.items():
            pages[r['page']].append(l)
        for members in pages.values():
            assert len({(src[l]['group'],src[l]['fold']) for l in members})==1
        emitted,swaps,moved,support = cohorts(src,texts,pages,view,audit,budget)
        views[view] = dict(support=support,swap_ledgers=swaps,movement=moved)
        frames[view] = (texts,pages,emitted)
        checkpoint(dict(view=view,stage='POOLED_ALLOCATION_SUPPORT',**support))
    prefix = 'PAGE_POOLED_COMPOSITION_'
    if not all(r['support']['passes'] for r in views.values()):
        return dict(outcome=prefix+'UNASSESSABLE',views=views,source_policy_counts=policy)
    for i,(view,src) in enumerate(entries.items()):
        texts,pages,emitted = frames[view]
        rows = markers.spelling.project(src,audit,budget)
        records,ledgers,fits,page_ids = {},{},{},{}
        for fold in sorted({r['fold'] for r in src.values()}):
            budget()
            fitting,law = held.fold_member(src,rows,fold,audit)
            fit_groups = {r['group'] for r in fitting.values()}
            stock = {w for r in fitting.values() for w in r['tokens']}
            query = {p:ls for p,ls in pages.items() if src[ls[0]]['fold']==fold}
            selected = {l:emitted[l] for ls in query.values() for l in ls}
            assert set(selected).isdisjoint(records)
            records.update({l:{name:[sha256(z.encode()).hexdigest() for z in seq]
                               for name,seq in d.items()} for l,d in selected.items()})
            groups = defaultdict(list)
            for p,ls in query.items():
                page_ids[p] = dict(lines=len(ls),n=sum(len(texts[l]) for l in ls),
                                   locus_sha=sha256(encode(sorted(ls))).hexdigest())
                for l in ls:
                    groups[src[l]['group']].append(l)
            for g,ls in sorted(groups.items()):
                assert g not in fit_groups and g not in ledgers
                ledgers[g] = group_summary(ls,src,emitted,weights[str(fold)],law,stock,audit,budget)
            info = dict(pages=len(query),lines=len(selected),groups=len(groups),
                        fit_groups=len(fit_groups),fit_events=sum(len(texts[l])-2 for l in fitting))
            fits[str(fold)] = info
            checkpoint(dict(view=view,stage='GENERATED_GROUP_RATES',fold=fold,**info))
            law.log_symbol.cache_clear()
            del law
            gc.collect()
        views[view].update(ledger=ledgers,fits=fits,identities=records,geometry=page_ids,
                          comparison=contrast(ledgers,1921000+100*i,audit))
    key = 'CONTROL-ALLOCATED'
    status = 'OPEN'
    for field,name in (('positive','LINE_ALLOCATION_ADDS'),('negative','REALLOCATION_ADDS'),('equivalent','PAGE_POOL_RETAINS')):
        if all(v['comparison'][key]['recurrence'][field] for v in views.values()):
            status = name
            break
    return dict(outcome=prefix+status,views=views,source_policy_counts=policy)


def qualify():
    a,b = 'aababcababxy','qqbabbabddxy'
    chosen = offsets(a,b,False)
    assert chosen==offsets(a,b,True)==[4,7,8]
    assert (event_counts(a)-event_counts(switch(a,b,[8],False)[0])).total()>0
    for r in chosen:
        x,y = switch(a,b,[r],False)
        assert pooled((x,y))==pooled((a,b))
        assert offsets(x,y,False)==chosen
        for q in chosen:
            assert switch(x,y,[q],False)==switch(a,b,sorted({r,q}) if r!=q else [],True)
    before = event_counts(a)
    assert draw(LocalTypeclass(a),rng('owned','same'),before)==draw(TypeOracle(a),rng('owned','same'),before)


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
            for row,split,folds in invented.triplet_fixture():
                stream.write(encode(row))
        weights = {str(i):.5 for i in range(5)}
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,weights,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert len(result['views'])==2 and all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['compatible suffix conservation and commutation','cut invariance and parity replay',
                'meaningful movement of line event counts','two full-size invented phases']))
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
