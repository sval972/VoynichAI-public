"""Transport the conditional stretch tail within the standing reused EVA scope."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1614 as adapter, E1653 as prior

base, encode, edits = prior.base,prior.encode,prior.edits
working_set, finalize = prior.working_set,prior.finalize
scope, TAG = adapter.scope,adapter.TAG
OUT = 'results/E1654'
REG = 'data/metadata/E1654_registration.json'
AUTH = 'data/metadata/E1654_standing_authority_application.json'
PROTOCOL = 'experiments/E1654_STRETCH_TAIL_VAL_PROTOCOL.md'
TRAIN = {
    'producer':{'results/E1653/producer.json.gz':'d48c576e6e5e831d7070b9341b179a812794b4d3ae42ca7d211170baf1f41a1b'},
    'auditor':{'results/E1653/auditor_candidate.json.gz':'e9c5412459f77acefbeaadeb91ef564fc0db2efa83e8a67e1ab8c26d26afc4b4'},
}


def train(saved,grant,split,audit,budget,owned=False):
    assert saved['outcome']=='STRETCH_TAIL_CHAIN' and set(saved['views'])==set(adapter.VIEWS)
    prepared,receipt = {},{}
    for v in adapter.VIEWS:
        words = saved['views'][v]['words']
        if not owned:
            assert len(words)=={'ZL_EVA':5000,'IT_EVA':12676}[v]
        hist = defaultdict(Counter)
        known = set()
        groups = set()
        ids = set()
        for r in words:
            budget()
            g,site = r['group'],(r['locus'],r['position'])
            assert split[g]['split']=='train' and g not in grant['groups'] and r['page'] in split[g]['pages']
            assert site not in ids and r['role'] in ('FIRST','BODY','LAST')
            ids.add(site)
            groups.add(g)
            raw = r['mask']
            assert all(x in (0,1) for x in raw) and len(raw)==r['length']
            reconstructed = ''.join('i' if x else 'a' for x in raw)
            _,k,n = prior.observed(reconstructed,audit)
            assert k==r['occupied'] and n==r['stretches']
            hist[r['role'],r['length'],k][n] += 1
            known.add(r['word_sha256'])
        cells = {}
        for role,length in sorted({k[:2] for k in hist}):
            budget()
            for k in range(length+1):
                cells[role,length,k] = prior.fit_cell(length,k,hist[role,length,k],audit)
        assert sum(sum(c.values()) for c in hist.values())==len(words)
        prepared[v] = cells,known
        receipt[v] = dict(words=len(words),groups=sorted(groups),
                          counts=[[k,dict(sorted(c.items()))] for k,c in sorted(hist.items())])
    return prepared,receipt


def project(read,grant,split,audit,budget,checkpoint,owned):
    result = {}
    for v in adapter.VIEWS:
        lines = adapter.ledger(read(scope.val_path(v)),grant,split,audit)
        rows,identities,all_words,excluded = [],[],0,0
        for row in lines:
            budget()
            assert row['analysis_role']=='validation'
            words = row['tail'].split(' ')
            ident = {k:row[k] for k in ('locus','page','group','source_index','analysis_role')}
            identities.append(ident | dict(words=len(words),tail_sha256=sha256(encode(words)).hexdigest()))
            all_words += len(words)
            for i,w in enumerate(words,1):
                if not re.fullmatch('[a-z]+',w):
                    excluded += 1
                    continue
                role = 'FIRST' if i==1 else 'LAST' if i==len(words) else 'BODY'
                bits,k,r = prior.observed(w,audit)
                rows.append(ident | dict(position=i,role=role,length=len(bits),occupied=k,stretches=r,
                                         word_sha256=edits.word_hash(w),informative=r>=2 and min(k,len(bits)-k+1)>=3))
        groups = len({d['group'] for d in lines})
        if not owned:
            l,n,_,g = adapter.EXPECTED[v]
            assert (len(lines),all_words,groups)==(l,n,g)
        result[v] = dict(identities=identities,rows=rows,excluded_words=excluded,words=all_words,groups=groups)
        checkpoint(dict(stage='REUSED_VAL_PROJECTED',view=v,lines=len(lines),words=all_words,excluded=excluded,role=TAG))
    return result


def evaluate(prepared,fit_receipt,read,grant,split,audit,budget,checkpoint,owned=False,limits=(35,10)):
    views = project(read,grant,split,audit,budget,checkpoint,owned)
    for v,d in views.items():
        d['support'] = prior.gate(d['rows'],limits)
    checkpoint(dict(stage='REUSED_VAL_STRETCH_SUPPORT',views={v:d['support'] for v,d in views.items()},role=TAG))
    out = dict(role=TAG,views=views,train_fit=fit_receipt)
    if not all(d['support']['passes'] for d in views.values()):
        return out | dict(outcome='UNASSESSABLE_REUSED_STRETCH_TAIL_SUPPORT')
    for i,(v,d) in enumerate(views.items()):
        cells,known = prepared[v]
        scores,novel = [],[]
        groups = defaultdict(list)
        fallback = {}
        for r in d['rows']:
            if not r['informative']:
                continue
            budget()
            k = r['role'],r['length'],r['occupied']
            if k not in cells and k not in fallback:
                fallback[k] = prior.fit_cell(k[1],k[2],Counter(),audit)
            types,laws,p1,t = cells[k] if k in cells else fallback[k]
            assert p1 is not None
            n = r['stretches']
            gap = (laws['CHAIN'][n]-laws['ONE'][n])/prior.LN2
            groups[r['group']].append(gap)
            if r['word_sha256'] not in known:
                novel.append(gap)
            scores.append(dict(locus=r['locus'],position=r['position'],group=r['group'],p1_exact=p1,
                               log_factor=t,conditional_gain=gap,unseen_cell=k not in cells))
        fn = base.reference_bootstrap if audit else base.bootstrap
        boot = fn([dict(group=g,glyphs=len(p),gain_bits=fsum(p)) for g,p in sorted(groups.items())],1654000+i)
        boot['summary']['negative_groups'] = sum(fsum(p)/len(p)<-1e-10 for p in groups.values())
        d.update(scores=scores,primary=boot,novel=dict(n=len(novel),pooled=fsum(novel)/len(novel) if novel else None))
    result = [d['primary']['summary'] for d in views.values()]
    outcome = ('TRANSPORTED_STRETCH_TAIL_CHAIN' if all(d['mean']>.05 and d['low']>1e-10 for d in result) else
               'TRANSPORTED_STRETCH_TAIL_ONE' if all(d['mean']<-.05 and d['high']<-1e-10 for d in result) else
               'UNRESOLVED_REUSED_STRETCH_TAIL')
    return out | dict(outcome=outcome)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(protected_payload_reads=0))
    try:
        adapter.qualify_scope()
        raw,split,folds = prior.fixture()
        noop = lambda *args:None
        saved = prior.evaluate(raw,split,folds,False,noop,noop,True,(1,1))
        saved['outcome'] = 'STRETCH_TAIL_CHAIN'
        p = folder+'/invented_train.json.gz'
        with (ROOT/p).open('xb') as f:
            f.write(gzip.compress(encode(saved),mtime=0))
        group,page = 'ownedval','f8r'
        split[group] = dict(split='validation',pages=[page])
        grant = dict(groups=[group],pages=[page])
        items = [dict(source_index=1,locus=page+'.1',index=i,page=page,group=group,base=list(w),
                      role='UNUSED',q=False,y='UNUSED',excluded=False,analysis_role='validation')
                 for i,w in enumerate(('iaiaia','iaieia','aeaeae','aaaaaa'),1)]
        data = b''.join((json.dumps(x,separators=(',',':'))+'\n').encode() for x in items)
        paths = {}
        for v in adapter.VIEWS:
            paths[scope.val_path(v)] = folder+'/'+v+'.jsonl.gz'
            with (ROOT/paths[scope.val_path(v)]).open('xb') as f:
                f.write(gzip.compress(data,mtime=0))
        get = lambda k:scope.transport.read_once(paths[k],base.sha(paths[k]))
        for audit in (False,True):
            fitted,report = train(json.loads(edits.archive.read_once(p,base.sha(p),cap=16*1024**2)),grant,split,audit,noop,True)
            r = evaluate(fitted,report,get,grant,split,audit,noop,noop,True,(1,1))
            assert r['role']==TAG and all(d['support']['passes'] for d in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
            wrong = data.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":[',b'"base":INVALID[',1)
            try:
                adapter.ledger(wrong,grant,split,audit)
            except (ValueError,AssertionError) as error:
                assert not isinstance(error,json.JSONDecodeError)
            else:
                raise AssertionError('Out-of-scope spelling decoded')
        r = evaluate(fitted,report,get,grant,split,False,noop,noop,True)
        assert r['outcome']=='UNASSESSABLE_REUSED_STRETCH_TAIL_SUPPORT'
        checks = dict(status='PASS',protected_payload_reads=0,exact_standing_scope=True,train_before_query=True,
                      actual_json_and_json_lines=True,role_before_spelling=True,
                      support_refusal=True,complete_candidate=True,maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),protected_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = base.load(REG),base.load(adapter.GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg['train_sources']==TRAIN and reg['role']==TAG
    assert auth['question_item_id']==grant['question_item_id']
    assert auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha('tools/E1654.py')
    assert not set(reg['bindings']).intersection(grant['sources'])
    assert not any(p in reg['bindings'] for t in TRAIN.values() for p in t)
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,AUTH,PROTOCOL,'tools/E1654.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    allowed = grant['sources']
    split = base.load(scope.SPLIT)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=allowed,train_sources=TRAIN[phase],role=TAG))
    start,peak,consumed = time.monotonic(),0,[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak<512*1024**2, 'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal, (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def log_pass(path,digest,role):
                budget()
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            path,digest = next(iter(TRAIN[phase].items()))
            log_pass(path,digest,'DERIVED_TRAIN')
            fitted,receipt = train(json.loads(edits.archive.read_once(path,digest,cap=16*1024**2)),grant,split,audit,budget)
            checkpoint(dict(stage='FULL_TRAIN_FIT_COMPLETE',fit_sha256=sha256(encode(receipt)).hexdigest()))
            def read(path):
                assert path in allowed
                log_pass(path,allowed[path],TAG)
                return scope.transport.read_once(path,allowed[path])
            result = evaluate(fitted,receipt,read,grant,split,audit,budget,checkpoint)
            assert set(consumed)==set(TRAIN[phase]) | set(allowed)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),role=TAG,
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
