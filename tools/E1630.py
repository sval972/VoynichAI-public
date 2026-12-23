"""Bound the established body-order effect after fixing every ordered width vector."""

from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1515 as bound, E1569 as original, E1622 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,edits,core = prior.base,prior.encode,prior.edits,original.core
OUT = 'results/E1630'
REG = 'data/metadata/E1630_registration.json'
PROTOCOL = 'experiments/E1630_FULL_WIDTH_BODY_ORDER_PROTOCOL.md'
SOURCE = prior.SOURCE


def prepare(records,audit,budget,limits):
    vectors = {}
    for r in records.values():
        budget()
        for word,spans in zip(r['tokens'],r['spans'],strict=True):
            vector = tuple(s['end']-s['start'] for s in spans)
            assert all(n>0 for n in vector) and sum(vector)==len(word)
            assert vectors.setdefault(word,vector)==vector
    words = sorted(vectors)
    ids = {w:i for i,w in enumerate(words)}
    flags = [int(w[0]=='q')+2*int(w[-1]=='y') if audit else
             int(w.startswith('q'))+2*int(w.endswith('y')) for w in words]
    features = [dict(word_digest=edits.word_hash(w),length=vectors[w],flags=s) for w,s in zip(words,flags,strict=True)]
    rows = []
    for i,(locus,r) in enumerate(sorted(records.items())):
        budget()
        states = [ids[w] for w in r['tokens']]
        widths = [vectors[w] for w in r['tokens']]
        rows.append({k:r[k] for k in ('group','page','fold','identity')} |
                    dict(locus=locus,source_index=i,states=states,lengths=widths,
                         tail_digest=sha256(encode(r['tokens'])).hexdigest(),
                         spans_sha256=sha256(encode(r['spans'])).hexdigest()))
    support = core.support(rows,flags,audit)
    a,b,c,d = limits
    support['passes'] = (support['opportunities']>=a and support['opportunity_groups']>=b and
                         support['mobile_lines']>=c and support['mobile_groups']>=d)
    return dict(rows=rows,flags=flags,features=features,support=support)


def paired_options(ready,audit,budget):
    indexes,pure = {},{}
    for v,d in ready.items():
        index = {}
        grouped = defaultdict(lambda:[Fraction(),Fraction(),0])
        flags = d['flags']
        for r in d['rows']:
            budget()
            widths = r['lengths']
            joint = r | dict(lengths=[(sum(w),len(w)) for w in widths])
            actual = core.parts(r['states'],flags,audit)[2]
            e_width,e_joint = (core.expected(x,flags,audit)[2] for x in (r,joint))
            j = len(r['states'])-1
            dw,dj = actual-e_width,actual-e_joint
            g = grouped[r['group']]
            g[0] += dw
            g[1] += dj
            g[2] += j
            index[r['locus']] = {k:r[k] for k in ('group','page','fold','locus','source_index','tail_digest','spans_sha256')} | dict(
                tail_words=len(r['states']),junctions=j,delta_exact=str(dw),delta_joint_exact=str(dj),
                observed=actual,expected_width=str(e_width),expected_joint=str(e_joint))
        indexes[v] = index
        n = len(grouped)
        w,j = (1000*sum(a[k]/a[2] for a in grouped.values())/n for k in (0,1))
        pure[v] = dict(width_residual_exact=str(w),joint_residual_exact=str(j),width_minus_joint_exact=str(w-j),
                       group_rows={g:[str(x[0]),str(x[1]),x[2]] for g,x in sorted(grouped.items())})
    return indexes,pure


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(100,20,30,10)):
    entries,policy = prior.read_records(raw,split,folds,audit,budget,owned)
    ready = {v:prepare(records,audit,budget,limits) for v,records in entries.items()}
    s = {v:d['support'] for v,d in ready.items()}
    checkpoint(dict(stage='FULL_WIDTH_ORDER_SUPPORT',support=s))
    if not all(r['passes'] for r in s.values()):
        return dict(outcome='UNASSESSABLE_FULL_WIDTH_ORDER_SUPPORT',views=ready,source_policy_counts=policy)
    full = original.score_condition(ready,audit,budget,checkpoint)
    indexes,pure = paired_options(ready,audit,budget)
    match = bound.align(indexes)
    if not owned:
        assert match['support']['paired_loci']==679 and match['support']['groups']==43
        for v,value in pure.items():
            target = {'ZL_EVA':6.342031,'IT_EVA':5.719206}[v]
            assert abs(float(Fraction(value['joint_residual_exact']))-target)<1e-6
    if match['support']['passes'] or owned:
        bounds,_ = bound.analyze(match,audit,budget,checkpoint)
        floor = Fraction(bounds['floor_exact'])
        supported = floor>5 and bounds['floor_bootstrap']['summary']['low']>1e-9
        outcome = ('FULL_WIDTH_ORDER_EXCESS_ROBUST' if supported and full['outcome']=='CONDITIONAL_BODY_ORDER_EXCESS' else
                   'FULL_WIDTH_ORDER_MIXED_READING_CAN_ERASE' if floor<=0 else 'UNRESOLVED_FULL_WIDTH_ORDER')
    else:
        bounds = match
        outcome = 'UNASSESSABLE_FULL_WIDTH_ALIGNMENT_SUPPORT'
    return dict(outcome=outcome,full=full,paired_bounds=bounds,joint_length_comparison=pure,source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.fixture()
    rows = []
    for line in raw.splitlines():
        r = json.loads(line)
        words = ['a','aa','ay','qy','aa']
        codes = {'a':'A1','y':'A2','q':'A3'}
        units = [[codes[c] for c in word] for word in words]
        spans = [[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(us)] for us in units]
        rows.append(r | dict(tokens=words,units=units,spans=spans))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        core.selfcheck(False)
        bound.core.selfcheck(False)
        flags = [0,2,3,0]
        row = dict(group='owned',source_index=0,states=[0,1,2,3],lengths=[(1,2),(1,2),(2,1),(1,2)])
        joint = row | dict(lengths=[(3,2)]*4)
        assert core.expected(row,flags,False)!=core.expected(joint,flags,False)
        assert core.expected(row,flags,False)==core.expected(row,flags,True)
        raw,split,folds = fixture()
        p = folder+'/invented.jsonl.gz'
        with (ROOT/p).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(p,base.sha(p),True),split,folds,audit,noop,noop,True,(1,1,1,1))
            assert 'floor_exact' in r['paired_bounds']
            assert all(len(d['references'])==199 for d in r['full']['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_FULL_WIDTH_ORDER_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,stronger_width_condition_distinguished=True,
                      exact_body_expectations=True,exact_paired_ratio_certificates=True,all_reference_paths=True,
                      gzip_json_lines=True,support_refusal=True,complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error)))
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
    for path in (REG,PROTOCOL,'tools/E1630.py'):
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
            raw = edits.read_archive(p,digest,True)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
