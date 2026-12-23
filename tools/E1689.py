"""Challenge the empty shape-history floor on the exact reused EVA roster."""
from collections import defaultdict
from hashlib import sha256
from itertools import permutations
from math import exp, expm1, fsum, log, log1p
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1678 as transport, E1687 as floor

base,edits,encode = floor.base,floor.edits,floor.encode
scope,adapter = transport.scope,transport.adapter
model,setup = floor.prior.model,floor.setup
TRAIN = floor.SOURCE
OUT = 'results/E1689'
REG = 'data/metadata/E1689_registration.json'
AUTH = 'data/metadata/E1689_standing_authority_application.json'
PROTOCOL = 'experiments/E1689_REUSED_ORDER_FREE_NOVELTY_FLOOR_PROTOCOL.md'
CODE = 'tools/E1689.py'
NEXT = 'experiments/20261107_POST_E1689_TRAIN_PRESELECTION.md'
TAG = transport.TAG
LAWS = ('PAGE','GROUP')


def train(raw,split,folds,grant,audit,budget,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    fitted,receipts = {},{}
    for v in adapter.VIEWS:
        rows,identities,coverage = floor.prior.previous.project(entries[v],budget)
        assert all(r['group'] not in grant['groups'] and split[r['group']]['split']=='train' for r in rows)
        assert owned or len(rows)=={'ZL_EVA':3407,'IT_EVA':8200}[v]
        bins = defaultdict(set)
        for r in rows:
            w = r['word']
            bins[model.shape(w)].add(w)
        stocks = {s:floor.prior.Stock(ws,audit) for s,ws in sorted(bins.items()) if len(ws)>=2}
        table = model.fit(rows)
        fitted[v] = table,stocks
        receipts[v] = dict(words=len(rows),identities=identities,coverage=coverage,stocks=[
            [list(s),sorted(edits.word_hash(w) for w in t.words)] for s,t in stocks.items()])
    return fitted,dict(views=receipts,source_policy_counts=policy)


def query_lines(read,grant,split,audit,budget,checkpoint,owned):
    records,receipts = {},{}
    for v in adapter.VIEWS:
        rows = adapter.ledger(read(v),grant,split,audit)
        lines,info = {},[]
        for r in rows:
            budget()
            assert r['analysis_role']=='validation' and r['locus'] not in lines
            tail = r['tail'].split(' ')
            info.append({k:r[k] for k in ('locus','page','group','source_index','analysis_role')} |
                        dict(tail_hash=sha256(encode(tail)).hexdigest(),words=len(tail)))
            lines[r['locus']] = r['group'],r['page'],tail
        n = sum(x['words'] for x in info)
        groups = {x['group'] for x in info}
        if not owned:
            count,words,_,g = adapter.EXPECTED[v]
            assert (len(rows),n,len(groups))==(count,words,g) and groups==set(grant['groups'])
        records[v] = lines
        receipts[v] = dict(lines=info,groups=sorted(groups),words=n,role=TAG)
        checkpoint(dict(view=v,lines=len(lines),words=n,role=TAG))
    a,b = [records[v] for v in adapter.VIEWS]
    shared = []
    for locus in sorted(a.keys()&b.keys()):
        assert a[locus][:2]==b[locus][:2]
        if a[locus][2]==b[locus][2]:
            shared.append(locus)
    assert owned or len(shared)==223
    return records,receipts,shared


def project(lines,table,stocks,audit,budget,shared,other_stocks):
    words,unadmitted,slots = [],[],{}
    for locus,(group,page,tail) in sorted(lines.items()):
        budget()
        for i,w in enumerate(tail,1):
            if not 5<=len(w)<=12 or set(w)-set(model.ALPHABET):
                unadmitted.append([locus,i,edits.word_hash(w),'OUTSIDE_LENGTH_OR_ALPHABET'])
                continue
            shape = model.shape(w)
            if shape not in stocks:
                unadmitted.append([locus,i,edits.word_hash(w),'INSUFFICIENT_TRAIN_STOCK'])
                continue
            role = 'FIRST' if i==1 else 'LAST' if i==len(tail) else 'BODY'
            slot = role,shape
            if slot not in slots:
                p,_ = setup.owned_source.masses(role,stocks[shape],table,audit,budget)
                q = 1-p['SPLICE']
                assert 0<q<1
                slots[slot] = q
            words.append([group,page,locus,i,role,list(shape),edits.word_hash(w),w not in stocks[shape].words,
                          locus in shared and shape in other_stocks])
    return words,unadmitted,slots


def minima(rows,slots,law,audit):
    candidates = defaultdict(list)
    for g,p,locus,i,role,s,_,_,_ in rows:
        shape = tuple(s)
        key = (g,p,shape) if law=='PAGE' else (g,shape)
        candidates[key].append((slots[role,shape],locus,i,role))
    if audit:
        return {key:sorted(values)[0] for key,values in sorted(candidates.items())}
    return {key:min(values) for key,values in sorted(candidates.items())}


def assess(rows,slots,audit,index,budget):
    groups = defaultdict(list)
    for row in rows:
        groups[row[0]].append(row[7])
    support = dict(words=len(rows),groups=len(groups),novel=sum(r[7] for r in rows))
    if len(rows)<400 or len(groups)<12:
        return dict(status='UNASSESSABLE_SCOPE',support=support)
    n = {g:len(data) for g,data in groups.items()}
    observed = {g:sum(data)/n[g] for g,data in groups.items()}
    total = fsum(observed.values())
    boot = base.reference_bootstrap if audit else base.bootstrap
    laws = {}
    for law in LAWS:
        selected = minima(rows,slots,law,audit)
        sums = defaultdict(list)
        for k,(q,*_) in selected.items():
            sums[k[0]].append(q)
        details = [dict(group=g,glyphs=1,gain_bits=1000*(fsum(sums[g])/n[g]-observed[g]),
                        floor=1000*fsum(sums[g])/n[g],seeds=len(sums[g])) for g in sorted(groups)]
        result = boot(details,1689000+index)
        result['summary']['negative_groups'] = sum(d['gain_bits']<-1e-10 for d in details)
        tails = []
        for t in floor.LAMBDA:
            budget()
            b = t*total+fsum(log1p(q*expm1(-t/n[k[0]])) for k,(q,*_) in selected.items())
            tails.append([t,min(0,b)])
        strength,bound = min(tails,key=lambda row:row[1])
        laws[law] = result | dict(floor=fsum(d['floor'] for d in details)/len(details),
            chosen_lambda=strength,tail_bound=exp(bound),tail_logs=tails,details=details,
            selected=[[list(k),list(s)] for k,s in selected.items()])
    return dict(status='COMPLETE',support=support,observed=1000*total/len(groups),laws=laws)


def evaluate(fitted,train_receipt,read,grant,split,audit,budget,checkpoint,owned=False):
    lines,receipts,shared = query_lines(read,grant,split,audit,budget,checkpoint,owned)
    views = {}
    for i,v in enumerate(adapter.VIEWS):
        other = adapter.VIEWS[1-i]
        table,stocks = fitted[v]
        rows,rejected,slots = project(lines[v],table,stocks,audit,budget,set(shared),fitted[other][1])
        views[v] = dict(projected=rows,unadmitted=rejected,
            slots=[[role,list(s),q] for (role,s),q in sorted(slots.items())],
            cohorts={'NATIVE':assess(rows,slots,audit,2*i,budget),
                     'SHARED':assess([r for r in rows if r[-1]],slots,audit,2*i+1,budget)})
    a,b = views.values()
    assert [r[:7] for r in a['projected'] if r[-1]]==[r[:7] for r in b['projected'] if r[-1]]
    cohorts = [c for v in views.values() for c in v['cohorts'].values()]
    complete = all(c['status']=='COMPLETE' for c in cohorts)
    decision = {law:complete and all(c['laws'][law]['summary']['mean']>5 and
                    c['laws'][law]['summary']['low']>1e-10 and c['laws'][law]['tail_bound']<.01 for c in cohorts)
                for law in LAWS}
    outcome = ('UNASSESSABLE_REUSED_FLOOR' if not complete else
               'GROUP_ORDER_FREE_FLOOR_VIOLATION' if decision['GROUP'] else
               'PAGE_ORDER_FREE_FLOOR_VIOLATION' if decision['PAGE'] else 'UNRESOLVED_REUSED_FLOOR')
    return dict(outcome=outcome,decisions=decision,role=TAG,train_receipt=train_receipt,
                query_receipts=receipts,common_loci=shared,views=views)


def qualify():
    adapter.qualify_scope()
    shape = [7,'a','d']
    rows = [['f1',p,f'{p}.{i}',i,role,shape,'owned',False,True]
            for i,(p,role) in enumerate((('f1r','FIRST'),('f1r','BODY'),('f1v','LAST')),1)]
    slots = {('FIRST',tuple(shape)):.9,('BODY',tuple(shape)):.2,('LAST',tuple(shape)):.4}
    for audit in (False,True):
        page = minima(rows,slots,'PAGE',audit)
        group = minima(rows,slots,'GROUP',audit)
        expected = min(slots[x[0][4],tuple(shape)] for x in permutations(rows))
        assert sorted(s[0] for s in page.values())==[.2,.4] and list(group.values())[0][0]==expected
    for t in (0.,.5,1.,16.):
        assert abs(log1p(.2*expm1(-t))-log(floor.pgf([.2],'PAGE_IDEAL',exp(-t),True)))<1e-12


def run_once(train_source,protected,grant,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak = max(peak,setup.page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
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
            path,digest = next(iter(train_source.items()))
            log_pass(path,digest,'DERIVED_TRAIN')
            fitted,receipt = train(edits.read_archive(path,digest,True),split,folds,grant,audit,budget,owned)
            checkpoint(dict(stage='FULL_TRAIN_FITS_COMPLETE',sha256=sha256(encode(receipt)).hexdigest()))
            def read(v):
                path,digest = protected[v]
                log_pass(path,digest,TAG)
                return scope.transport.read_once(path,digest)
            result = evaluate(fitted,receipt,read,grant,split,audit,budget,checkpoint,owned)
            assert set(consumed)==set(train_source)|{p for p,_ in protected.values()}
        budget()
        return setup.page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True,role=TAG))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    qualify()
    setup.layout_metadata()
    path = out+'/invented_train.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in setup.owned_source.fixture():
            f.write(encode(row))
    train_source = {path:base.sha(path)}
    groups = [f'f{200+i}' for i in range(17)]
    pages = [g+side for g in groups for side in ('r','v')]
    grant = dict(groups=groups,pages=pages)
    for g in groups:
        split[g] = dict(split='validation',pages=[g+'r',g+'v'])
    protected = {}
    for v in adapter.VIEWS:
        p = out+'/'+v+'.jsonl.gz'
        with gzip.open(ROOT/p,'xb') as f:
            for row in transport.fake_query(v,groups):
                row['base'] = ['a',*row['base'][1:-1],'d']
                f.write((json.dumps(row,separators=(',',':'))+'\n').encode())
        protected[v] = p,base.sha(p)
    raw = b'{"source_index":1,"locus":"f200r.1","index":1,"page":"f200r","group":"outside","base":INVALID}\n'
    for audit in (False,True):
        try:
            adapter.ledger(raw,grant,split,audit)
        except (ValueError,AssertionError) as error:
            assert not isinstance(error,json.JSONDecodeError)
        else:
            raise AssertionError('OUTSIDE_ROLE_DECODED')
        receipt = run_once(train_source,protected,grant,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(c['status']=='COMPLETE' for v in r['views'].values() for c in v['cohorts'].values())
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['role refusal before spelling','exhaustive ordering minima','conditional bound','same-locus shared identities',
                'native metadata loader','full invented protected and train envelopes','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        setup.layout_metadata()
        qualify()
        print('LAYOUT_SCOPE_AND_FORMULAS_PASS')
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = base.load(REG),base.load(adapter.GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg['train_sources']==TRAIN and reg['role']==TAG
    assert auth['question_item_id']==grant['question_item_id']
    assert auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha(CODE)
    assert not (set(reg['bindings']) & (set(grant['sources'])|set(TRAIN)))
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = setup.layout_metadata()
    protected = {v:(scope.val_path(v),grant['sources'][scope.val_path(v)]) for v in adapter.VIEWS}
    print(json.dumps(run_once(TRAIN,protected,grant,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
