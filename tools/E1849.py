"""Transport an EVA-only final-word unfamiliarity contrast under standing authority."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1835 as previous, E1847 as method

base,page,edits,encode = previous.base,previous.page,previous.edits,previous.encode
adapter,scope,setup,TAG,route = previous.adapter,previous.scope,previous.setup,previous.TAG,previous.route
SOURCE = previous.SOURCE
OUT = 'results/E1849'
REG = 'data/metadata/E1849_registration.json'
AUTH = 'data/metadata/E1849_standing_authority_application.json'
PROTOCOL = 'experiments/E1849_REUSED_FINAL_NOVELTY_PROTOCOL.md'
NEXT = 'experiments/20261108_POST_E1849_TRAIN_PRESELECTION.md'
CODE = 'tools/E1849.py'


def train(raw,split,folds,grant,audit,budget,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    fits,bridge,stocks = {},{},{}
    for i,v in enumerate(adapter.VIEWS):
        rows = list(entries[v].values())
        groups = sorted({r['group'] for r in rows})
        assert not (set(groups)&set(grant['groups'])) and all(split[g]['split']=='train' for g in groups)
        lines = [(r['group'],r['fold'],(tuple(r['tokens']),)) for r in rows]
        z,_ = method.evaluate_panel(lines,0,1849000+i,audit,budget,method.WORD_BUDGET)
        bridge[v] = z
        counts = Counter(w for r in rows for w in r['tokens'])
        fits[v] = counts
        stocks[v] = dict(groups=groups,words=counts.total(),types=len(counts),
                         counts_sha=sha256(encode(sorted((edits.word_hash(w),n) for w,n in counts.items()))).hexdigest())
    admitted = all(z['support'] and z.get('passes',False) for z in bridge.values())
    return fits,dict(bridge=bridge,bridge_admitted=admitted,full_stocks=stocks,
                     source_policy_counts=policy,protected_reads=0,fit_budget=method.WORD_BUDGET)


def line_score(tail,probability):
    if len(tail)<2:
        return None
    return method.line_score((('',*tail),),0,probability)


def score(lines,counts,audit,budget,seed):
    n = counts.total()
    cache = {}
    groups = defaultdict(list)
    pages = set()
    widths = Counter()
    def lookup(w):
        f = counts[w]
        if f not in cache:
            cache[f] = method.absence(n,f,method.WORD_BUDGET,audit)
        return cache[f]
    for _,(group,p,tail) in sorted(lines.items()):
        budget()
        value = line_score(tail,lookup)
        if value is None:
            continue
        q,r,m,changes,width = value
        groups[group].append((q,r,m,changes))
        widths[width[0]] += 1
        pages.add(p)
    out = dict(role=TAG,original_lines=len(lines),groups=len(groups),pages_scored=len(pages),
               scored=sum(map(len,groups.values())),candidates=sum(z[2] for rs in groups.values() for z in rs),
               variable=sum(z[3] for rs in groups.values() for z in rs),
               widths=sorted(widths.items()),support=False,passes=False)
    support = out['groups']>=12 and out['scored']>=100 and out['variable']>=40
    if len(groups)<2:
        return out
    ledger = {}
    for g,z in groups.items():
        ledger[g] = dict(final=fsum(x[0] for x in z)/len(z),body=fsum(x[1] for x in z)/len(z),
                         delta=fsum(x[0]-x[1] for x in z)/len(z),lines=len(z))
    stats,_ = method.effect({g:z['delta'] for g,z in ledger.items()},seed,audit)
    n = len(ledger)
    return out|stats|dict(support=support,passes=support and stats['passes'],ledger=ledger,
                         final=fsum(r['final'] for r in ledger.values())/n,
                         body=fsum(r['body'] for r in ledger.values())/n)


def compare(lines,laws,audit,budget,checkpoint):
    views = {}
    for i,v in enumerate(adapter.VIEWS):
        z = score(lines[v],laws[v],audit,budget,1849010+i)
        views[v] = z
        checkpoint(dict(view=v,role=TAG,scored=z['scored'],support=z['support']))
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE_REUSED_FINAL_NOVELTY',views
    outcome = 'REUSED_FINAL_NOVELTY_EXCESS' if all(z['passes'] for z in views.values()) else 'OPEN_REUSED_FINAL_NOVELTY'
    return outcome,views


def transport(fit,read,grant,split,audit,budget,checkpoint,owned):
    laws,receipt = fit
    if not receipt['bridge_admitted']:
        return 'EVA_TRAIN_BRIDGE_FAILED',{},{}
    lines,identities,_ = route.query.authorized.transport.query_lines(read,grant,split,audit,budget,checkpoint,owned)
    status,views = compare(lines,laws,audit,budget,checkpoint)
    info = {v:dict(lines=len(q['lines']),words=q['words'],groups=q['groups'],role=TAG,
                   observed_pages=sorted({r['page'] for r in q['lines']}),
                   identity_sha=sha256(encode(q['lines'])).hexdigest()) for v,q in identities.items()}
    return status,views,info


def run_once(protected,train_source,grant,split,folds,out,audit,freeze,owned=False):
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
            def mark(path,h,role):
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=h,role=role)))
                journal.flush()
                consumed.append(path)
            p,h = next(iter(train_source.items()))
            mark(p,h,'DERIVED_TRAIN')
            fit = train(edits.read_archive(p,h,True),split,folds,grant,audit,budget,owned)
            fit_path = f'{out}/{phase}_train_fit.json'
            base.write(fit_path,fit[1])
            checkpoint(dict(stage='TRAIN_FIT_COMPLETE',fit_sha=base.sha(fit_path),
                            bridge_admitted=fit[1]['bridge_admitted']))
            def read(view):
                assert fit[1]['bridge_admitted'] and (ROOT/fit_path).is_file()
                p,h = protected[view]
                mark(p,h,TAG)
                return scope.transport.read_once(p,h)
            status,views,info = transport(fit,read,grant,split,audit,budget,checkpoint,owned)
            result = dict(outcome=status,decision=dict(status=status),role=TAG,views=views,train=fit[1],query=info)
        budget()
        assert len(encode(result))<=16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(role=TAG,freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    result = transport(({},dict(bridge_admitted=False)),lambda v:1/0,{}, {},False,lambda:None,lambda r:None,True)
    assert result==('EVA_TRAIN_BRIDGE_FAILED',{},{})
    for audit in (False,True):
        p = {'dalo':.2,'delo':.8}
        x = line_score(['dalo','x','delo'],p.__getitem__)
        assert x==(0.8,0.2,1,True,(4,))
        assert abs(method.absence(5,2,3,audit)-.1)<1e-15


def fixture():
    alphabet = method.native.aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for r,split,folds in method.native.fixture():
        old = r['tokens']
        novel = 'd'+'fghkm'[r['fold']]+'lo'
        words = [old[0]]+['dalo']*(len(old)-2)+[novel]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield r|dict(tokens=words,units=units,spans=spans),split,folds


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    try:
        qualify()
        path = out+'/invented_train.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for row,split,folds in fixture():
                f.write(encode(row))
        training = {path:base.sha(path)}
        groups = [f'f{400+i}' for i in range(17)]
        pages = [g+face for g in groups for face in ('r','v')]
        grant = dict(groups=groups,pages=pages)
        for g in groups:
            split[g] = dict(split='validation',pages=[g+'r',g+'v'])
        protected = {}
        for v in adapter.VIEWS:
            p = out+'/'+v+'.jsonl.gz'
            rows = list(route.query.authorized.transport.transport.fake_query(v,groups))
            lasts = {r['locus']:r['index'] for r in rows}
            with gzip.open(ROOT/p,'xb') as f:
                for r in rows:
                    r['base'] = list('zzzz' if lasts[r['locus']]==r['index'] else 'dalo')
                    f.write((json.dumps(r,separators=(',',':'))+'\n').encode())
            protected[v] = p,base.sha(p)
        invalid = b'{"source_index":1,"locus":"f400r.1","index":1,"page":"f400r","group":"outside","base":INVALID}\n'
        for audit in (False,True):
            try:
                adapter.ledger(invalid,grant,split,audit)
            except (ValueError,AssertionError) as error:
                assert not isinstance(error,json.JSONDecodeError)
            else:
                raise AssertionError('OUTSIDE_ROLE_DECODED')
            receipt = run_once(protected,training,grant,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS' and receipt['outcome']=='REUSED_FINAL_NOVELTY_EXCESS'
        z = base.readgz(out+'/producer.json.gz')
        assert z['train']['bridge_admitted'] and z['train']['protected_reads']==0
        assert all(r['groups']==17 and r['pages_scored']==34 and r['role']==TAG for r in z['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),protected_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['role-first refusal','frozen TRAIN bridge and scope refusal','matched width and exact absence',
                'both full invented 17-group finalizers']))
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
    assert not (set(reg['bindings'])&(set(grant['sources'])|set(SOURCE)))
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = setup.layout_metadata()
    protected = {v:(scope.val_path(v),grant['sources'][scope.val_path(v)]) for v in adapter.VIEWS}
    print(json.dumps(run_once(protected,SOURCE,grant,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
