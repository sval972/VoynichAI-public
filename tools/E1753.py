"""Transport the frozen local whole-word law on the exact reused roster."""
from collections import defaultdict
from hashlib import sha256
from math import exp2, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1742 as route, E1752 as local

prior,query = route.prior,route.query
base,page,encode = route.base,route.page,route.encode
adapter,scope,setup,TAG = route.adapter,route.scope,route.setup,route.TAG
SOURCE = local.SOURCE
OUT = 'results/E1753'
REG = 'data/metadata/E1753_registration.json'
AUTH = 'data/metadata/E1753_standing_authority_application.json'
PROTOCOL = 'experiments/E1753_REUSED_LOCAL_WORD_TRANSPORT_PROTOCOL.md'
NEXT = 'experiments/20261107_POST_E1753_TRAIN_PRESELECTION.md'
CODE = 'tools/E1753.py'


def train(raw,split,folds,grant,lam,audit,budget,owned):
    entries,policy = prior.edits.parse_records(raw,split,folds,audit,budget,owned)
    laws,details = {},{}
    for v,recs in entries.items():
        rows = prior.whole.project(recs,audit,budget)
        groups = {r['group'] for r in rows}
        assert not (groups&set(grant['groups'])) and all(split[g]['split']=='train' for g in groups)
        laws[v],details[v] = {},{}
        for k in sorted({r['fold'] for r in rows}):
            f,t = prior.prior.fit([r for r in rows if r['fold']!=k],audit,budget)
            m = local.LocalLaw(f,lam[k],audit,budget)
            laws[v][k] = m
            details[v][str(k)] = dict(t,graph=m.data[-1],weights=lam[k],
                stock_sha=sha256(encode(sorted(map(prior.edits.word_hash,f['stock'])))).hexdigest())
        assert set(laws[v])==set(lam)
    return laws,dict(views=details,source_policy_counts=policy,protected_reads=0)


def forecast(rows,laws,seed,audit,budget):
    panels = {k:defaultdict(list) for k in ('FULL','LINKED_ANY','NOVEL_ALL')}
    ledger,prev = [],None
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        right = r['role'],int(bool(r['kind']))
        p,q,links,novel = [],[],[],[]
        previous = prev and prev['locus']==r['locus'] and prev['i']+1==r['i']
        for _,law in sorted(laws.items()):
            values,n = prior.familiar.probabilities(law.fit,r,audit)
            z = values[3]
            link = bool(previous and not n and prev['word'] in law.fit['stock'])
            factor = 1.
            if link:
                left = prev['role'],int(bool(prev['kind']))
                factor = exp2(law.log_gain(left,right,prev['word'],r['word']))
            p.append(z)
            q.append(z*factor)
            links.append(link)
            novel.append(n)
        bits = [log2(fsum(x)/len(laws)) for x in (p,q)]
        gain = bits[1]-bits[0]
        assert any(links) or gain==0.
        for k,take in zip(panels,(True,any(links),all(novel)),strict=True):
            if take:
                panels[k][r['group']].append(gain)
        ledger.append(dict(group=r['group'],locus=r['locus'],index=r['i'],role=TAG,
            links=links,novel=novel,bits=bits))
        prev = r
    results = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for i,(k,z) in enumerate(panels.items()):
        q = [dict(group=g,glyphs=len(rs),gain_bits=fsum(rs)) for g,rs in sorted(z.items())]
        results[k] = dict(words=sum(map(len,z.values())),groups=len(z),
                          gain=boot(q,seed+i)['summary'] if q else None)
    a,b = results['FULL'],results['LINKED_ANY']
    return dict(support=a['words']>=500 and a['groups']>=12 and b['words']>=250 and b['groups']>=10,
                forecast=results,ledger=ledger,role=TAG)


def decide(views):
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE'
    q = [z['forecast']['FULL']['gain'] for z in views.values()]
    return 'LOCAL_ADVANTAGE_TRANSPORT' if all(t['mean']>.02 and t['low']>1e-10 for t in q) else 'UNRESOLVED_LOCAL_TRANSPORT'


def run_once(protected,train_source,grant,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            p,h = list(train_source.items())[1]
            mark(p,h,'FROZEN_TRAIN_WEIGHTS')
            lam = local.parameters(p,h,owned)
            checkpoint(dict(stage='TRAIN_WEIGHTS_READ',count=len(lam)))
            p,h = next(iter(train_source.items()))
            mark(p,h,'DERIVED_TRAIN')
            f,fit_receipt = train(prior.edits.read_archive(p,h,True),split,folds,grant,lam,audit,budget,owned)
            fit_path = f'{out}/{phase}_train_fit.json'
            base.write(fit_path,fit_receipt)
            checkpoint(dict(stage='TRAIN_FIT_COMPLETE',fit_sha=base.sha(fit_path)))
            def read(v):
                p,h = protected[v]
                mark(p,h,TAG)
                return scope.transport.read_once(p,h)
            lines,identities,_ = query.authorized.transport.query_lines(read,grant,split,audit,budget,checkpoint,owned)
            views = {}
            for i,v in enumerate(adapter.VIEWS):
                rows = query.project(lines[v],identities[v],audit)
                z = forecast(rows,f[v],1753000+100*i,audit,budget)
                views[v] = z
                checkpoint(dict(view=v,words=z['forecast']['FULL']['words'],support=z['support'],role=TAG))
            status = decide(views)
            result = dict(outcome=status,decision=dict(transport=status),role=TAG,views=views,
                          train=fit_receipt,identities=identities)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(role=TAG,freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    local.qualify()
    setup.layout_metadata()
    p = out+'/invented_train.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for row,split,folds in local.bound.fixture():
            f.write(encode(row))
    train_source = {p:base.sha(p)}
    param = out+'/invented_parameters.json'
    base.write(param,dict(outcome='OWNED',audit='PASS',protected_passes=0,
        parameters={str(k):dict(qualified=True,models={'MIX':[.3,.2]}) for k in range(5)}))
    train_source[param] = base.sha(param)
    groups = [f'f{400+i}' for i in range(17)]
    pages = [g+face for g in groups for face in ('r','v')]
    grant = dict(groups=groups,pages=pages)
    for g in groups:
        split[g] = dict(split='validation',pages=[g+'r',g+'v'])
    protected = {}
    for v in adapter.VIEWS:
        p = out+'/'+v+'.jsonl.gz'
        with gzip.open(ROOT/p,'xb') as f:
            for row in query.authorized.transport.transport.fake_query(v,groups):
                j,k = row['source_index'],row['index']
                word = ('daiin' if j%3 else 'dain') if k%3 else 'dalo'
                row['base'] = list(word)
                f.write((json.dumps(row,separators=(',',':'))+'\n').encode())
        protected[v] = p,base.sha(p)
    invalid = b'{"source_index":1,"locus":"f400r.1","index":1,"page":"f400r","group":"outside","base":INVALID}\n'
    for audit in (False,True):
        try:
            adapter.ledger(invalid,grant,split,audit)
        except (ValueError,AssertionError) as error:
            assert not isinstance(error,json.JSONDecodeError)
        else:
            raise AssertionError('OUTSIDE_ROLE_DECODED')
        receipt = run_once(protected,train_source,grant,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    for v in adapter.VIEWS:
        lines,words,_,ng = adapter.EXPECTED[v]
        d = r['identities'][v]
        assert (len(d['lines']),d['words'],len(d['groups']))==(lines,words,ng)
        assert r['views'][v]['support']
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['scope refusal before spelling','frozen weights and all TRAIN fits before query','complete normalized ensemble',
                'full invented reused dimensions and independent audit']))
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
    assert auth['question_item_id']==grant['question_item_id'] and auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha(CODE)
    assert auth['preselected_train_sha256']==base.sha(NEXT)
    assert not (set(reg['bindings']) & (set(grant['sources'])|set(SOURCE)))
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = setup.layout_metadata()
    protected = {v:(scope.val_path(v),grant['sources'][scope.val_path(v)]) for v in adapter.VIEWS}
    print(json.dumps(run_once(protected,SOURCE,grant,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
