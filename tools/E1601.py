"""Predict original arrangements against matched within-page spelling exchanges."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, isclose
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import page_family_exchange as model
from tools import E1599 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base, encode, convert = prior.base, prior.encode, prior.convert
OUT = 'results/E1601'
REG = 'data/metadata/E1601_registration.json'
PROTOCOL = 'experiments/E1601_FAMILY_EXCHANGE_PROTOCOL.md'
SOURCE = prior.SOURCE
STRATA = ('LOCAL_ONLY','LINE_ONLY','OTHER')
CONTRASTS = (('LOCAL','LINE'),('LOCAL','FLAT'),('LINE','FLAT'))


def shape(local, line):
    return 'LOCAL_ONLY' if line==0 else 'LINE_ONLY' if local==0 else 'OTHER'


def project(pages, identities, audit, budget):
    folds = {r['group']:r['fold'] for r in identities}
    groups, receipt = defaultdict(list), []
    for name, (group,page) in pages.items():
        budget()
        nominal, examples = model.exchanges(page,audit,budget)
        rows = []
        for a,b,local,line in examples:
            words = [page['vocabulary'][i] for i in (a,b)]
            rows.append(dict(word_sha256=[sha256(w.encode()).hexdigest() for w in words],
                             local=local,line=line,stratum=shape(local,line)))
        groups[group].extend(rows)
        receipt.append(dict(page=name,group=group,fold=folds[group],nominal=nominal,
                            no_contrast=nominal-len(rows),rows=rows))
    assert set(groups)==set(folds)
    return dict(sorted(groups.items())),folds,receipt


def support(groups, limits):
    support = {}
    for label in ('ALL',*STRATA):
        counts = [sum(label=='ALL' or r['stratum']==label for r in rows) for rows in groups.values()]
        support[label] = dict(events=sum(counts),groups=sum(n>0 for n in counts))
    passes = all(support[name]['events']>=n and support[name]['groups']>=g
                 for name,(n,g) in zip(('ALL','LOCAL_ONLY','LINE_ONLY'),limits,strict=True))
    return support | dict(passes=passes)


def weights(groups, folds, query_fold, field):
    samples = []
    for group,rows in groups.items():
        if folds[group]!=query_fold and rows:
            for delta,n in sorted(Counter(row[field] for row in rows).items()):
                samples.append((delta,n/len(rows)))
    return samples


def gains(groups, folds, audit, seed):
    estimates = {}
    for f in sorted(set(folds.values())):
        estimates[str(f)] = {law:model.fit(weights(groups,folds,f,law.lower())) for law in ('LOCAL','LINE')}
        estimates[str(f)]['FLAT'] = 0.
    records = []
    for group, rows in groups.items():
        fit = estimates[str(folds[group])]
        for row in rows:
            scores = {law:model.log_score(row.get(law.lower(),0),fit[law]) for law in model.LAWS}
            records.append(dict(group=group,stratum=row['stratum'],scores=scores))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    result = {}
    for label in ('ALL',*STRATA):
        by_group = defaultdict(list)
        for row in records:
            if label=='ALL' or row['stratum']==label:
                by_group[row['group']].append(row['scores'])
        result[label] = {}
        if not by_group:
            continue
        for a,b in CONTRASTS:
            paired = [dict(group=g,glyphs=len(rs),gain_bits=fsum(r[a]-r[b] for r in rs))
                      for g,rs in sorted(by_group.items())]
            c = bootstrap(paired,seed)
            c['summary']['negative_groups'] = sum(x['gain_bits']/x['glyphs'] < -1e-10 for x in paired)
            result[label][a+'_'+b] = c | dict(groups=paired)
    return dict(fits=estimates,contrasts=result)


def decision(results):
    for law in model.LAWS:
        tests = []
        for view in results.values():
            for a,b in CONTRASTS:
                if law in (a,b):
                    s = view['contrasts']['ALL'][a+'_'+b]['summary']
                    mean,low = (s['mean'],s['low']) if law==a else (-s['mean'],-s['high'])
                    tests.append(mean>.01 and low>1e-10)
        if all(tests):
            return law+'_FAMILY_PLACEMENT_FAVORED'
    return 'UNRESOLVED_FAMILY_PLACEMENT'


def evaluate(raw, split, folds, audit, budget, checkpoint, owned=False, limits=((60,12),(12,6),(12,6))):
    entries, policies = convert.parse_records(raw,split,folds,audit,budget,owned)
    geometry, identity, pages, readiness = {},{},{},{}
    for view in convert.VIEWS:
        maps, identity[view] = prior.collect(entries,view,audit,budget,owned)
        groups, role_folds, pages[view] = project(maps,identity[view],audit,budget)
        geometry[view] = groups,role_folds
        readiness[view] = support(groups,limits) | dict(nominal=sum(p['nominal'] for p in pages[view]))
    output = dict(readiness=readiness,identities=identity,page_exchanges=pages,source_policy_counts=policies)
    checkpoint(dict(stage='FAMILY_EXCHANGE_SUPPORT',readiness=readiness))
    if not all(r['passes'] for r in readiness.values()):
        return output | dict(outcome='UNASSESSABLE_FAMILY_EXCHANGE_SUPPORT')
    results = {}
    for i,(view,(groups,role_folds)) in enumerate(geometry.items()):
        budget()
        results[view] = gains(groups,role_folds,audit,1601000+i)
        checkpoint(dict(stage='FAMILY_EXCHANGE_VIEW_COMPLETE',view=view,fits=results[view]['fits']))
    return output | dict(outcome=decision(results),views=results)


def cases():
    # On the recto both lines carry c, but only one has a adjacent to c.
    # On the verso c occurs only on the line with a and is never adjacent to a.
    return {
        'r': (['zzz','ab','ac','vv','yyy'], ['zzz','xx','vv','ac','yyy']),
        'v': (['zzz','ab','vv','ac','yyy'], ['zzz','xx','vv','tt','yyy']),
    }


def fixture():
    raw, split, folds = prior.fixture()
    records = []
    codes = dict(zip('abcxtvyz',('A1','A2','A3','A4','A5','A6','A7','A8'),strict=True))
    for line in raw.splitlines():
        row = json.loads(line)
        if not row['locus_id'].endswith('.1'):
            continue
        group = row['folio_group']
        split[group]['pages'] = [group+side for side in cases()]
        for side,tails in cases().items():
            for i,tail in enumerate(tails,1):
                words = ['a',*tail]
                units = [[codes[c] for c in w] for w in words]
                spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(seq)] for seq in units]
                records.append(row | dict(locus_id=f'{group}{side}.{i}',tokens=words,units=units,spans=spans))
    return b''.join(map(encode,records)),split,folds


def qualify():
    for side,tails in cases().items():
        units = {w:tuple(w) for ws in tails for w in ws}
        page = prior.model.prepare(tails,units,False,lambda:None)
        a,b = (page['vocabulary'].index(w) for w in ('ab','xx'))
        production = model.exchanges(page,False,lambda:None)
        assert production == model.exchanges(page,True,lambda:None)
        assert (a,b,*((1,0) if side=='r' else (0,1))) in production[1]
    assert model.fit([(1,1)])==model.CAP and model.fit([(-1,1)])==0
    beta = model.fit([(1,2),(-1,1)])
    assert isclose(model.logistic(beta),2/3,abs_tol=1e-15)
    for d in (-1000,-2,0,2,1000):
        assert isclose(2**model.log_score(d,beta)+2**model.log_score(-d,beta),1,abs_tol=1e-15)
    return dict(exchange_replay=True, both_diagnostic_strata=True, normalized_conditional_probabilities=True,
                exact_fit_boundary_and_interior=True)


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p = folder+'/invented.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        checks = qualify()
        raw, split, folds = fixture()
        with (ROOT/p).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            data = prior.prior.prior.prior.read_archive(p,base.sha(p),True)
            r = evaluate(data,split,folds,audit,noop,noop,True,((1,1),(1,1),(1,1)))
            assert 'views' in r and all(len(v['fits'])==len(set(folds.values())) for v in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        r = evaluate(raw,split,folds,False,noop,noop,True)
        assert r['outcome']=='UNASSESSABLE_FAMILY_EXCHANGE_SUPPORT' and 'views' not in r
        toy = {'a':[dict(local=1)],'b':[dict(local=-1)]}
        assert weights(toy,dict(a=1,b=2),1,'local')==[(-1,1.)]
        checks.update(status='PASS', actual_gzip_json_lines=True, complete_candidate=True,
                      off_fold_isolation=True, support_refusal=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1601.py','src/statistics/page_family_exchange.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start, peak, consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = prior.prior.prior.prior.read_archive(p,digest,True)
            role = prior.prior.previous
            result = evaluate(raw,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()
