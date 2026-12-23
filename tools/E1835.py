"""Transport cross-role exact recurrence within the standing reused EVA grant."""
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
from tools import E1754 as prior, E1753 as route

base,page,edits,encode = prior.base,prior.page,prior.edits,prior.encode
adapter,scope,setup,TAG = route.adapter,route.scope,route.setup,route.TAG
SOURCE = prior.SOURCE
OUT = 'results/E1835'
REG = 'data/metadata/E1835_registration.json'
AUTH = 'data/metadata/E1835_standing_authority_application.json'
PROTOCOL = 'experiments/E1835_REUSED_CROSS_ROLE_RECURRENCE_PROTOCOL.md'
NEXT = 'experiments/20261108_POST_E1835_TRAIN_PRESELECTION.md'
CODE = 'tools/E1835.py'


def train(raw,split,folds,grant,audit,budget,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    laws,receipt = {},{}
    roles = prior.bound.earlier.ROLES
    for v in adapter.VIEWS:
        rows = prior.matched.whole.project(entries[v],audit,budget)
        groups = sorted({r['group'] for r in rows})
        assert not (set(groups)&set(grant['groups'])) and all(split[g]['split']=='train' for g in groups)
        fit,_ = prior.matched.prior.fit(rows,audit,budget)
        stocks = set(fit['stock'])
        assert stocks
        law = prior.bound.prepare(fit,audit,budget)[0]
        probs = {(c,a,b):prior.matched_probabilities(law[a,c],law[b,c],audit)
                 for c in (0,1) for a in roles for b in roles if a<=b}
        laws[v] = stocks,probs
        receipt[v] = dict(groups=groups,words=len(rows),stock=len(stocks),
            stock_sha=sha256(encode(sorted(map(edits.word_hash,stocks)))).hexdigest(),
            moments=[[list(k),list(z)] for k,z in sorted(probs.items())])
    return laws,dict(views=receipt,source_policy_counts=policy,protected_reads=0)


def cross_decision(panel):
    support = panel['pairs']>=5000 and panel['groups']>=12 and panel['observed_hits']>=50
    result = dict(support=support,independent=False,ceiling=False)
    if not support:
        return result
    for law in ('independent','ceiling'):
        rates = [(r['observed']-r[law])/r['glyphs'] for r in panel['by_group']]
        n = len(rates)
        total = fsum(rates)
        deleted = [(total-x)/(n-1) for x in rates]
        q = panel[law+'_gap']
        result[law] = min(q['mean'],*deleted)>prior.MARGIN and q['low']>1e-10
        result[law+'_deletion'] = [min(deleted),max(deleted)]
    return result


def score(rows,fitted,seed,audit,budget):
    stock,probs = fitted
    pages,identities = defaultdict(dict),{}
    for r in rows:
        p,l,w,g = (r[k] for k in ('page','locus','word','group'))
        assert identities.setdefault(p,g)==g
        z = pages[p].setdefault(l,defaultdict(Counter))
        if w in stock:
            z[r['role'],int(bool(r['kind']))][w] += 1
    counts = defaultdict(lambda:defaultdict(lambda:[0,0]))
    for p,lines in sorted(pages.items()):
        budget()
        tally = prior.collision_counts(list(lines.values()),audit,budget)
        for k,(n,x) in tally.items():
            z = counts[identities[p]][k]
            z[0] += n
            z[1] += x
    table = {g:{k:[n,x,n*probs[k][0],n*probs[k][1]] for k,(n,x) in sorted(z.items()) if n}
             for g,z in sorted(counts.items())}
    primary = prior.panel(table,lambda k:k[1]!=k[2],seed,audit)
    decision = cross_decision(primary)
    primary = primary|dict(support=decision['support'])
    other = dict(SAME=prior.panel(table,lambda k:k[1]==k[2],seed+1,audit))
    roles = sorted(prior.bound.earlier.ROLES)
    for j,a in enumerate(roles):
        for i,b in enumerate(roles[j+1:]):
            other[a+'_'+b] = prior.panel(table,lambda k:k[1:]==(a,b),seed+2+3*j+i,audit)
    return dict(role=TAG,cross=primary,diagnostics=other,decision=decision,
                pages=len(pages),ledger={g:[[list(k),z] for k,z in q.items()] for g,q in table.items()})


def compare(lines,identities,laws,audit,budget,checkpoint):
    views = {}
    for i,v in enumerate(adapter.VIEWS):
        rows = route.query.project(lines[v],identities[v],audit)
        z = score(rows,laws[v],1835000+100*i,audit,budget)
        views[v] = z
        checkpoint(dict(view=v,role=TAG,pairs=z['cross']['pairs'],support=z['decision']['support']))
    statuses = [z['decision'] for z in views.values()]
    out = 'UNRESOLVED_REUSED_CROSS_ROLE'
    if not all(z['support'] for z in statuses):
        out = 'UNASSESSABLE_REUSED_CROSS_ROLE'
    elif all(z['ceiling'] for z in statuses):
        out = 'REUSED_CROSS_ROLE_CEILING_INADEQUATE'
    elif all(z['independent'] for z in statuses):
        out = 'REUSED_CROSS_ROLE_EXCESS'
    return out,views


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
            laws,fit = train(edits.read_archive(p,h,True),split,folds,grant,audit,budget,owned)
            fit_path = f'{out}/{phase}_train_fit.json'
            base.write(fit_path,fit)
            checkpoint(dict(stage='TRAIN_FIT_COMPLETE',fit_sha=base.sha(fit_path)))
            def read(view):
                p,h = protected[view]
                mark(p,h,TAG)
                return scope.transport.read_once(p,h)
            lines,identities,_ = route.query.authorized.transport.query_lines(read,grant,split,audit,budget,checkpoint,owned)
            status,views = compare(lines,identities,laws,audit,budget,checkpoint)
            info = {v:dict(lines=len(q['lines']),words=q['words'],groups=q['groups'],role=TAG,
                           identity_sha=sha256(encode(q['lines'])).hexdigest()) for v,q in identities.items()}
            result = dict(outcome=status,decision=dict(status=status),role=TAG,views=views,train=fit,query=info)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(role=TAG,freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    prior.qualify()
    assert not cross_decision(dict(pairs=5000,groups=11,observed_hits=50))['support']
    q = [dict(glyphs=1000,observed=20,independent=10,ceiling=30) for _ in range(13)]
    p = dict(pairs=13000,groups=13,observed_hits=260,by_group=q,independent_gap=dict(mean=.01,low=.009),
             ceiling_gap=dict(mean=-.01,low=-.011))
    d = cross_decision(p)
    assert d['support'] and d['independent'] and not d['ceiling']


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    try:
        qualify()
        path = out+'/invented_train.jsonl.gz'
        stocks = defaultdict(set)
        with gzip.open(ROOT/path,'xb') as f:
            for row,split,folds in prior.bound.fixture():
                f.write(encode(row))
                if row['view'].endswith('|strict-v1'):
                    stocks[row['source']].update(row['tokens'][1:])
        words = sorted(set.intersection(*stocks.values()))
        assert len(words)>1
        training = {path:base.sha(path)}
        groups = [f'f{400+i}' for i in range(17)]
        pages = [g+face for g in groups for face in ('r','v')]
        grant = dict(groups=groups,pages=pages)
        for g in groups:
            split[g] = dict(split='validation',pages=[g+'r',g+'v'])
        protected = {}
        for v in adapter.VIEWS:
            p = out+'/'+v+'.jsonl.gz'
            with gzip.open(ROOT/p,'xb') as f:
                for row in route.query.authorized.transport.transport.fake_query(v,groups):
                    h = sha256(encode([row['locus'],row['index']])).digest()
                    row['base'] = list(words[int.from_bytes(h[:4],'big')%len(words)])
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
            receipt = run_once(protected,training,grant,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert r['train']['protected_reads']==0 and all(p['role']==TAG for p in r['query'].values())
        assert all(p['cross']['pairs']>0 and p['pages']==34 and len(r['query'][v]['groups'])==17
                   for v,p in r['views'].items())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),protected_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['outside role refused before spelling','original recurrence and overlap arithmetic','separate frozen TRAIN laws',
                'full invented 17-group audit and deletion gates']))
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
