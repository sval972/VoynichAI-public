"""Transport the complete-word clock factor under the exact reused EVA grant."""
from collections import Counter, defaultdict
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
from tools import E1717 as swap, E1708 as authorized

whole = swap.whole
base,page,edits,encode = swap.base,swap.page,swap.edits,swap.encode
adapter,scope,setup = authorized.adapter,authorized.scope,authorized.setup
SOURCE = swap.SOURCE
OUT = 'results/E1718'
REG = 'data/metadata/E1718_registration.json'
AUTH = 'data/metadata/E1718_standing_authority_application.json'
PROTOCOL = 'experiments/E1718_REUSED_CLOCK_FACTOR_TRANSPORT_PROTOCOL.md'
NEXT = 'experiments/20261107_POST_E1718_TRAIN_PRESELECTION.md'
CODE = 'tools/E1718.py'
TAG = authorized.TAG
PANELS = {'FULL':(500,12),'CLASS':(200,12),'NOVEL':(80,10),'NOVEL_CLASS':(60,10)}
CONTRASTS = ((1,0),(1,3),(2,0),(3,0))


def fit_train(raw,split,folds,grant,audit,budget,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    fits,details = {},{}
    for v in adapter.VIEWS:
        rows = whole.project(entries[v],audit,budget)
        groups = sorted({r['group'] for r in rows})
        assert not (set(groups)&set(grant['groups']))
        assert all(split[g]['split']=='train' for g in groups)
        eta,nested = whole.fit_eta(rows,audit,budget)
        specs = {k:swap.initialize(s) for k,s in whole.word_model(rows,audit,True).items()}
        typed = whole.fit_class(rows,audit,budget)
        stock = {r['word'] for r in rows}
        fits[v] = dict(base=specs,eta=eta,stock=stock,**{'class':typed})
        details[v] = dict(words=len(rows),groups=groups,eta=eta,nested=nested,clock=typed['clock'],
                          class_mass={k:s['class_mass'] for k,s in specs.items()},
                          word_stock_sha=sha256(encode(sorted(map(edits.word_hash,stock)))).hexdigest())
    return fits,dict(source_policy_counts=policy,views=details)


def project(lines,receipts,audit):
    order = {r['locus']:r['source_index'] for r in receipts['lines']}
    result = []
    for l,(g,p,words) in sorted(lines.items(),key=lambda x:(x[1][1],order[x[0]])):
        for i,w in enumerate(words,1):
            assert w and not set(w)-set(whole.ALPHABET)
            result.append(dict(locus=l,page=p,group=g,i=i,role=whole.prior.prefix.role(i,len(words)+1),
                               word=w,kind=whole.typed(w,audit),source_index=order[l]))
    return result


def measure(rows,fit,seed,audit,budget):
    past,counts = Counter(),defaultdict(Counter)
    tables = {k:defaultdict(list) for k in PANELS}
    factor_tables = {k:defaultdict(list) for k in ('CLASS','NOVEL_CLASS')}
    ledger = []
    for j,r in enumerate(rows):
        if j%150==0:
            budget()
        p,w = r['page'],r['word']
        eta = fit['eta'] if past[p] else 0.
        history = counts[p][w]/past[p] if past[p] else 0.
        probs,parts = swap.factors(fit,r,audit)
        logs = [log2((1-eta)*q+eta*history) for q in probs]
        if not r['kind']:
            assert logs==[logs[0]]*4 and parts is None
        novel = w not in fit['stock']
        for k,keep in zip(PANELS,(True,bool(r['kind']),novel,novel and bool(r['kind'])),strict=True):
            if keep:
                tables[k][r['group']].append(logs)
        if parts is not None:
            factor_tables['CLASS'][r['group']].append(parts)
            if novel:
                factor_tables['NOVEL_CLASS'][r['group']].append(parts)
        ledger.append(dict(group=r['group'],page=p,locus=r['locus'],source_index=r['source_index'],
                           index=r['i'],role=r['role'],kind=bool(r['kind']),novel=novel,
                           word_sha=edits.word_hash(w),bits=logs,fresh=parts))
        past[p] += 1
        counts[p][w] += 1
    boot = base.reference_bootstrap if audit else base.bootstrap
    def summary(data,seed,value):
        r = [dict(group=g,glyphs=len(x),gain_bits=fsum(value(a) for a in x)) for g,x in sorted(data.items())]
        u = boot(r,seed)['summary']
        u['negative_groups'] = sum(x['gain_bits']<-1e-10 for x in r)
        return u
    out = {}
    for i,(k,data) in enumerate(tables.items()):
        n = sum(map(len,data.values()))
        a,b = PANELS[k]
        support = dict(words=n,groups=len(data),passes=n>=a and len(data)>=b)
        out[k] = dict(support=support)
        if support['passes']:
            out[k]['contrasts'] = {swap.MODELS[x]+'-'+swap.MODELS[y]:
                                   summary(data,seed+i,lambda p:p[x]-p[y]) for x,y in CONTRASTS}
            if k in factor_tables:
                x = factor_tables[k]
                out[k]['fresh_factors'] = dict(clock=summary(x,seed+i,lambda q:q[0]),
                    scaffold=summary(x,seed+i,lambda q:q[1]),both=summary(x,seed+i,sum))
    return dict(panels=out,ledger=ledger)


def decision(views):
    x = [r['panels'] for r in views.values()]
    supported = all(p[k]['support']['passes'] for p in x for k in ('FULL','CLASS'))
    recovery = supported and all(
        p[k]['contrasts'][m]['mean']>.03 and p[k]['contrasts'][m]['low']>1e-10 for p in x
        for k in ('FULL','CLASS') for m in ('CLOCK_ONLY-BASE','CLOCK_ONLY-BOTH'))
    novel_support = all(p['NOVEL_CLASS']['support']['passes'] for p in x)
    scaffold = novel_support and all(
        p['NOVEL_CLASS']['fresh_factors']['clock']['low']>1e-10 and
        p['NOVEL_CLASS']['fresh_factors']['scaffold']['high']<-1e-10 and
        p['NOVEL_CLASS']['contrasts']['CLOCK_ONLY-BOTH']['low']>1e-10 for p in x)
    return dict(primary_support=supported,clock_recovery=recovery,novel_support=novel_support,
                scaffold_limited=scaffold,status='REUSED_CLOCK_RECOVERY' if recovery else
                'REUSED_CLOCK_NONPASS' if supported else 'UNASSESSABLE_REUSED_CLOCK_SUPPORT')


def run_once(train_source,protected,grant,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
                ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            p,h = next(iter(train_source.items()))
            mark(p,h,'DERIVED_TRAIN')
            fits,train = fit_train(edits.read_archive(p,h,True),split,folds,grant,audit,budget,owned)
            checkpoint(dict(stage='TRAIN_FIT_COMPLETE',fit_sha=sha256(encode(train)).hexdigest()))
            def read(v):
                path,digest = protected[v]
                mark(path,digest,TAG)
                return scope.transport.read_once(path,digest)
            lines,identities,_ = authorized.transport.query_lines(read,grant,split,audit,budget,checkpoint,owned)
            views = {}
            for i,v in enumerate(adapter.VIEWS):
                rows = project(lines[v],identities[v],audit)
                views[v] = measure(rows,fits[v],1718000+100*i,audit,budget)
                checkpoint(dict(view=v,support={k:q['support'] for k,q in views[v]['panels'].items()},role=TAG))
            flag = decision(views)
            result = dict(outcome=flag['status'],decision=flag,role=TAG,views=views,train=train,identities=identities)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(role=TAG,freeze=freeze,
            error_type=type(error).__name__,error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    swap.qualify()
    setup.layout_metadata()
    p = out+'/invented_train.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for row,split,folds in whole.fixture():
            f.write(encode(row))
    train = {p:base.sha(p)}
    groups = [f'f{200+i}' for i in range(17)]
    pages = [g+side for g in groups for side in ('r','v')]
    grant = dict(groups=groups,pages=pages)
    for g in groups:
        split[g] = dict(split='validation',pages=[g+'r',g+'v'])
    protected = {}
    for v in adapter.VIEWS:
        p = out+'/'+v+'.jsonl.gz'
        with gzip.open(ROOT/p,'xb') as f:
            for row in authorized.transport.transport.fake_query(v,groups):
                j,k = row['source_index'],row['index']
                word = ('daiin' if j%3 else 'dain') if k%3 else 'dalo'
                row['base'] = list(word)
                f.write((json.dumps(row,separators=(',',':'))+'\n').encode())
        protected[v] = p,base.sha(p)
    invalid = b'{"source_index":1,"locus":"f200r.1","index":1,"page":"f200r","group":"outside","base":INVALID}\n'
    for audit in (False,True):
        try:
            adapter.ledger(invalid,grant,split,audit)
        except (ValueError,AssertionError) as error:
            assert not isinstance(error,json.JSONDecodeError)
        else:
            raise AssertionError('OUTSIDE_ROLE_DECODED')
        receipt = run_once(train,protected,grant,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['panels']['FULL']['support']['passes'] and z['panels']['CLASS']['support']['passes']
               for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['actual metadata loader and role refusal before spelling','full invented TRAIN fit before query',
                'same complete word factorization and page ordering','full 307/702 invented query and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = base.load(REG),base.load(adapter.GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg['role']==auth['role']==TAG and reg['train_sources']==SOURCE
    assert auth['question_item_id']==grant['question_item_id']
    assert auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha(CODE)
    assert auth['preselected_train_sha256']==base.sha(NEXT)
    assert not (set(reg['bindings'])&(set(grant['sources'])|set(SOURCE)))
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = setup.layout_metadata()
    protected = {v:(scope.val_path(v),grant['sources'][scope.val_path(v)]) for v in adapter.VIEWS}
    print(json.dumps(run_once(SOURCE,protected,grant,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
