"""Transport complete literal fusion forecasts within the existing EVA grant."""
from collections import defaultdict
from hashlib import sha256
from math import log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1849 as scope_prior, E1859 as fusion

base,page,edits,encode = fusion.base,fusion.page,fusion.edits,fusion.encode
adapter,scope,setup,TAG,route = (scope_prior.adapter,scope_prior.scope,scope_prior.setup,scope_prior.TAG,scope_prior.route)
SOURCE = fusion.SOURCE
OUT = 'results/E1861'
REG = 'data/metadata/E1861_registration.json'
AUTH = 'data/metadata/E1861_standing_authority_application.json'
PROTOCOL = 'experiments/E1861_REUSED_COMPLETE_FUSION_PROTOCOL.md'
NEXT = 'experiments/20261108_POST_E1861_TRAIN_PRESELECTION.md'
CODE = 'tools/E1861.py'


def train(raw,split,folds,grant,audit,budget,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    models,receipt = {},{}
    for v in adapter.VIEWS:
        z = entries[v]
        rows = fusion.spelling.project(z,audit,budget)
        groups = sorted({r['group'] for r in rows})
        assert not (set(groups)&set(grant['groups'])) and all(split[g]['split']=='train' for g in groups)
        w,tuning = fusion.tune(rows,audit,budget)
        law = fusion.Law(rows,audit)
        stock = {x for r in z.values() for x in r['tokens']}
        represented = {law.shared.convert(x) for x in stock if all(c in law.shared.alphabet for c in x)}
        models[v] = law,w,stock,represented
        receipt[v] = dict(groups=groups,words=len(rows),weights=tuning,full_stock=len(stock),
            stock_sha=sha256(encode(sorted(map(edits.word_hash,stock)))).hexdigest(),alphabet=law.shared.size)
    return models,dict(views=receipt,source_policy_counts=policy,protected_reads=0)


def query_rows(lines):
    result = []
    for locus,(group,p,words) in sorted(lines.items()):
        assert len(words)>=2
        for j,w in enumerate(words,1):
            role = 2 if j==len(words) else 0 if j==1 else 1
            result.append(dict(locus=locus,page=p,group=group,fold=0,role=role,width=len(w),index=j,word=w))
    return result


def score(lines,fitted,audit,budget,checkpoint,seed,view):
    law,weights,stock,known = fitted
    rows = query_rows(lines)
    groups = defaultdict(list)
    words,geo = [],[]
    unknown = 0
    for j,r in enumerate(rows):
        if j%200==0:
            budget()
        w = r['word']
        base_prob,*components = law.probs(w)
        p = [base_prob,*[fusion.mix(base_prob,c,w0) if r['role']==2 else base_prob
                          for c,w0 in zip(components,weights,strict=True)]]
        groups[r['group']].append((r['role'],w not in stock,[log2(x) for x in p]))
        item = law.shared.convert(w)
        unknown += item.count(law.shared.size-1)
        words.append(item)
        geo.append({k:v for k,v in r.items() if k!='word'})
    finals = {g:sum(r==2 and novel for r,novel,_ in z) for g,z in groups.items()}
    support = sum(n>0 for n in finals.values())>=12 and sum(finals.values())>=50
    out = dict(role=TAG,support=support,words=len(rows),pages=len({r['page'] for r in rows}),
               unknown_signs=unknown,novel_finals=sum(finals.values()),novel_groups=sum(n>0 for n in finals.values()))
    if min(sum(n>0 for n in finals.values()),len(groups))>=2:
        out['forecast'] = fusion.scoring(groups,seed,audit)
    else:
        assert not support
    out['generation'] = fusion.generate(geo,words,{0:law},{0:weights},{0:known},audit,budget,checkpoint,seed+40,view)
    return out


def compare(lines,laws,audit,budget,checkpoint):
    views = {}
    for i,v in enumerate(adapter.VIEWS):
        z = score(lines[v],laws[v],audit,budget,checkpoint,1861000+100*i,v)
        views[v] = z
        checkpoint(dict(view=v,role=TAG,novel_finals=z['novel_finals'],support=z['support']))
    state = fusion.decision(views)
    joint = [m for m in fusion.LAWS if all(a['passes'] for z in views.values()
                                          for a in z['generation']['summary'][m].values())]
    return 'REUSED_COMPLETE_FUSION_'+state,views,joint


def run_once(protected,train_source,grant,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
                budget()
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
                assert (ROOT/fit_path).is_file()
                p,h = protected[view]
                mark(p,h,TAG)
                return scope.transport.read_once(p,h)
            lines,ids,_ = route.query.authorized.transport.query_lines(read,grant,split,audit,budget,checkpoint,owned)
            status,views,joint = compare(lines,laws,audit,budget,checkpoint)
            info = {v:dict(lines=len(q['lines']),words=q['words'],groups=q['groups'],role=TAG,
                           observed_pages=sorted({r['page'] for r in q['lines']}),
                           identity_sha=sha256(encode(q['lines'])).hexdigest()) for v,q in ids.items()}
            result = dict(outcome=status,decision=dict(status=status,joint_generation=joint),role=TAG,
                          views=views,train=fit,query=info)
        budget()
        assert len(encode(result))<=16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(role=TAG,freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    fusion.qualify()
    q = query_rows({'p.1':('g','p',['aa','bb','cc']),'p.2':('g','p',['aa','bb'])})
    assert [r['role'] for r in q]==[0,1,2,0,2]
    assert [r['index'] for r in q]==[1,2,3,1,2]


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    try:
        qualify()
        path = out+'/invented_train.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for row,split,folds in fusion.fixture():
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
            rs = list(route.query.authorized.transport.transport.fake_query(v,groups))
            ends = {r['locus']:r['index'] for r in rs}
            with gzip.open(ROOT/p,'xb') as f:
                for r in rs:
                    r['base'] = list('zzzzzzzzzz' if ends[r['locus']]==r['index'] else 'dalo')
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
        assert receipt['status']=='AUDIT_PASS'
        z = base.readgz(out+'/producer.json.gz')
        assert z['train']['protected_reads']==0
        assert all(p['pages']==34 and p['novel_groups']==17 and p['support'] and p['role']==TAG
                   for p in z['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),protected_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['complete literal probability normalization','role-first refusal and fit-before-query',
                'true final roles and cohort parity','both full invented 17-group phases']))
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
