"""Transfer local orientation from two exact outputs of the copying program."""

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
from src.statistics import generator_context_transfer as model
from tools import E1607 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,convert = prior.base,prior.encode,prior.convert
OUT = 'results/E1611'
REG = 'data/metadata/E1611_registration.json'
PROTOCOL = 'experiments/E1611_GENERATOR_CONTEXT_PROTOCOL.md'
ARCHIVE = {
    'producer': {'results/E1607/producer.json.gz':
                 '871316a5683008d673c27b2abfc90818cbdc97bd5acd1edf0acd5460943d39aa'},
    'auditor': {'results/E1607/auditor_candidate.json.gz':
                 '6698c23a8a511bdb38b9b87b6f7d59220b36d578590a5ab888361ebe1160bd30'},
}
GENERATED = {
    'results/E026/v1/primary_19/generated_only.txt':'4d533cea2a89853bee74821a89a81c0ce879e1e63719fc3aa9afaad048ec9dc2',
    'results/E026/v1/primary_55/generated_only.txt':'b0422d23b8243cc09bc993d943147e5bf8c67e30b2f956f33a3f7603c22f7d6f',
}
SOURCES = {phase:files | prior.prior.SOURCE | GENERATED for phase,files in ARCHIVE.items()}
SEEDS = ('COPY19','COPY55')
CONTRASTS = (('NATIVE','SHAPE'),*(pair for seed in SEEDS for pair in (('NATIVE',seed),(seed,'SHAPE'))))


def generated(text,expected,budget):
    lines = text.decode('utf-8').splitlines()
    sizes = Counter()
    rows, identities = [],[]
    for i,line in enumerate(lines,1):
        budget()
        words = line.split()
        sizes['words'] += len(words)
        identity = dict(line=i,words=len(words),sha256=sha256(encode(words)).hexdigest())
        if len(words)<3:
            sizes['short_lines'] += 1
            identities.append(identity | dict(retained_words=0))
            continue
        tail = words[1:]
        retained = 0
        for j,w in enumerate(tail):
            if len(w)<6 or set(w)-set(prior.prior.model.ALPHABET):
                continue
            role = 'FIRST' if j==0 else 'LAST' if j==len(tail)-1 else 'BODY'
            rows.append(prior.prior.model.observe(w,role))
            retained += 1
        identities.append(identity | dict(retained_words=retained))
    if expected is not None:
        assert len(lines)==1199 and sizes['words']==expected
    return model.fit(rows),dict(lines=len(lines),retained=len(rows),**dict(sizes)),identities


def prepare(frame,scored,seed_fits,budget,minimum,limits):
    tokens,_,_ = frame
    by_fold, known, receipt = {},{},{}
    for f in sorted({r['fold'] for r in tokens}):
        budget()
        training = [r for r in tokens if r['fold']!=f]
        by_fold[f] = model.fit(training)
        known[f] = {r['word'] for r in training}
        receipt[str(f)] = dict(groups=sorted({r['group'] for r in training}),events=len(training))
    pending = {(r['locus'],r['position']):r for r in tokens if r['different'] and len(r['word'])>=6}
    assert len(pending)==len(scored)
    rows = []
    for saved in scored:
        budget()
        row = pending.pop((saved['locus'],saved['position']))
        assert encode({k:saved[k] for k in row})==encode(row)
        fold = row['fold']
        assert row['group'] not in receipt[str(fold)]['groups']
        assert saved['novel'] is (row['word'] not in known[fold] and row['swapped'] not in known[fold])
        native = by_fold[fold]
        old = Fraction(saved['probabilities']['NEAR'])
        assert old==model.probability(model.odds(row,native[1],True))
        exposures = {name:model.exposed(row,fit) for name,fit in dict(NATIVE=native,**seed_fits).items()}
        eligible = all(n>=minimum for counts in exposures.values() for n in counts)
        rows.append({k:saved[k] for k in ('locus','position','page','group','fold','word','swapped','novel')}
                    | dict(contexts=row['contexts'],letters=row['letters'],native=str(old),exposures=exposures,
                           eligible=eligible))
    assert not pending
    support = dict(original=len(rows),excluded=sum(not r['eligible'] for r in rows))
    for k in ('ALL','NOVEL'):
        admitted = [r for r in rows if r['eligible'] and (k=='ALL' or r['novel'])]
        support[k] = dict(choices=len(admitted),groups=len({r['group'] for r in admitted}))
    support['passes'] = all(support[k]['choices']>=n and support[k]['groups']>=g
                            for k,(n,g) in zip(('ALL','NOVEL'),limits,strict=True))
    return rows,by_fold,receipt,support


def score(rows,by_fold,seed_fits,audit,index,budget):
    out = []
    for r in rows:
        if not r['eligible']:
            continue
        budget()
        p = model.transfer(r,by_fold[r['fold']],seed_fits,audit) | dict(NATIVE=Fraction(r['native']))
        out.append(r | dict(probabilities={name:str(x) for name,x in p.items()}))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    result = {}
    for i,k in enumerate(('ALL','NOVEL')):
        groups = defaultdict(list)
        for r in out:
            if k=='ALL' or r['novel']:
                groups[r['group']].append({name:Fraction(x) for name,x in r['probabilities'].items()})
        result[k] = {}
        for a,b in CONTRASTS:
            data = []
            for group,rs in sorted(groups.items()):
                ratios = [r[a]/r[b] for r in rs]
                value = fsum(log2(x.numerator)-log2(x.denominator) for x in ratios)
                data.append(dict(group=group,glyphs=len(rs),gain_bits=value))
            c = bootstrap(data,1611000+10*index+i)
            c['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs'] < -1e-10 for r in data)
            result[k][a+'_'+b] = c | dict(groups=data)
    return dict(scored=out,contrasts=result)


def decision(views):
    mismatch,compatible = [],[]
    for v in views.values():
        for q in v['contrasts'].values():
            for seed in SEEDS:
                n,s,g = (q[k]['summary'] for k in ('NATIVE_'+seed,'NATIVE_SHAPE',seed+'_SHAPE'))
                mismatch.append(min(n['mean'],s['mean'])>.05 and min(n['low'],s['low'])>1e-10)
                compatible.append(g['mean']>.02 and g['low']>1e-10 and n['high']<=.03)
    if all(mismatch):
        return 'FIXED_COPY_GENERATOR_LOCAL_CONTEXT_MISMATCH'
    if all(compatible):
        return 'FIXED_COPY_GENERATOR_LOCAL_CONTEXT_COMPATIBLE_AT_MARGIN'
    return 'UNRESOLVED_FIXED_COPY_LOCAL_CONTEXT_TRANSFER'


def evaluate(saved,raw,g19,g55,split,folds,audit,budget,checkpoint,owned=False,minimum=5,
             limits=((100,12),(30,8))):
    assert owned or saved['outcome']=='IMMEDIATE_CONTEXT_SUFFICIENT_AT_MARGIN'
    generator = {name:generated(text,None if owned else n,budget)
                 for name,text,n in zip(SEEDS,(g19,g55),(10823,10468),strict=True)}
    seed_fits = {name:v[0] for name,v in generator.items()}
    entries,policies = convert.parse_records(raw,split,folds,audit,budget,owned)
    assert saved['source_policy_counts']==policies
    frames = prior.prior.project(entries,budget,owned)
    prepared = {}
    for v,frame in frames.items():
        assert frame[1]==saved['original_lines'][v]
        prepared[v] = prepare(frame,saved['views'][v]['scored'],seed_fits,budget,minimum,limits)
    support = {v:x[3] for v,x in prepared.items()}
    checkpoint(dict(stage='GENERATOR_CONTEXT_SUPPORT',support=support,generation={n:d[1] for n,d in generator.items()}))
    output = dict(support=support,generation={n:dict(stats=d[1],identities=d[2]) for n,d in generator.items()},
                  choices={v:x[0] for v,x in prepared.items()},original_lines=saved['original_lines'],
                  source_policy_counts=policies)
    if not all(s['passes'] for s in support.values()):
        return output | dict(outcome='UNASSESSABLE_GENERATOR_CONTEXT_COMMON_SUPPORT')
    views = {}
    for i,(v,(rows,fits,receipt,_)) in enumerate(prepared.items()):
        views[v] = score(rows,fits,seed_fits,audit,i,budget) | dict(training=receipt)
        checkpoint(dict(stage='GENERATOR_CONTEXT_VIEW_COMPLETE',view=v))
    return output | dict(outcome=decision(views),views=views)


def fixture():
    old,raw,split,folds = prior.fixture()
    noop = lambda *args:None
    saved = prior.evaluate(json.loads(encode(old)),raw,split,folds,False,noop,noop,True,((1,1),(1,1)))
    return saved,raw,split,folds


def generated_file(path,digest):
    raw = (ROOT/path).read_bytes()
    assert len(raw)<2*1024**2 and sha256(raw).hexdigest()==digest
    return raw


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p,q,a,b = folder+'/invented.json.gz',folder+'/words.jsonl.gz',folder+'/g19.txt',folder+'/g55.txt'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        r = prior.prior.model.observe('oabecy','BODY')
        n = model.fit([r])
        assert model.transfer(r,n,{'copy':n})['copy']==model.probability(model.odds(r,n[1],True))
        assert model.transfer(r,n,{'copy':model.fit([])})['copy']==model.transfer(r,n,{})['SHAPE']
        saved,raw,split,folds = fixture()
        base.write(p,saved,True)
        for path,content in ((q,gzip.compress(raw,mtime=0)),
                             (a,b'a oabecy oabecy oabecy\n'),
                             (b,b'a ocbeay ocbeay ocbeay\n')):
            with (ROOT/path).open('xb') as stream:
                stream.write(content)
        noop = lambda *args:None
        for audit in (False,True):
            inputs = (prior.prior.read_archive(p,base.sha(p),False),prior.prior.read_archive(q,base.sha(q),True),
                      generated_file(a,base.sha(a)),generated_file(b,base.sha(b)))
            result = evaluate(*inputs,split,folds,audit,noop,noop,True,0,((1,1),(1,1)))
            assert all(v['NOVEL']['choices']==2 for v in result['support'].values())
            assert result['generation']['COPY19']['stats']['retained']==3
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refusal = evaluate(*inputs,split,folds,False,noop,noop,True,100,((1,1),(1,1)))
        assert refusal['outcome']=='UNASSESSABLE_GENERATOR_CONTEXT_COMMON_SUPPORT'
        checks = dict(status='PASS',actual_gzip_json_jsonl_and_utf8=True, exact_native_marginal_odds=True,
                      same_source_and_no_context_controls=True, archived_native_near_reproduced=True,
                      common_exposure_refusal=True, complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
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
    for path in (REG,PROTOCOL,'tools/E1611.py','src/statistics/generator_context_transfer.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    closure = base.load('data/metadata/E1607_closure.json')
    assert closure['audit']=='PASS' and closure['passes_remaining']==0
    assert all(closure['artifacts'][p]==h for p,h in ARCHIVE[phase].items())
    provenance = base.load('results/E027/v1/provenance.json')
    assert all(provenance[p]==h for p,h in GENERATED.items())
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES[phase],role='TRAIN_AND_FIXED_SYNTHETIC'))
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
                inputs.append(generated_file(path,digest) if path in GENERATED else
                              prior.prior.read_archive(path,digest,path in prior.prior.SOURCE))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            role = prior.prior.prior.prior.previous
            result = evaluate(*inputs,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),consumed=consumed,
                   remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
