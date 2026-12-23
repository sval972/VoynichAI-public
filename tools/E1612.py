"""Compare native and generated context coverage at identical shape budgets."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import context_coverage as model
from src.statistics.internal_sign_orientation import ALPHABET,observe
from tools import E1611 as prior
from tools.E1595 import read_archive
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,convert = prior.base,prior.encode,prior.convert
OUT = 'results/E1612'
REG = 'data/metadata/E1612_registration.json'
PROTOCOL = 'experiments/E1612_CONTEXT_COVERAGE_PROTOCOL.md'
OLD = {
    'producer': {'results/E1611/producer.json.gz':
                 '28eac382bf6efe5feea34efa037696ef73505d5b82a9f47f6dc49fe1cb0d59de'},
    'auditor': {'results/E1611/auditor_candidate.json.gz':
                '4751eb29d9f089ad77d31cc3aeabaf9dbd574e1f2009623b7aa3acd1b6d05fed'},
}
CONVERTED = prior.prior.prior.SOURCE
SOURCES = {phase:files | CONVERTED | prior.GENERATED for phase,files in OLD.items()}
SEEDS = prior.SEEDS


def generator_inventory(text,verified,budget):
    rows,identities,stats = [],[],Counter()
    lines = text.decode('utf-8').splitlines()
    for i,line in enumerate(lines,1):
        budget()
        words = line.split()
        stats['words'] += len(words)
        before = len(rows)
        if len(words)<3:
            stats['short_lines'] += 1
        else:
            tail = words[1:]
            for j,w in enumerate(tail):
                if len(w)>=6 and not set(w)-set(ALPHABET):
                    role = 'FIRST' if j==0 else 'LAST' if j==len(tail)-1 else 'BODY'
                    rows.append(observe(w,role))
        identities.append(dict(line=i,words=len(words),sha256=sha256(encode(words)).hexdigest(),
                               retained_words=len(rows)-before))
    assert verified['stats']==dict(lines=len(lines),retained=len(rows),**dict(stats))
    assert verified['identities']==identities
    return model.fit(rows)


def project(frame,choices,gen,threshold,audit,budget,limits,original_minimum):
    tokens,_,_ = frame
    fits,known = {},{}
    for fold in sorted({r['fold'] for r in tokens}):
        training = [r for r in tokens if r['fold']!=fold]
        fits[fold] = model.fit(r for r in training if len(r['word'])>=6)
        known[fold] = {r['word'] for r in training}
    expected = {(r['locus'],r['position']):r for r in tokens if len(r['word'])>=6 and r['different']}
    assert len(expected)==len(choices)
    ledger = []
    for r in choices:
        budget()
        source = expected.pop((r['locus'],r['position']))
        assert encode({k:source[k] for k in ('page','group','fold','word','swapped','contexts','letters')})==encode(
            {k:r[k] for k in ('page','group','fold','word','swapped','contexts','letters')})
        fold = r['fold']
        assert r['novel'] is (r['word'] not in known[fold] and r['swapped'] not in known[fold])
        inventory = {k:model.inventory(r['contexts'],v) for k,v in dict(NATIVE=fits[fold],**gen).items()}
        for k,(_,a,b,_) in inventory.items():
            assert r['exposures'][k]==[a,b]
        assert r['eligible'] is all(min(v[1:3])>=original_minimum for v in inventory.values())
        m = min(v[0] for v in inventory.values())
        probabilities = {k:str(model.coverage(*counts,m,threshold,audit)) for k,counts in inventory.items()}
        ledger.append({k:r[k] for k in ('locus','page','group','fold','position','novel','contexts')}
                      | dict(budget=m,inventories=inventory,matched_probabilities=probabilities))
    assert not expected
    support = dict(original_choices=len(ledger),zero_budget=sum(r['budget']==0 for r in ledger),
                   below_threshold_budget=sum(r['budget']<threshold for r in ledger))
    for k in ('ALL','NOVEL'):
        retained = [r for r in ledger if r['budget']>=threshold and (k=='ALL' or r['novel'])]
        support[k] = dict(choices=len(retained),groups=len({r['group'] for r in retained}))
    support['passes'] = all(support[k]['choices']>=n and support[k]['groups']>=g
                            for k,(n,g) in zip(('ALL','NOVEL'),limits,strict=True))
    return ledger,support


def score(ledger,audit,index):
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    output = {}
    for i,cohort in enumerate(('ALL','NOVEL')):
        by_group = defaultdict(list)
        for r in ledger:
            if cohort=='ALL' or r['novel']:
                by_group[r['group']].append(r)
        rates = {}
        for group,rows in sorted(by_group.items()):
            rates[group] = {k:sum(Fraction(r['matched_probabilities'][k]) for r in rows)/len(rows)
                            for k in ('NATIVE',*SEEDS)}
        contrasts = {}
        for seed in SEEDS:
            diffs = {g:p['NATIVE']-p[seed] for g,p in rates.items()}
            values = [dict(group=g,glyphs=1,gain_bits=float(v)) for g,v in diffs.items()]
            c = bootstrap(values,1612000+10*index+i)
            c['summary']['negative_groups'] = sum(v<0 for v in diffs.values())
            contrasts[seed] = c
        output[cohort] = dict(rates={g:{k:str(p) for k,p in row.items()} for g,row in rates.items()},
                              mean_rates={k:str(sum(p[k] for p in rates.values())/len(rates))
                                          for k in ('NATIVE',*SEEDS)},contrasts=contrasts)
    return output


def decision(views):
    summaries = [r['summary'] for view in views.values() for cell in view.values() for r in cell['contrasts'].values()]
    if all(s['low']>.05 for s in summaries):
        return 'NATIVE_CONTEXT_COVERAGE_ADVANTAGE_AT_MATCHED_BUDGET'
    if all(s['high']<-.05 for s in summaries):
        return 'COPY_CONTEXT_COVERAGE_ADVANTAGE_AT_MATCHED_BUDGET'
    if all(s['low']>-.02 and s['high']<.02 for s in summaries):
        return 'CONTEXT_COVERAGE_SIMILAR_AT_MATCHED_BUDGET'
    return 'UNRESOLVED_MATCHED_CONTEXT_COVERAGE'


def evaluate(saved,raw,g19,g55,split,folds,audit,budget,checkpoint,owned=False,threshold=5,
             limits=((100,12),(30,8)),original_minimum=5):
    assert owned or saved['outcome']=='UNRESOLVED_FIXED_COPY_LOCAL_CONTEXT_TRANSFER'
    gen = {k:generator_inventory(text,saved['generation'][k],budget) for k,text in zip(SEEDS,(g19,g55),strict=True)}
    entries,policy = convert.parse_records(raw,split,folds,audit,budget,owned)
    assert saved['source_policy_counts']==policy
    frames = prior.prior.prior.project(entries,budget,owned)
    results = {}
    for v,frame in frames.items():
        assert frame[1]==saved['original_lines'][v]
        results[v] = project(frame,saved['choices'][v],gen,threshold,audit,budget,limits,original_minimum)
    support = {k:r[1] for k,r in results.items()}
    checkpoint(dict(stage='MATCHED_CONTEXT_COVERAGE_SUPPORT',support=support))
    output = dict(support=support,rows={k:r[0] for k,r in results.items()},original_lines=saved['original_lines'],
                  generation=saved['generation'],source_policy_counts=policy)
    if not all(s['passes'] for s in support.values()):
        return output | dict(outcome='UNASSESSABLE_MATCHED_CONTEXT_COVERAGE_SUPPORT')
    views = {v:score(rows,audit,i) for i,(v,(rows,_)) in enumerate(results.items())}
    return output | dict(outcome=decision(views),views=views)


def qualify():
    n_checked = 0
    for n in range(1,8):
        for a in range(n+1):
            for b in range(n+1):
                for j in range(max(0,a+b-n),min(a,b)+1):
                    x = set(range(a))
                    y = set(range(j)) | set(range(a,a+b-j))
                    for m in range(n+1):
                        samples = list(map(set,combinations(range(n),m)))
                        for t in (1,2,5):
                            actual = Fraction(sum(len(s & x)>=t and len(s & y)>=t for s in samples),len(samples))
                            assert model.coverage(n,a,b,j,m,t)==model.coverage(n,a,b,j,m,t,True)==actual
                            n_checked += 1
    return n_checked


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p,q,a,b = folder+'/invented.json.gz',folder+'/words.jsonl.gz',folder+'/g19.txt',folder+'/g55.txt'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        n = qualify()
        source,raw,split,folds = prior.fixture()
        g19 = b'a oabecy oabecy oabecy\na oaee cy oabecy\n'
        g55 = b'a ocbeay ocbeay ocbeay\na oaee cy ocbeay\n'
        noop = lambda *args:None
        saved = prior.evaluate(json.loads(encode(source)),raw,g19,g55,split,folds,False,noop,noop,True,0,((1,1),(1,1)))
        base.write(p,saved,True)
        for path,content in ((q,gzip.compress(raw,mtime=0)),(a,g19),(b,g55)):
            with (ROOT/path).open('xb') as stream:
                stream.write(content)
        for audit in (False,True):
            inputs = (read_archive(p,base.sha(p),False),read_archive(q,base.sha(q),True),
                      prior.generated_file(a,base.sha(a)),prior.generated_file(b,base.sha(b)))
            result = evaluate(*inputs,split,folds,audit,noop,noop,True,1,((1,1),(1,1)),0)
            assert 'views' in result and all(s['zero_budget']>=0 for s in result['support'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(*inputs,split,folds,False,noop,noop,True,5,((1,1),(1,1)),0)
        assert refused['outcome']=='UNASSESSABLE_MATCHED_CONTEXT_COVERAGE_SUPPORT'
        checks = dict(status='PASS', exact_exhaustive_probabilities=n, both_deficit_enumerations=True,
                      actual_three_formats=True, archived_exposure_reproduced=True, zero_and_low_budget_refusal=True,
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
    for path in (REG,PROTOCOL,'tools/E1612.py','src/statistics/context_coverage.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    closure = base.load('data/metadata/E1611_closure.json')
    assert closure['audit']=='PASS' and closure['passes_remaining']==0
    assert all(closure['artifacts'][p]==h for p,h in OLD[phase].items())
    assert all(base.load('results/E027/v1/provenance.json')[p]==h for p,h in prior.GENERATED.items())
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
                inputs.append(prior.generated_file(path,digest) if path in prior.GENERATED else
                              read_archive(path,digest,path in CONVERTED))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            role = prior.prior.prior.prior.prior.previous
            result = evaluate(*inputs,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),consumed=consumed,
                   remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
