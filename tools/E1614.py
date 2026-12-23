"""Freeze TRAIN missing-sign tables, then transport under the exact standing grant."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1307 as scope, E1613 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,convert,model = prior.base,prior.encode,prior.convert,prior.model
OUT = 'results/E1614'
PARAMETERS = OUT+'/parameters'
PARAM_REG = 'data/metadata/E1614_parameter_registration.json'
REG = 'data/metadata/E1614_registration.json'
AUTH = 'data/metadata/E1614_standing_authority_application.json'
PROTOCOL = 'experiments/E1614_HIDDEN_SIGN_VAL_PROTOCOL.md'
GRANT = scope.transport.GRANT
VIEWS = convert.VIEWS
EXPECTED = {'ZL_EVA':(307,2022,10962,17),'IT_EVA':(702,5130,26562,17)}
TAG = 'VAL_EXPOSED_NEVER_TRAIN_DESIGN'


def pack(fitted):
    return [[(k,dict(v)) for k,v in sorted(t.items())] for t in fitted]


def tuple_keys(value):
    return tuple(map(tuple_keys,value)) if isinstance(value,list) else value


def unpack(tables):
    assert len(tables)==5
    result = []
    for rows in tables:
        table = {tuple_keys(k):Counter(v) for k,v in rows}
        assert len(table)==len(rows)
        assert all(not set(v)-set(model.ALPHABET) and all(type(n) is int and n>0 for n in v.values()) for v in table.values())
        result.append(table)
    return result


def fit_parameters(raw,split,folds,audit,budget,owned=False):
    records,policies = convert.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for v,items in records.items():
        rows,ledger,counts = prior.project(items,budget)
        if not owned:
            assert (len(ledger),len(rows))=={'ZL_EVA':(682,4082),'IT_EVA':(1575,9622)}[v]
        fitted = model.fit(reversed(rows) if audit else rows)
        views[v] = dict(tables=pack(fitted),lines=ledger,coverage=counts,targets=len(rows),
                        groups=sorted({r['group'] for r in ledger}))
    return dict(outcome='FROZEN_HIDDEN_SIGN_TRAIN_PARAMETERS',protected_payload_reads=0,
                views=views,source_policy_counts=policies)


def validate_parameters(saved,grant,split):
    assert saved['outcome']=='FROZEN_HIDDEN_SIGN_TRAIN_PARAMETERS' and saved['protected_payload_reads']==0
    assert set(saved['views'])==set(VIEWS)
    fitted = {}
    for v,r in saved['views'].items():
        assert sorted({x['group'] for x in r['lines']})==r['groups']
        assert not set(r['groups']).intersection(grant['groups'])
        assert all(split[g]['split']=='train' for g in r['groups'])
        t = unpack(r['tables'])
        assert all(sum(v.total() for v in tab.values())==r['targets'] for tab in t)
        fitted[v] = t
    return fitted


def ledger(raw,grant,split,audit):
    parser = scope.transport.oracle.project if audit else scope.transport.production.project
    return parser(BytesIO(raw),grant,split,scope.base.ALPHABET)


def project(lines,fitted,budget,limits):
    rows,identities,coverage = [],[],Counter()
    for r in lines:
        budget()
        tail = r['tail'].split(' ')
        identity = {k:r[k] for k in ('locus','page','group','source_index','analysis_role')}
        identities.append(identity | dict(tail_words=len(tail),tail_sha256=sha256(encode(tail)).hexdigest()))
        for i,w in enumerate(tail,1):
            if len(w)<6 or set(w)-set(model.ALPHABET):
                coverage['TOO_SHORT_OR_OUTSIDE_ALPHABET'] += 1
                continue
            coverage['ADMITTED_WORDS'] += 1
            role = 'FIRST' if i==1 else 'LAST' if i==len(tail) else 'BODY'
            for q in model.targets(w,role):
                novel = (q['shape'],q['masked']) not in fitted[-1]
                rows.append(identity | q | dict(position=i,unseen=novel))
    support = {}
    for key in prior.COHORTS:
        subset = [r for r in rows if key=='ALL' or r['unseen']]
        support[key] = dict(targets=len(subset),groups=len({r['group'] for r in subset}))
    support['passes'] = all(support[k]['targets']>=n and support[k]['groups']>=g
                            for k,(n,g) in zip(prior.COHORTS,limits,strict=True))
    return rows,identities,support | dict(coverage=coverage)


def score(rows,fitted,audit,index,budget):
    scored,cache = [],{}
    for r in rows:
        budget()
        key = r['shape'],r['masked']
        if key not in cache:
            p = model.forecast(r,fitted,audit)
            digest = sha256(encode({k:{s:str(x) for s,x in q.items()} for k,q in p.items()})).hexdigest()
            cache[key] = p,digest
        p,digest = cache[key]
        if r['unseen']:
            assert p['TEMPLATE']==p['JOINT']
        truth = r['true']
        best = {k:max(q.values()) for k,q in p.items()}
        ranks = {k:[s for s,x in q.items() if x==best[k]] for k,q in p.items()}
        scored.append({k:r[k] for k in ('locus','page','group','source_index','position','shape','unseen')}
                      | dict(mask_sha256=sha256(encode(key)).hexdigest(),posterior_sha256=digest,
                             actual={k:str(q[truth]) for k,q in p.items()},
                             unique_correct={k:x==[truth] for k,x in ranks.items()},
                             ties={k:len(x)>1 for k,x in ranks.items()}))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    channels = {}
    for i,channel in enumerate(prior.COHORTS):
        groups,ranks = defaultdict(list),{law:Counter() for law in model.LAWS}
        for r in scored:
            if channel=='ALL' or r['unseen']:
                groups[r['group']].append({k:Fraction(x) for k,x in r['actual'].items()})
                for law in model.LAWS:
                    ranks[law]['unique_correct'] += r['unique_correct'][law]
                    ranks[law]['ties'] += r['ties'][law]
        contrasts = {}
        for a,b in prior.CONTRASTS:
            data = []
            for group,rs in sorted(groups.items()):
                ratios = [p[a]/p[b] for p in rs]
                value = fsum(log2(x.numerator)-log2(x.denominator) for x in ratios)
                data.append(dict(group=group,glyphs=len(rs),gain_bits=value))
            c = bootstrap(data,1614000+10*index+i)
            c['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs'] < -1e-10 for r in data)
            contrasts[a+'_'+b] = c | dict(groups=data)
        channels[channel] = dict(contrasts=contrasts,ranks=ranks)
    return dict(scored=scored,channels=channels)


def evaluate(saved,read,grant,split,audit,budget,checkpoint,owned=False,limits=((150,15),(50,12))):
    fitted = validate_parameters(saved,grant,split)
    projected = {}
    for v in VIEWS:
        lines = ledger(read(scope.val_path(v)),grant,split,audit)
        groups = {r['group'] for r in lines}
        assert groups==set(grant['groups'])
        assert owned or (len(lines),sum(r['K']-1 for r in lines),sum(r['observed_glyphs'] for r in lines),len(groups))==EXPECTED[v]
        projected[v] = project(lines,fitted[v],budget,limits)
    support = {v:p[2] for v,p in projected.items()}
    checkpoint(dict(stage='FROZEN_VAL_HIDDEN_SIGN_SUPPORT',support=support,role=TAG))
    output = dict(role=TAG,support=support,identities={v:p[1] for v,p in projected.items()})
    if not all(s['passes'] for s in support.values()):
        return output | dict(outcome='UNASSESSABLE_HIDDEN_SIGN_TRANSPORT_SUPPORT')
    views = {}
    for i,(v,p) in enumerate(projected.items()):
        views[v] = score(p[0],fitted[v],audit,i,budget)
        checkpoint(dict(stage='FROZEN_VAL_HIDDEN_SIGN_VIEW_COMPLETE',view=v,role=TAG))
    tests = [x['contrasts']['JOINT_ADDITIVE']['summary'] for v in views.values() for x in v['channels'].values()]
    outcome = ('TRANSPORTED_LOCAL_INTERACTION_FOR_HIDDEN_SIGN' if all(s['mean']>.02 and s['low']>1e-10 for s in tests)
               else 'UNRESOLVED_LOCAL_INTERACTION_TRANSPORT')
    return output | dict(outcome=outcome,views=views)


def qualify_scope():
    grant = base.load(GRANT)
    common = {k:grant[k] for k in ('sources','groups','pages')} | dict(passes_per_file=dict(producer=1,auditor=1))
    auth = common | dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True)
    scope.check_scope(common,grant,auth)
    for changed in (common | dict(groups=grant['groups']+['f57']),
                    common | dict(pages=grant['pages']+['f57r']),
                    common | dict(passes_per_file=dict(producer=2,auditor=1)),
                    common | dict(sources=grant['sources']|{'outside':'0'*64})):
        try:
            scope.check_scope(changed,grant,auth)
        except AssertionError:
            pass
        else:
            raise AssertionError('scope expansion accepted')


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(protected_payload_reads=0))
    try:
        qualify_scope()
        _,raw,split,folds = prior.prior.fixture()
        train = folder+'/invented_train.jsonl.gz'
        with (ROOT/train).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        val_group,page = 'ownedval','f8r'
        split[val_group] = dict(split='validation',pages=[page])
        grant = dict(groups=[val_group],pages=[page])
        paths = {}
        words = ('oabfcy','oadgcy','oabecy')
        def invented_ledger():
            for j,w in enumerate(words,1):
                yield dict(source_index=1,locus=page+'.1',index=j,page=page,group=val_group,base=list(w),
                           role='UNUSED',q=False,y='UNUSED',excluded=False,analysis_role='validation')
        data = b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in invented_ledger())
        for v in VIEWS:
            paths[scope.val_path(v)] = f'{folder}/{v}.jsonl.gz'
            with (ROOT/paths[scope.val_path(v)]).open('xb') as stream:
                stream.write(gzip.compress(data,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            result = fit_parameters(prior.read_archive(train,base.sha(train),True),split,folds,audit,noop,True)
            finalize(result,audit,'0'*40,folder+'/parameter_replay',[],0.,0)
            path = folder+'/parameter_replay/producer.json.gz'
            trained = prior.read_archive(path,base.sha(path),False)
            get = lambda p:prior.read_archive(paths[p],base.sha(paths[p]),True)
            result = evaluate(trained,get,grant,split,audit,noop,noop,True,((1,1),(1,1)))
            assert result['role']==TAG and all(s['ALL']['targets']==6 for s in result['support'].values())
            assert 'views' in result
            receipt = finalize(result,audit,'0'*40,folder+'/val_replay',[],0.,0)
            wrong = data.replace(b'"ownedval"',b'"outside"',1).replace(b'"base":[',b'"base":INVALID[',1)
            try:
                ledger(wrong,grant,split,audit)
            except (ValueError,AssertionError) as e:
                assert not isinstance(e,json.JSONDecodeError)
            else:
                raise AssertionError('outside spelling decoded')
        checks = dict(status='PASS',protected_payload_reads=0,actual_train_jsonl_model_json_and_val_jsonl=True,
                      frozen_parameter_roundtrip=True,scope_expansion_refused=True,role_before_spelling=True,
                      full_saved_audit=True,maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(type=type(error).__name__,error=str(error),protected_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    parameters = '--parameters' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg_path,out = (PARAM_REG,PARAMETERS) if parameters else (REG,OUT)
    reg = base.load(reg_path)
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    pinned = (reg_path,PROTOCOL,'tools/E1614.py','src/statistics/hidden_sign_context.py')
    for path in pinned if parameters else (*pinned,AUTH):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    role = prior.prior.prior.prior.prior.previous
    split,folds = base.load(role.SPLIT),base.load(role.FOLDS)['folds']
    if parameters:
        assert reg['sources']==prior.SOURCE and reg['protected_passes']==0
        allowed = reg['sources']
    else:
        grant,auth = base.load(GRANT),base.load(AUTH)
        scope.check_scope(reg,grant,auth)
        assert auth['question_item_id']==grant['question_item_id']
        assert auth['standing_grant_sha256']==base.sha(GRANT)
        assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha('tools/E1614.py')
        assert auth['parameters']==reg['parameters']
        p = PARAMETERS+'/producer.json.gz'
        assert set(reg['parameters'])=={p}
        assert base.load(PARAMETERS+'/auditor_complete.json')['status']=='AUDIT_PASS'
        assert base.load(PARAMETERS+'/producer_complete.json')['outputs']==reg['parameters']
        allowed = reg['parameters'] | grant['sources']
    base.write(f'{out}/{phase}_started.json',dict(freeze_commit=freeze,sources=allowed,
                   role='TRAIN_PARAMETERS' if parameters else TAG))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
                ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def read(path,records):
                budget()
                assert path in allowed and path not in consumed
                journal.write(encode(dict(path=path,sha256=allowed[path])))
                journal.flush()
                consumed.append(path)
                return prior.read_archive(path,allowed[path],records)

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            if parameters:
                result = fit_parameters(read(next(iter(allowed)),True),split,folds,audit,budget)
            else:
                result = evaluate(read(p,False),lambda path:read(path,True),grant,split,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),consumed=consumed,
                   remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
