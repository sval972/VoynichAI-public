"""Transport matched page contexts under the exact standing reused EVA grant."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1741 as prior, E1718 as query

base,page,encode = prior.base,prior.page,prior.encode
adapter,scope,setup = query.adapter,query.scope,query.setup
TAG = query.TAG
SOURCE = prior.SOURCE
OUT = 'results/E1742'
REG = 'data/metadata/E1742_registration.json'
AUTH = 'data/metadata/E1742_standing_authority_application.json'
PROTOCOL = 'experiments/E1742_REUSED_MATCHED_PAGE_CONTEXT_PROTOCOL.md'
NEXT = 'experiments/20261107_POST_E1742_TRAIN_PRESELECTION.md'
CODE = 'tools/E1742.py'


def train(raw,split,folds,grant,audit,budget,owned):
    entries,policy = prior.edits.parse_records(raw,split,folds,audit,budget,owned)
    fit,receipt = {},{}
    for v,recs in entries.items():
        rows = prior.whole.project(recs,audit,budget)
        gs = sorted({r['group'] for r in rows})
        assert not (set(gs)&set(grant['groups'])) and all(split[g]['split']=='train' for g in gs)
        fit[v],info = prior.prior.fit(rows,audit,budget)
        receipt[v] = dict(info,groups=gs,words=len(rows),stock_sha=sha256(encode(sorted(map(prior.edits.word_hash,fit[v]['stock'])))).hexdigest())
    return fit,dict(views=receipt,source_policy_counts=policy,protected_reads=0)


def decide(views):
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE'
    for z in views.values():
        s = z['forecasts']['COMPARABLE']['contrasts']
        if not all(s[k]['mean']>.02 and s[k]['low']>1e-10 for k in ('PAGE-BASE','PAGE-COMPANION')):
            return 'UNRESOLVED_PAGE_TRANSPORT'
    return 'PAGE_ADVANTAGE_TRANSPORT'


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
            p,h = next(iter(train_source.items()))
            mark(p,h,'DERIVED_TRAIN')
            f,fit_receipt = train(prior.edits.read_archive(p,h,True),split,folds,grant,audit,budget,owned)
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
                rows = [r | dict(fold=0,source_line_start=r['source_index']) for r in query.project(lines[v],identities[v],audit)]
                z = prior.score(rows,{0:f[v]},1742000+100*i,audit,budget)
                a,b = (z['forecasts'][k] for k in ('COMPARABLE','ACTIVE_CELL'))
                z['support'] = a['words']>=500 and a['groups']>=12 and b['words']>=200 and b['groups']>=10
                views[v] = z | dict(role=TAG)
                checkpoint(dict(view=v,comparable=a['words'],support=z['support'],role=TAG))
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
    prior.qualify()
    setup.layout_metadata()
    p = out+'/invented_train.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for row,split,folds in prior.fixture():
            f.write(encode(row))
    train_source = {p:base.sha(p)}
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
        checks=['scope refusal before spelling','full TRAIN fit before query','exact donor budgets and held lines',
                'full invented validation dimensions and independent audit']))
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
