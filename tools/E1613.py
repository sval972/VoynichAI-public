"""Test prediction of a fully hidden internal sign with all alternatives available."""

from collections import Counter, defaultdict
from fractions import Fraction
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
from src.statistics import hidden_sign_context as model
from tools import E1607 as prior
from tools.E1595 import read_archive
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,convert = prior.base,prior.encode,prior.convert
OUT = 'results/E1613'
REG = 'data/metadata/E1613_registration.json'
PROTOCOL = 'experiments/E1613_HIDDEN_SIGN_PROTOCOL.md'
SOURCE = prior.prior.SOURCE
CONTRASTS = (('JOINT','ADDITIVE'),('TEMPLATE','JOINT'),('TEMPLATE','ADDITIVE'))
COHORTS = ('ALL','UNSEEN_MASK')


def project(records,budget):
    rows,ledger,counts = [],[],Counter()
    for locus,r in sorted(records.items()):
        budget()
        tail = r['tokens'][1:]
        ident = {k:r[k] for k in ('page','group','fold')}
        ledger.append(ident | dict(locus=locus,source=r['role'],tail_words=len(tail),
                                   tail_sha256=sha256(encode(tail)).hexdigest()))
        for i,word in enumerate(tail,1):
            if len(word)<6 or set(word)-set(model.ALPHABET):
                counts['TOO_SHORT_OR_OUTSIDE_ALPHABET'] += 1
                continue
            counts['ADMITTED_WORDS'] += 1
            role = 'FIRST' if i==1 else 'LAST' if i==len(tail) else 'BODY'
            rows.extend(ident | dict(locus=locus,position=i) | t for t in model.targets(word,role))
    assert len(rows)==2*counts['ADMITTED_WORDS']
    return rows,ledger,dict(counts)


def prepare(rows,budget,limits):
    sources,seen,receipt = {},{},{}
    for fold in sorted({r['fold'] for r in rows}):
        budget()
        fitting = [r for r in rows if r['fold']!=fold]
        sources[fold] = fitting
        seen[fold] = {(r['shape'],r['masked']) for r in fitting}
        receipt[str(fold)] = dict(groups=sorted({r['group'] for r in fitting}),targets=len(fitting),
                                  templates=len(seen[fold]))
    query = []
    for row in rows:
        fold = row['fold']
        assert row['group'] not in receipt[str(fold)]['groups']
        query.append(row | dict(unseen=(row['shape'],row['masked']) not in seen[fold]))
    support = {}
    for k in COHORTS:
        cohort = [r for r in query if k=='ALL' or r['unseen']]
        support[k] = dict(targets=len(cohort),groups=len({r['group'] for r in cohort}))
    support['passes'] = all(support[k]['targets']>=n and support[k]['groups']>=g
                            for k,(n,g) in zip(COHORTS,limits,strict=True))
    return query,sources,receipt,support


def score(query,training,receipt,audit,index,budget):
    models = {f:model.fit(rs) for f,rs in training.items()}
    rows,cache = [],{}
    for r in query:
        budget()
        key = r['fold'],r['shape'],r['masked']
        if key not in cache:
            p = model.forecast(r,models[r['fold']],audit)
            digest = sha256(encode({k:{s:str(x) for s,x in q.items()} for k,q in p.items()})).hexdigest()
            cache[key] = p,digest
        p,digest = cache[key]
        if r['unseen']:
            assert p['TEMPLATE']==p['JOINT']
        truth = r['true']
        best = {law:max(q.values()) for law,q in p.items()}
        top = {law:[s for s,x in q.items() if x==best[law]] for law,q in p.items()}
        rows.append(r | dict(probabilities={k:str(q[truth]) for k,q in p.items()},posterior_sha256=digest,
                             unique_correct={k:v==[truth] for k,v in top.items()},
                             ties={k:len(v)>1 for k,v in top.items()}))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    output = {}
    for i,k in enumerate(COHORTS):
        groups = defaultdict(list)
        ranks = {law:Counter() for law in model.LAWS}
        for r in rows:
            if k=='ALL' or r['unseen']:
                groups[r['group']].append({name:Fraction(x) for name,x in r['probabilities'].items()})
                for law in model.LAWS:
                    ranks[law]['unique_correct'] += r['unique_correct'][law]
                    ranks[law]['ties'] += r['ties'][law]
        contrasts = {}
        for a,b in CONTRASTS:
            data = []
            for g,rs in sorted(groups.items()):
                ratios = [r[a]/r[b] for r in rs]
                gain = fsum(log2(x.numerator)-log2(x.denominator) for x in ratios)
                data.append(dict(group=g,glyphs=len(rs),gain_bits=gain))
            c = bootstrap(data,1613000+10*index+i)
            c['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs'] < -1e-10 for r in data)
            contrasts[a+'_'+b] = c | dict(groups=data)
        output[k] = dict(contrasts=contrasts,ranks=ranks)
    return dict(scored=rows,training=receipt,channels=output)


def decision(views):
    local,template,additive = [],[],[]
    for v in views.values():
        all_scores,unseen = (v['channels'][k]['contrasts'] for k in COHORTS)
        joint,whole,combined = (all_scores[a+'_'+b]['summary'] for a,b in CONTRASTS)
        new = unseen['JOINT_ADDITIVE']['summary']
        local.append(min(joint['mean'],new['mean'])>.02 and min(joint['low'],new['low'])>1e-10)
        template.append(min(whole['mean'],combined['mean'])>.02 and min(whole['low'],combined['low'])>1e-10)
        additive.append(max(joint['mean'],combined['mean'],new['mean'])<-.02 and
                        max(joint['high'],combined['high'],new['high'])<-1e-10)
    if all(local) and all(template):
        return 'LOCAL_INTERACTION_AND_TEMPLATE_INFORMATION'
    if all(local):
        return 'PRODUCTIVE_LOCAL_INTERACTION_FOR_HIDDEN_SIGN'
    if all(template):
        return 'FULL_TEMPLATE_INFORMATION_FOR_HIDDEN_SIGN'
    if all(additive):
        return 'ADDITIVE_FLANKS_FAVORED_FOR_HIDDEN_SIGN'
    return 'UNRESOLVED_HIDDEN_SIGN_CONTEXT'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=((150,15),(50,12))):
    entries,policy = convert.parse_records(raw,split,folds,audit,budget,owned)
    frame = {v:project(r,budget) for v,r in entries.items()}
    prepared = {v:prepare(r[0],budget,limits) for v,r in frame.items()}
    support = {v:x[3] | dict(coverage=frame[v][2]) for v,x in prepared.items()}
    checkpoint(dict(stage='HIDDEN_SIGN_SUPPORT',support=support))
    result = dict(support=support,original_lines={v:r[1] for v,r in frame.items()},source_policy_counts=policy)
    if not all(s['passes'] for s in support.values()):
        return result | dict(outcome='UNASSESSABLE_HIDDEN_SIGN_SUPPORT')
    views = {}
    for i,(v,(query,training,receipt,_)) in enumerate(prepared.items()):
        views[v] = score(query,training,receipt,audit,i,budget)
        checkpoint(dict(stage='HIDDEN_SIGN_VIEW_COMPLETE',view=v))
    return result | dict(outcome=decision(views),views=views)


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p = folder+'/invented.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        t = dict(shape=('BODY',6,0),previous='c',following='c',masked='c*cxyz',true='a')
        invention = [t | dict(previous=a,following=b,true=s,masked=a+'*'+b+'zzz')
                     for a,b,s in (('c','c','a'),('c','d','b'),('d','c','b'),('d','d','a'))]
        fitted = model.fit(invention*8)
        p0 = model.forecast(t,fitted)
        assert p0==model.forecast(t,fitted,True)
        assert p0['ADDITIVE']['a']==p0['ADDITIVE']['b']
        assert p0['JOINT']['a']>p0['ADDITIVE']['a'] and p0['JOINT']==p0['TEMPLATE']
        assert set(p0['JOINT'])==set(model.ALPHABET)
        _,raw,split,folds = prior.fixture()
        with (ROOT/p).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            result = evaluate(read_archive(p,base.sha(p),True),split,folds,audit,noop,noop,True,((1,1),(1,1)))
            assert all(s['ALL']['targets']==32 and s['UNSEEN_MASK']['targets']==4 for s in result['support'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_HIDDEN_SIGN_SUPPORT'
        checks = dict(status='PASS',actual_gzip_json_lines=True, all_26_signs_positive=True,
                      crossed_flank_interaction_known_answer=True, unseen_mask_backoff=True,
                      two_targets_per_word=True, support_refusal=True, complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1613.py','src/statistics/hidden_sign_context.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = read_archive(p,digest,True)
            role = prior.prior.prior.prior.previous
            result = evaluate(raw,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),consumed=consumed,
                   remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
