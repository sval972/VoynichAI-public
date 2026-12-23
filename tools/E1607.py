"""Isolate immediate versus full-template information in E1606 orientation."""

from collections import defaultdict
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
from src.statistics import internal_context_distance as model
from tools import E1606 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,convert = prior.base,prior.encode,prior.convert
OUT = 'results/E1607'
REG = 'data/metadata/E1607_registration.json'
PROTOCOL = 'experiments/E1607_CONTEXT_DISTANCE_PROTOCOL.md'
OLD = {
    'producer': {'results/E1606/producer.json.gz':
                 '28dd1de72b57fbed0ba5960b906843eef45ce53978699e728401e94bc82da124'},
    'auditor': {'results/E1606/auditor_candidate.json.gz':
                'bff48b8a2129cf6a2cb8e64d3aa5e72c293ea79835dc642786043e9425977985'},
}
SOURCES = {phase:paths | prior.SOURCE for phase,paths in OLD.items()}
CONTRASTS = (('FULL','NEAR'),('FULL','REMOTE'),('NEAR','REMOTE'))


def prepare(frame, old, budget, limits):
    rows,ledger,coverage = frame
    fits,known,receipt = {},{},{}
    for fold in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=fold]
        fits[fold] = model.fit(train)
        known[fold] = {r['word'] for r in train}
        receipt[str(fold)] = dict(groups=sorted({r['group'] for r in train}),events=len(train))
    before = {(r['locus'],r['position']):r for r in old}
    assert len(before)==len(old) and set(before)=={(r['locus'],r['position']) for r in rows if r['different']}
    query = []
    dropped = 0
    for row in rows:
        if not row['different']:
            continue
        key = row['locus'],row['position']
        saved = before[key]
        assert encode({k:saved[k] for k in row})==encode(row)
        f = row['fold']
        assert row['group'] not in receipt[str(f)]['groups']
        assert saved['novel'] is (row['word'] not in known[f] and row['swapped'] not in known[f])
        p = Fraction(saved['probabilities']['INDEPENDENT'])
        assert 0<p<1
        if len(row['word'])==5:
            dropped += 1
            continue
        assert len(row['word'])>=6
        query.append(row | dict(novel=saved['novel'],full=str(p)))
    support = dict(length_five_excluded=dropped,original_coverage=coverage)
    for key in ('ALL','NOVEL'):
        retained = [r for r in query if key=='ALL' or r['novel']]
        support[key] = dict(choices=len(retained),groups=len({r['group'] for r in retained}))
    support['passes'] = all(support[key]['choices']>=n and support[key]['groups']>=g
                            for key,(n,g) in zip(('ALL','NOVEL'),limits,strict=True))
    return query,fits,receipt,support


def score(query,fits,receipt,audit,index,budget):
    cache,rows = {},[]
    for r in query:
        budget()
        key = r['fold'],r['template'],r['letters']
        if key not in cache:
            cache[key] = model.forecast(r,fits[r['fold']],audit)
        p = cache[key] | dict(FULL=Fraction(r['full']))
        rows.append(r | dict(probabilities={k:str(x) for k,x in p.items()}))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for i,k in enumerate(('ALL','NOVEL')):
        groups = defaultdict(list)
        for row in rows:
            if k=='ALL' or row['novel']:
                groups[row['group']].append({name:Fraction(x) for name,x in row['probabilities'].items()})
        contrasts[k] = {}
        for a,b in CONTRASTS:
            scores = []
            for group,rs in sorted(groups.items()):
                ratios = [r[a]/r[b] for r in rs]
                value = fsum(log2(x.numerator)-log2(x.denominator) for x in ratios)
                scores.append(dict(group=group,glyphs=len(rs),gain_bits=value))
            result = bootstrap(scores,1607000+10*index+i)
            result['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs'] < -1e-10 for r in scores)
            contrasts[k][a+'_'+b] = result | dict(groups=scores)
    return dict(scored=rows,training=receipt,contrasts=contrasts)


def decision(views):
    full,near,remote = [],[],[]
    for data in views.values():
        for k,margin in (('ALL',.01),('NOVEL',.02)):
            f_n,f_r,n_r = (data['contrasts'][k][a+'_'+b]['summary'] for a,b in CONTRASTS)
            full.append(min(f_n['mean'],f_r['mean'])>margin and min(f_n['low'],f_r['low'])>1e-10)
            near.append(n_r['mean']>margin and n_r['low']>1e-10 and f_n['high']<=margin)
            remote.append(max(f_r['mean'],n_r['mean'])<-margin and max(f_r['high'],n_r['high'])<-1e-10)
    if all(full):
        return 'FULL_TEMPLATE_ADDS_ORIENTATION_INFORMATION'
    if all(near):
        return 'IMMEDIATE_CONTEXT_SUFFICIENT_AT_MARGIN'
    if all(remote):
        return 'DISTANT_TWO_SIGN_CONTEXT_FAVORED'
    return 'UNRESOLVED_INTERNAL_CONTEXT_DISTANCE'


def evaluate(saved,raw,split,folds,audit,budget,checkpoint,owned=False,limits=((150,15),(50,12))):
    assert owned or saved['outcome']=='INDEPENDENT_INTERNAL_SIGN_ORIENTATION_FAVORED'
    entries,policy = convert.parse_records(raw,split,folds,audit,budget,owned)
    assert saved['source_policy_counts']==policy
    frames = prior.project(entries,budget,owned)
    for v,(_,ledger,coverage) in frames.items():
        assert saved['original_lines'][v]==ledger and saved['support'][v]['coverage']==coverage
    prepared = {v:prepare(frame,saved['views'][v]['scored'],budget,limits) for v,frame in frames.items()}
    support = {v:bundle[3] for v,bundle in prepared.items()}
    checkpoint(dict(stage='CONTEXT_DISTANCE_SUPPORT',support=support))
    output = dict(support=support,original_lines=saved['original_lines'],source_policy_counts=policy)
    if not all(v['passes'] for v in support.values()):
        return output | dict(outcome='UNASSESSABLE_CONTEXT_DISTANCE_SUPPORT')
    views = {}
    for i,(v,(query,fits,receipt,_)) in enumerate(prepared.items()):
        views[v] = score(query,fits,receipt,audit,i,budget)
        checkpoint(dict(stage='CONTEXT_DISTANCE_VIEW_COMPLETE',view=v))
    return output | dict(outcome=decision(views),views=views)


def fixture():
    raw,split,folds = prior.fixture()
    records = []
    for line in raw.splitlines():
        row = json.loads(line)
        for i in (2,3):
            w,units = row['tokens'][i],row['units'][i]
            row['tokens'][i] = w[:3]+'e'+w[3:]
            units.insert(3,'A5')
            row['spans'][i] = [dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units)]
        records.append(row)
    raw = b''.join(map(encode,records))
    noop = lambda *args:None
    saved = prior.evaluate(raw,split,folds,False,noop,noop,True,((1,1),(1,1)))
    return saved,raw,split,folds


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p,q = folder+'/invented.json.gz',folder+'/words.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        r = prior.model.observe('oabecy','BODY')
        s = prior.model.observe('ocbeay','BODY')
        assert r['contexts']==s['contexts'] and r['template']==s['template']
        assert model.context_key(r,0,False)[3:]==('o','b')
        assert model.context_key(r,0,True)[3:]==('e','y')
        tables = model.fit([r,s,prior.model.observe('oabebq','BODY')])
        a,b = (model.forecast(x,tables) for x in (r,s))
        assert all(a[k]+b[k]==1 for k in a)
        assert a==model.forecast(r,tables,True) and a['NEAR']!=a['REMOTE']
        saved,raw,split,folds = fixture()
        base.write(p,saved,True)
        with (ROOT/q).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            result = evaluate(prior.read_archive(p,base.sha(p),False),prior.read_archive(q,base.sha(q),True),
                              split,folds,audit,noop,noop,True,((1,1),(1,1)))
            assert all(v['length_five_excluded']==8 and v['NOVEL']['choices']==2 for v in result['support'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(json.loads(encode(saved)),raw,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_CONTEXT_DISTANCE_SUPPORT'
        checks = dict(status='PASS', actual_gzip_json_and_json_lines=True, exact_two_way_normalization=True,
                      disjoint_context_keys=True, near_and_distant_distinguishable=True,
                      length_five_excluded=True, restored_full_probabilities=True, support_refusal=True,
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
    for path in (REG,PROTOCOL,'tools/E1607.py','src/statistics/internal_context_distance.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    closure = base.load('data/metadata/E1606_closure.json')
    assert closure['audit']=='PASS' and closure['passes_remaining']==0
    assert all(closure['artifacts'][p]==h for p,h in OLD[phase].items())
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES[phase],role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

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
                inputs.append(prior.read_archive(path,digest,path in prior.SOURCE))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            role = prior.prior.prior.previous
            result = evaluate(*inputs,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
