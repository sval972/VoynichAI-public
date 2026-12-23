"""Transport the common-position repeat certificate under standing VAL authority."""

from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from itertools import groupby
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.common_repeat_alignment import shared_repeats
from tools import E1550 as envelope

base,archive,encode,scope = envelope.base,envelope.archive,envelope.encode,envelope.scope
mathlib = envelope.train.science
OUT = 'results/E1583'
REG = 'data/metadata/E1583_registration.json'
AUTH = 'data/metadata/E1583_standing_authority_application.json'
PROTOCOL = 'experiments/E1583_COMMON_REPEAT_VAL_PROTOCOL.md'
VIEWS = base.VIEWS
EXPECTED = {'ZL_EVA':(307,2022,10962,17),'IT_EVA':(702,5130,26562,17)}
SEED = 1583000
ROW_KEYS = ('source_index','page','locus','group','analysis_role')


def unpack(path,digest):
    return archive.read_once(path,digest,cap=64*1024**2)


def model_body(raw):
    result = json.loads(raw)
    assert result['outcome']=='TRAIN_PARAMETERS'
    return result


def ledger_body(raw,grant,split,audit):
    parser = scope.transport.oracle.project if audit else scope.transport.production.project
    return parser(BytesIO(raw),grant,split,base.ALPHABET)


def locus(row):
    return row['page'],row['locus']


def align_ledgers(ledgers,audit):
    if audit:
        records = sorted(((locus(row),i,row) for i,v in enumerate(VIEWS) for row in ledgers[v]),
                         key=lambda rec:rec[:2])
        joined = []
        for key,items in groupby(records,key=lambda rec:rec[0]):
            pair = {}
            for _,i,row in items:
                assert i not in pair
                pair[i] = row
            joined.append((key,pair.get(0),pair.get(1)))
    else:
        a,b = ({locus(r):r for r in ledgers[v]} for v in VIEWS)
        assert len(a)==len(ledgers[VIEWS[0]]) and len(b)==len(ledgers[VIEWS[1]])
        joined = [(key,a.get(key),b.get(key)) for key in sorted(a.keys()|b.keys())]
    pairs,ledger = [],{v:[] for v in VIEWS}
    for _,a,b in joined:
        matched = a is not None and b is not None
        if matched:
            assert a['group']==b['group'] and a['analysis_role']==b['analysis_role']=='validation'
            pairs.append((a,b))
        for v,row in zip(VIEWS,(a,b),strict=True):
            if row is not None:
                words = row['tail'].split(' ')
                ledger[v].append({k:row[k] for k in ROW_KEYS} | dict(
                    status='COMMON' if matched else 'UNMATCHED',tail_words=len(words),
                    tail_digest=sha256(encode(words)).hexdigest()))
    return pairs,ledger


def event_ledger(pairs,audit,budget):
    groups = {v:{} for v in VIEWS}
    rows = []
    for a,b in pairs:
        budget()
        words = [r['tail'].split(' ') for r in (a,b)]
        distance,total,one,two = shared_repeats(*words,audit)
        entry = dict(page=a['page'],locus=a['locus'],group=a['group'],minimum_distance=distance,
                     paths=str(total),views={})
        for v,r,ws,events in zip(VIEWS,(a,b),words,(one,two),strict=True):
            g = groups[v].setdefault(r['group'],dict(ordinary=0,guaranteed=0,possible=0,opportunities=0))
            g['ordinary'] += len(events)
            g['guaranteed'] += sum(n==total for _,n,_ in events)
            g['possible'] += sum(n>0 for _,n,_ in events)
            g['opportunities'] += len(ws)-1
            entry['views'][v] = dict(source_index=r['source_index'],opportunities=len(ws)-1,
                tail_digest=sha256(encode(ws)).hexdigest(),repeat_targets=[dict(index=i,shared_paths=str(n),
                possible_target_partners=m) for i,n,m in events])
        rows.append(entry)
    return rows,groups


def certify_authority(reg,grant,auth):
    scope.check_scope(reg,grant,auth)
    assert auth['question_item_id']==grant['question_item_id']
    assert reg['models']==envelope.MODELS
    assert auth['standing_grant_sha256']==base.sha(envelope.GRANT)


def qualify_routing():
    grant = base.load(envelope.GRANT)
    basic = {k:grant[k] for k in ('sources','groups','pages')} | dict(passes_per_file=dict(producer=1,auditor=1))
    reg = basic | dict(models=envelope.MODELS)
    auth = basic | dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True,
                       standing_grant_sha256=base.sha(envelope.GRANT),question_item_id=grant['question_item_id'])
    certify_authority(reg,grant,auth)
    altered = [reg|dict(groups=grant['groups']+['f57']),reg|dict(pages=grant['pages']+['f57r']),
               reg|dict(sources=grant['sources']|{'outside':'0'*64}),
               reg|dict(passes_per_file=dict(producer=2,auditor=1)),reg|dict(models={})]
    for changed in altered:
        try:
            certify_authority(changed,grant,auth)
        except AssertionError:
            pass
        else:
            raise AssertionError('Scope expansion accepted')
    toygrant = dict(groups=['ownedval'],pages=['f8r'])
    split = {'ownedval':dict(split='validation',pages=['f8r'])}

    def ledger(specs):
        rows = [dict(source_index=line,locus=f'f8r.{loc}',index=j,page='f8r',group='ownedval',base=list(w),
                     role='UNUSED',q=False,y='UNUSED',excluded=False,analysis_role='validation')
                for line,(loc,words) in enumerate(specs) for j,w in enumerate(words,1)]
        return b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in rows)

    raw = {VIEWS[0]:ledger([(1,('a','a','a')),(2,('a','a','b'))]),
           VIEWS[1]:ledger([(1,('a','a','a','a')),(3,('a','b','b'))])}
    witness = []
    for audit in (False,True):
        parsed = {v:ledger_body(b,toygrant,split,audit) for v,b in raw.items()}
        pairs,identities = align_ledgers(parsed,audit)
        assert len(pairs)==1 and all(sum(r['status']=='UNMATCHED' for r in rows)==1 for rows in identities.values())
        repeated = event_ledger(pairs,audit,lambda:None)
        assert repeated[1][VIEWS[0]]['ownedval']['guaranteed']==2
        assert repeated[1][VIEWS[1]]['ownedval']['guaranteed']==0
        witness.append((pairs,identities,repeated))
        wrong = raw[VIEWS[0]].replace(b'"ownedval"',b'"outside"',1).replace(b'"base":["a"]',b'"base":INVALID',1)
        try:
            ledger_body(wrong,toygrant,split,audit)
        except (AssertionError,ValueError) as e:
            assert not isinstance(e,json.JSONDecodeError)
        else:
            raise AssertionError('Protected role check did not precede spelling')
    assert witness[0]==witness[1]
    return raw,toygrant,split


def evaluate(read,grant,split,audit,budget,checkpoint,owned=False):
    model = model_body(read(envelope.MODEL))
    envelope.prior.prior.validate_groups(model,split,grant)
    parsed = {v:ledger_body(read(scope.val_path(v)),grant,split,audit) for v in VIEWS}
    for v,rows in parsed.items():
        groups = {r['group'] for r in rows}
        assert groups==set(grant['groups'])
        if not owned:
            assert (len(rows),sum(r['K']-1 for r in rows),sum(r['observed_glyphs'] for r in rows),len(groups))==EXPECTED[v]
    pairs,identities = align_ledgers(parsed,audit)
    cells = [(1+a['observed_glyphs'])*(1+b['observed_glyphs']) for a,b in pairs]
    support = dict(common_lines=len(pairs),common_groups=len({a['group'] for a,_ in pairs}),
                   unmatched={v:sum(r['status']=='UNMATCHED' for r in items) for v,items in identities.items()},
                   largest_cells=max(cells,default=0),total_cells=sum(cells))
    support['passes'] = (support['common_lines']>=(1 if owned else 200)
                         and support['common_groups']>=(1 if owned else 12)
                         and support['largest_cells']<=250_000 and support['total_cells']<=8_000_000)
    checkpoint(dict(stage='SUPPORT',**support))
    result = dict(support=support,original_ledger=identities,exposure='VAL_EXPOSED_NEVER_TRAIN_DESIGN',no_query_fit=True)
    if not support['passes']:
        return result | dict(outcome='UNASSESSABLE_COMMON_POSITION_VAL_SUPPORT')
    rows,groups = event_ledger(pairs,audit,budget)
    views = {}
    for i,v in enumerate(VIEWS):
        common = [pair[i] for pair in pairs]
        fit = envelope.analyze(common,model['views'][v],grant,split,audit,SEED,budget,lambda row:None)
        assert fit['groups'].keys()==groups[v].keys()
        by_index = {r['source_index']:r for r in fit['rows']}
        assert len(by_index)==len(rows)
        for row in rows:
            entry = row['views'][v]
            frozen = by_index[entry['source_index']]
            assert (row['page'],row['locus'],row['group'])==(frozen['page'],frozen['locus'],frozen['group'])
            assert entry['tail_digest']==frozen['tail_digest'] and entry['opportunities']==frozen['opportunities']
            assert [r['index'] for r in entry['repeat_targets']]==[t['position'] for t in frozen['targets'] if t['event']]
            entry['six_upper'] = frozen['upper_expected']['six']
        for g,item in groups[v].items():
            ref = fit['groups'][g]
            assert ref['opportunities']==item['opportunities'] and ref['observed_repeat_events']==item['ordinary']
            upper = ref['upper_expected']['six']
            gap = 1000*(item['guaranteed']-Fraction.from_float(upper))/item['opportunities']
            item.update(six_upper=upper,gap_lower=mathlib.float_lower(gap),gap_bound_fraction=str(gap))
        boot = mathlib.exact_bootstrap(groups[v],SEED,audit)
        boot['summary']['negative_groups'] = sum(x['gap_lower'] < -1e-10 for x in groups[v].values())
        totals = {k:sum(r[k] for r in groups[v].values()) for k in ('ordinary','guaranteed','possible','opportunities')}
        views[v] = dict(groups=groups[v],totals=totals,bootstrap=boot,
                        training_parameter_identity=fit['training_parameter_identity'],
                        frozen_lexical_certificate=fit['frozen_lexical_certificate'],
                        six_profile_certificate=fit['six_profile_certificate'])
        checkpoint(dict(stage='VIEW_CERTIFIED',view=v,groups=len(groups[v]),**totals))
    assert views[VIEWS[0]]['bootstrap']['indices']==views[VIEWS[1]]['bootstrap']['indices']
    robust = all(Fraction(v['bootstrap']['summary']['low_bound_fraction'])>2 for v in views.values())
    means = all(Fraction(v['bootstrap']['summary']['mean_bound_fraction'])>2 for v in views.values())
    outcome = ('TRANSPORTED_COMMON_POSITION_OBSTRUCTION' if robust else 'TRANSPORTED_COMMON_POSITION_COHORT_ONLY'
               if means else 'COMMON_POSITION_TRANSPORT_UNRESOLVED')
    return result | dict(outcome=outcome,rows=rows,views=views)


def finalize(result,audit,freeze,out,consumed,seconds,peak):
    assert len(encode(result))<=16*1024**2
    file = out+('/auditor_candidate.json.gz' if audit else '/producer.json.gz')
    assert not (ROOT/file).exists()
    base.write(file,result,True)
    receipt = dict(status='CANDIDATE_UNVERIFIED' if audit else 'COMPLETE',outcome=result['outcome'],
                   freeze_commit=freeze,sources_consumed=consumed,outputs={file:base.sha(file)},
                   seconds=seconds,peak_working_set_bytes=peak,maximum_audit_delta=None)
    if audit:
        base.write(out+'/auditor_candidate.json',receipt)
        producer = out+'/producer.json.gz'
        original = base.load(out+'/producer_complete.json')
        assert original['freeze_commit']==freeze and original['outputs']=={producer:base.sha(producer)}
        maximum = mathlib.compare(base.readgz(file),base.readgz(producer))
        receipt.update(status='AUDIT_PASS',maximum_audit_delta=maximum)
    base.write(out+('/auditor_complete.json' if audit else '/producer_complete.json'),receipt)
    return receipt


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1583.py')))
    start = time.monotonic()
    try:
        raw,grant,split = qualify_routing()
        split.update(trainA=dict(split='train',pages=['trainAr']),trainB=dict(split='train',pages=['trainBr']))
        bundle = dict(alphabet=sorted(base.ALPHABET),counts=dict(aa=10,ay=10,qa=10,a=6,b=4),
                      classes=dict(A=dict(aa=8,ay=4,qa=1,a=2),B=dict(aa=1,ay=4,qa=8,b=1)),
                      class_groups=dict(A=['trainA'],B=['trainB']),prior_A_exact='1/2',train_groups=['trainA','trainB'],
                      lexical=dict(unseen_gate=.5,prior=.5,normalizers=[1.,1.]),support=dict(passes=True),
                      identities=[dict(group=g,page=g+'r') for g in ('trainA','trainB')])
        model = dict(outcome='TRAIN_PARAMETERS',views={v:bundle for v in VIEWS})
        paths = {p:folder+'/'+name+'.gz' for p,name in ((envelope.MODEL,'model'),
                 *((scope.val_path(v),v) for v in VIEWS))}
        bodies = {envelope.MODEL:encode(model)} | {scope.val_path(v):body for v,body in raw.items()}
        for path,body in bodies.items():
            (ROOT/paths[path]).write_bytes(gzip.compress(body,mtime=0))
        digests = {p:base.sha(path) for p,path in paths.items()}
        for audit in (False,True):
            result = evaluate(lambda p:unpack(paths[p],digests[p]),grant,split,audit,lambda:None,
                              lambda row:None,True)
            assert result['support']['common_lines']==1
            assert [x['totals']['guaranteed'] for x in result['views'].values()]==[2,0]
            assert result['outcome']=='COMMON_POSITION_TRANSPORT_UNRESOLVED'
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        checks = dict(status='PASS',source_payload_reads=0,seconds=time.monotonic()-start,
                      scope_expansions_refused=5,role_before_spelling=True,exact_gzip_JSON_and_JSONL_routing=True,
                      full_fit_and_event_certificate=True,saved_candidate_finalizers=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                                                        source_payload_reads=0))
        raise


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = (base.load(p) for p in (REG,envelope.GRANT,AUTH))
    certify_authority(reg,grant,auth)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha('tools/E1583.py')
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,'tools/E1583.py','src/statistics/common_repeat_alignment.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    allowed = reg['models'][phase] | grant['sources']
    split = base.load('data/metadata/folio_split.json')
    with (ROOT/OUT/f'{phase}_started.json').open('x',encoding='utf8') as file:
        file.write(encode(dict(freeze_commit=freeze,sources=allowed,authority_sha256=base.sha(AUTH))).decode())
    start = time.monotonic()
    peak,consumed = 0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start<120, 'TIME_CAP'
        peak = max(peak,envelope.working_set())
        assert peak<512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                consumed.append(path)
                role = 'REUSED_VAL_EXPOSED' if path in grant['sources'] else 'FROZEN_TRAIN_PARAMETERS'
                journal.write(encode(dict(path=path,sha256=allowed[path],role=role)).decode())
                journal.flush()
                return unpack(path,allowed[path])

            def checkpoint(row):
                progress.write(encode(row).decode())
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(read,grant,split,audit,budget,checkpoint)
        assert set(consumed)==set(allowed)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                                                              consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
