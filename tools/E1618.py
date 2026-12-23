"""Bound in-line near adjacency over all intact paired reading choices."""

from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import line_near_adjacency as model
from tools import E1515 as bound
from tools import E1617 as prior

base,encode,edits = prior.base,prior.encode,prior.edits
OUT = 'results/E1618'
REG = 'data/metadata/E1618_registration.json'
PROTOCOL = 'experiments/E1618_NEAR_ADJACENCY_READING_PROTOCOL.md'
SOURCE = prior.SOURCE


def project(entries,audit,budget):
    indexes = {}
    for v,rows in entries.items():
        output = {}
        for index,(locus,r) in enumerate(sorted(rows.items())):
            budget()
            w,u = r['tokens'][1:],r['units'][1:]
            n,e,k = model.measure(w,u,audit)
            output[locus] = {key:r[key] for key in ('page','group','fold','role','unit_span_digest')} | dict(
                locus=locus,source_index=index,tail_words=len(w),junctions=len(w)-1,tail_digest=edits.sha256(encode(w)).hexdigest(),
                grouped_sha256=edits.sha256(encode(u)).hexdigest(),counts=list(map(list,zip(map(len,w),map(len,u),strict=True))),
                observed_near=n,expected_near_exact=str(e),delta_exact=str(n-e),mobile_junctions=k)
        indexes[v] = output
    return indexes


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(300,30,60,15)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    indexes = project(entries,audit,budget)
    matched = bound.align(indexes)
    cohort = matched['paired']
    views = bound.base.VIEWS
    assert set(views)==set(indexes)
    support = matched['support']
    if not owned:
        assert support['paired_loci']==679 and support['matched_tail_words']=={'ZL_EVA':4968,'IT_EVA':5023}
    support['mobile'] = {}
    for i,v in enumerate(views):
        active = [r for r in cohort if r['options'][i]['mobile_junctions']]
        support['mobile'][v] = dict(lines=len(active),groups=len({r['group'] for r in active}),
                                     junctions=sum(r['options'][i]['mobile_junctions'] for r in active))
    n,g,m,k = limits
    support['passes'] = (len(cohort)>=n and support['groups']>=g and
                         all(r['lines']>=m and r['groups']>=k for r in support['mobile'].values()))
    checkpoint(dict(stage='NEAR_ADJACENCY_SUPPORT',support=support))
    data = matched | dict(original_rows={v:list(xs.values()) for v,xs in indexes.items()},source_policy_counts=policy)
    if not support['passes']:
        return data | dict(outcome='UNASSESSABLE_NEAR_ADJACENCY_SUPPORT')
    r,_ = bound.analyze(data,audit,budget,checkpoint)
    floor,ceiling = Fraction(r['floor_exact']),Fraction(r['ceiling_exact'])
    if floor>1 and r['floor_bootstrap']['summary']['low']>1e-9:
        outcome = 'ROBUST_NEAR_ADJACENCY_EXCESS'
    elif ceiling<-1 and r['ceiling_bootstrap']['summary']['high']<-1e-9:
        outcome = 'ROBUST_NEAR_ADJACENCY_AVOIDANCE'
    elif floor<=0<=ceiling:
        outcome = 'NEAR_ADJACENCY_SIGN_NOT_FIXED_BY_RECORDED_READINGS'
    else:
        outcome = 'UNRESOLVED_NEAR_ADJACENCY_MARGIN'
    return r | dict(outcome=outcome)


def fixture():
    raw,split,folds = prior.fixture()
    rows = []
    for line in raw.splitlines():
        r = json.loads(line)
        w = ['yyy','aac','aaa','abb','aab','bbb']
        if r['source']=='IT' and r['locus_id'].endswith('.2'):
            w = ['yyy','aac','aaa','aab','abb','bbb','ccc']
        seq = [['A'+str('abcy'.index(c)+1) for c in word] for word in w]
        spans = [[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(units)] for units in seq]
        rows.append(r | dict(tokens=w,units=seq,spans=spans))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        bound.core.selfcheck(False)
        for w,u in [(['aac','aaa','abb','aab','bbb'],None),
                    (['aac','aaa','abb','aab','bbb'],['xx','xx','zz','xz','zz']),
                    (['qaa','aay','aaa','aay','abb'],None)]:
            u = u or w
            unique = sorted({tuple(p) for p in model.slot_blocks(w,u)})
            counts = []
            for orders in product(*(permutations(xs) for xs in unique)):
                assignment = {i:j for xs,ys in zip(unique,orders,strict=True) for i,j in zip(xs,ys,strict=True)}
                counts.append(sum(model.edit_one(w[assignment[i]],w[assignment[i+1]],True) and
                                  model.edit_one(u[assignment[i]],u[assignment[i+1]],True) for i in range(len(w)-1)))
            measured = model.measure(w,u)
            assert measured==model.measure(w,u,True) and measured[1]==Fraction(sum(counts),len(counts))
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1,1,1))
            assert r['support']['passes'] and 'floor' in r
            assert any(p['options'][0]['junctions']!=p['options'][1]['junctions'] for p in r['paired'])
            receipt = prior.prior.finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_NEAR_ADJACENCY_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,exact_shuffle_oracle=True,paired_mixed_denominators=True,
                      support_refusal=True,direct_vs_dp_edits=True,gzip_json_lines=True,
                      complete_candidate=True,maximum_owned_delta=receipt['maximum_audit_delta'])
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
    for path in (REG,PROTOCOL,'tools/E1618.py','src/statistics/line_near_adjacency.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,prior.prior.working_set())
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
        print(json.dumps(prior.prior.finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
