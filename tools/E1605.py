"""Remove the given-edit assumption when comparing cross-reading disagreement laws."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import witness_change_incidence as model
from src.statistics.abbreviation_near_pairs import distance_class
from tools import E1604 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base, encode, convert = prior.base, prior.encode, prior.convert
OUT = 'results/E1605'
REG = 'data/metadata/E1605_registration.json'
PROTOCOL = 'experiments/E1605_WITNESS_INCIDENCE_PROTOCOL.md'
SOURCES = prior.SOURCES
CONTRASTS = (('PROFILE','SHAPE'),('PROFILE','WORD'),('WORD','SHAPE'))
CHANNELS = ('ALL','CHANGED','NOVEL_CHANGED','UNCHANGED')


def pair_spans(saved,raw,split,folds,audit,budget,owned):
    entries, policy = convert.parse_records(raw,split,folds,audit,budget,owned)
    assert policy==saved['source_policy_counts']
    a,b = (entries[v] for v in convert.VIEWS)
    identities = {r['locus']:r for r in saved['rows']}
    assert len(identities)==len(saved['rows']) and set(identities)==a.keys() & b.keys()
    rows, geometry, counts = [],[],Counter()
    for locus,r in sorted(identities.items()):
        budget()
        sides = a[locus],b[locus]
        tails = [x['tokens'][1:] for x in sides]
        assert r['readings']=={v:x['role'] for v,x in zip(convert.VIEWS,sides,strict=True)}
        assert r['recorded_tail_sha256']==[sha256(encode(t)).hexdigest() for t in tails]
        assert all((x['page'],x['group'],x['fold'])==(r['page'],r['group'],r['fold']) for x in sides)
        mapping = [[i,j] for i,j,n in r['word_candidates'] if n==r['paths']]
        assert mapping==r['universal_mapping']
        identity = {k:r[k] for k in ('locus','page','group','fold')}
        geometry.append(identity | dict(readings=r['readings'],aligned=len(mapping)))
        for indices in mapping:
            words = [t[i] for t,i in zip(tails,indices,strict=True)]
            if set(''.join(words))-set(model.ALPHABET):
                counts['OUTSIDE_ALPHABET'] += 1
                continue
            shapes = []
            for row,tail,i,word in zip(sides,tails,indices,words,strict=True):
                role = 'FIRST' if i==0 else 'LAST' if i==len(tail)-1 else 'BODY'
                shapes.append((role,len(word),len(row['units'][i+1])))
            distance = distance_class(*words,audit)
            counts[('UNCHANGED','ONE_EDIT','MULTIPLE_EDITS')[distance]] += 1
            rows.append(identity | dict(indices=indices,words=words,shapes=shapes,distance=distance))
    if not owned:
        assert len(rows)==4855 and counts==Counter(UNCHANGED=4665,ONE_EDIT=169,MULTIPLE_EDITS=21)
    return rows,geometry,dict(counts)


def selected(row, channel):
    changed = bool(row['distance'])
    return channel=='ALL' or (channel=='UNCHANGED' and not changed) or (
        changed and (channel=='CHANGED' or (channel=='NOVEL_CHANGED' and row['novel'])))


def prepare(rows, direction, budget, limits):
    folds = sorted({r['fold'] for r in rows})
    training, seen, receipt = {},{},{}
    for fold in folds:
        budget()
        retained = [r for r in rows if r['fold']!=fold]
        train = [(r['words'][direction],r['shapes'][direction],bool(r['distance'])) for r in retained]
        training[fold] = train
        seen[fold] = {w for w,_,_ in train}
        receipt[str(fold)] = dict(groups=sorted({r['group'] for r in retained}),events=len(train))
    queries = []
    for r in rows:
        assert r['group'] not in receipt[str(r['fold'])]['groups']
        queries.append(r | dict(novel=r['words'][direction] not in seen[r['fold']]))
    support = {}
    for c in CHANNELS:
        cohort = [r for r in queries if selected(r,c)]
        support[c] = dict(events=len(cohort),groups=len({r['group'] for r in cohort}))
    support['passes'] = all(support[c]['events']>=n and support[c]['groups']>=g
                            for c,(n,g) in zip(('CHANGED','NOVEL_CHANGED'),limits,strict=True))
    return queries,training,receipt,support


def score(rows,training,receipt,direction,audit,budget):
    fitted = {fold:model.fit(train) for fold,train in training.items()}
    cache = {}
    forecasts = []
    for r in rows:
        budget()
        word,shape,fold = r['words'][direction],r['shapes'][direction],r['fold']
        key = word,shape,fold
        if key not in cache:
            cache[key] = model.forecast(word,shape,fitted[fold],audit)
        predicted = cache[key]
        forecasts.append(r | dict(change_probabilities={k:str(v) for k,v in predicted.items()}))
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for i,channel in enumerate(CHANNELS):
        groups = defaultdict(list)
        for r in forecasts:
            if selected(r,channel):
                p = {k:Fraction(v) for k,v in r['change_probabilities'].items()}
                groups[r['group']].append(p if r['distance'] else {k:1-v for k,v in p.items()})
        contrasts[channel] = {}
        if not groups:
            continue
        for a,b in CONTRASTS:
            cells = []
            for group,rs in sorted(groups.items()):
                ratios = [r[a]/r[b] for r in rs]
                gain = fsum(log2(v.numerator)-log2(v.denominator) for v in ratios)
                cells.append(dict(group=group,glyphs=len(rs),gain_bits=gain))
            output = boot(cells,1605000+10*direction+i)
            output['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs'] < -1e-10 for r in cells)
            contrasts[channel][a+'_'+b] = output | dict(groups=cells)
    return dict(training=receipt,forecasts=forecasts,contrasts=contrasts)


def decision(views):
    productive,lexical = [],[]
    for view in views.values():
        for channel,margin in (('ALL',.005),('CHANGED',.03),('NOVEL_CHANGED',.03)):
            s = view['contrasts'][channel]
            a,b,c = (s[k]['summary'] for k in ('PROFILE_SHAPE','PROFILE_WORD','WORD_SHAPE'))
            productive.append(a['mean']>margin and b['mean']>margin and min(a['low'],b['low'])>1e-10)
            if channel=='NOVEL_CHANGED':
                lexical.append(a['high']<=margin)
            else:
                lexical.append(c['mean']>margin and b['mean']<-margin and c['low']>1e-10 and b['high']<-1e-10)
    if all(productive):
        return 'PRODUCTIVE_DISAGREEMENT_INCIDENCE_ADVANTAGE'
    if all(lexical):
        return 'WHOLE_WORD_DISAGREEMENT_INCIDENCE_ADVANTAGE'
    return 'UNRESOLVED_DISAGREEMENT_INCIDENCE'


def evaluate(saved,raw,split,folds,audit,budget,checkpoint,owned=False,limits=((70,15),(30,10))):
    rows,geometry,counts = pair_spans(saved,raw,split,folds,audit,budget,owned)
    prepared = {name:prepare(rows,i,budget,limits) for i,name in enumerate(prior.DIRECTIONS)}
    support = {name:x[3] for name,x in prepared.items()}
    checkpoint(dict(stage='DISAGREEMENT_INCIDENCE_SUPPORT',support=support,dispositions=counts))
    result = dict(geometry=geometry,dispositions=counts,support=support,paired_spans=rows)
    if not all(v['passes'] for v in support.values()):
        return result | dict(outcome='UNASSESSABLE_DISAGREEMENT_INCIDENCE_SUPPORT')
    views = {}
    for i,(name,(query,fitting,receipt,_)) in enumerate(prepared.items()):
        views[name] = score(query,fitting,receipt,i,audit,budget)
        checkpoint(dict(stage='DISAGREEMENT_INCIDENCE_DIRECTION_COMPLETE',direction=name))
    return result | dict(outcome=decision(views),views=views)


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p,q = folder+'/invented.json.gz',folder+'/words.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        shape = ('BODY',2,2)
        f = model.fit([('ab',shape,True),('db',shape,False),('db',shape,False),('ac',shape,True)])
        result = model.forecast('ad',shape,f)
        assert result==model.forecast('ad',shape,f,True)
        assert result['PROFILE']>result['SHAPE']==result['WORD']
        saved,raw,split,folds = prior.fixture()
        base.write(p,saved,True)
        with (ROOT/q).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            result = evaluate(prior.read_archive(p,base.sha(p),False),prior.read_archive(q,base.sha(q),True),
                              split,folds,audit,noop,noop,True,((1,1),(1,1)))
            assert result['dispositions']=={'ONE_EDIT':4,'UNCHANGED':20}
            assert all(v['NOVEL_CHANGED']['events']==1 for v in result['support'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(json.loads(encode(saved)),raw,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_DISAGREEMENT_INCIDENCE_SUPPORT'
        checks = dict(status='PASS', actual_gzip_json_and_json_lines=True, exact_binary_normalization=True,
                      source_form_backoff=True, both_directions_and_offfold=True, support_refusal=True,
                      complete_candidate=True, maximum_owned_delta=receipt['maximum_audit_delta'],
                      seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1605.py','src/statistics/witness_change_incidence.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    previous = base.load('data/metadata/E1603_closure.json')
    assert previous['audit']=='PASS' and previous['passes_remaining']==0
    assert all(previous['artifacts'][p]==h for p,h in prior.OLD[phase].items())
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES[phase],role='TRAIN_ONLY'))
    start, peak, consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,digest in SOURCES[phase].items():
                budget()
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                inputs.append(prior.read_archive(path,digest,path in prior.prior.SOURCE))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            role = prior.prior.prior.prior.previous
            result = evaluate(*inputs,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
