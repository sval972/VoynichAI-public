"""Enumerate whole-tail boundary paths under arbitrary and role-supported word codes."""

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
from src.statistics import complete_tail_code as model
from tools import E1599 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base, encode, convert = prior.base, prior.encode, prior.convert
OUT = 'results/E1600'
REG = 'data/metadata/E1600_registration.json'
PROTOCOL = 'experiments/E1600_COMPLETE_TAIL_CODE_PROTOCOL.md'
SOURCE = prior.SOURCE


def paired(entries, budget, owned):
    a, b = (entries[v] for v in convert.VIEWS)
    ledger, incidence, support, forms = [], defaultdict(set), defaultdict(lambda:defaultdict(set)), {}
    for locus in sorted(a.keys() | b.keys()):
        budget()
        left, right = a.get(locus), b.get(locus)
        readings = {v:r['role'] for v,r in zip(convert.VIEWS,(left,right),strict=True) if r is not None}
        entry = dict(locus=locus,readings=readings)
        if not left or not right:
            ledger.append(entry | dict(disposition='SINGLE_READING'))
            continue
        assert all(left[k] == right[k] for k in ('group','page','fold'))
        group, page, fold = (left[k] for k in ('group','page','fold'))
        entry |= dict(group=group,page=page,fold=fold)
        tail = left['tokens'][1:]
        if tail != right['tokens'][1:]:
            ledger.append(entry | dict(disposition='TAIL_DISAGREEMENT',
                          word_counts=[len(tail),len(right['tokens'])-1]))
            continue
        for i,w in enumerate(tail,1):
            shape = tuple(tuple(row['units'][i]) for row in (left,right))
            assert forms.setdefault(w,shape) == shape
            incidence[w].add(group)
            support[w][fold].add('FIRST' if i==1 else 'LAST' if i==len(tail) else 'BODY')
        ledger.append(entry | dict(disposition='PAIRED_AGREED_TAIL',tail=tail))
    inventory = {w:forms[w] for w, groups in incidence.items() if len(groups)>=2}
    if not owned:
        assert sum('fold' in r for r in ledger)==679
        assert sum('tail' in r for r in ledger)==441
        assert len(inventory)==338 and sum(len(r.get('tail',[])) for r in ledger)==3063
    return ledger, inventory, forms, support


def exact_law(streams, inventory, roles, tail, positions, audit, budget):
    paths, final = model.graph(streams,inventory,roles,audit,budget)
    assert final == positions[-1]
    cases = model.summarize(paths,final,audit)
    local = model.local_only(paths,positions,audit)
    assert all(k in cases and local[k]<=cases[k][0] for k in local)
    accepted = model.accepts(paths,tail,positions)
    observed_count = len(tail)
    at_count = cases.get(observed_count,(0,[]))[0]
    if accepted:
        assert at_count>=1 and local[observed_count]>=1
    return dict(recorded_accepted=accepted,total=sum(n for n,_ in cases.values()),
                at_recorded_count=at_count,nonlocal_paths=sum(n-local[k] for k,(n,_) in cases.items()),
                nonlocal_at_recorded_count=at_count-local[observed_count],
                paths_by_count={str(k):dict(total=n,examples=ex,local_only=local[k])
                                for k,(n,ex) in sorted(cases.items())})


def evaluate_row(entry, inventory, forms, roles, audit, budget):
    tail = entry['tail']
    streams = (''.join(tail), *(tuple(u for word in tail for u in forms[word][v]) for v in range(2)))
    positions = model.recorded_states(tail,forms)
    word = exact_law(streams,inventory,None,tail,positions,audit,budget)
    role = exact_law(streams,inventory,roles,tail,positions,audit,budget)
    assert not role['recorded_accepted'] or word['recorded_accepted']
    assert all(value['total']<=word['paths_by_count'][k]['total'] for k,value in role['paths_by_count'].items())
    assert all(value['local_only']<=word['paths_by_count'][k]['local_only'] for k,value in role['paths_by_count'].items())
    return entry | dict(stream_sha256=sha256(encode(streams)).hexdigest(), total_lengths=list(map(len,streams)),
                        word=word,role=role)


def set_stats(rows):
    return dict(tails=len(rows),groups=len({r['group'] for r in rows}))


def weighted(rows, measure):
    values = defaultdict(list)
    for row in rows:
        values[row['group']].append(measure(row))
    return sum(Fraction(sum(items),len(items)) for items in values.values())/len(values)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned=False, limits=((30,15),(12,8))):
    entries, policies = convert.parse_records(raw,split,folds,audit,budget,owned)
    ledger, inventory, forms, support = paired(entries,budget,owned)
    eligible = {f:{w:set().union(*(rs for k,rs in support[w].items() if k!=f))
                   for w in inventory} for f in set(folds.values())}
    rows = [evaluate_row(entry,inventory,forms,eligible[entry['fold']],audit,budget)
            if 'tail' in entry else entry for entry in ledger]
    tail_rows = [r for r in rows if 'tail' in r]
    admitted = [r for r in tail_rows if r['word']['recorded_accepted']]
    ambiguous = [r for r in admitted if r['word']['total']>=2]
    readiness = dict(agreed=set_stats(tail_rows),admitted=set_stats(admitted),ambiguous=set_stats(ambiguous),
                     inventory=len(inventory),source_policy_counts=policies)
    ready = all(len(q)>=n and len({r['group'] for r in q})>=g
                for q,(n,g) in zip((admitted,ambiguous),limits,strict=True))
    checkpoint(dict(stage='COMPLETE_TAIL_SUPPORT',**readiness))
    output = dict(readiness=readiness,rows=rows)
    if not ready:
        return output | dict(outcome='UNASSESSABLE_COMPLETE_TAIL_SUPPORT')
    summary = {}
    for label in ('word','role'):
        subsets = {
            'recorded_accepted': [r for r in tail_rows if r[label]['recorded_accepted']],
            'no_path': [r for r in tail_rows if r[label]['total']==0],
            'wrong_unique': [r for r in tail_rows if r[label]['total']==1 and not r[label]['recorded_accepted']],
            'correct_unique': [r for r in admitted if r[label]['total']==1 and r[label]['recorded_accepted']],
            'recorded_ambiguous': [r for r in admitted if r[label]['total']>=2 and r[label]['recorded_accepted']],
            'same_count_ambiguous': [r for r in admitted if r[label]['at_recorded_count']>=2 and r[label]['recorded_accepted']],
            'nonlocal_same_count': [r for r in admitted if r[label]['nonlocal_at_recorded_count']>=1 and r[label]['recorded_accepted']],
        }
        summary[label] = {k:set_stats(v) for k,v in subsets.items()}
    preserved = weighted(admitted,lambda r:r['role']['recorded_accepted'])
    recovered = weighted(ambiguous,lambda r:r['role']['recorded_accepted'] and r['role']['total']==1)
    persistent = summary['role']['same_count_ambiguous']['groups']>=8
    useful = preserved>=Fraction(9,10) and recovered>=Fraction(1,2)
    outcome = {
        (True,True):'POSITIONAL_REDUCTION_WITH_PERSISTENT_SAME_COUNT_AMBIGUITY',
        (True,False):'WHOLE_TAIL_SAME_COUNT_AMBIGUITY_PERSISTS',
        (False,True):'POSITIONAL_ELIGIBILITY_REDUCES_WHOLE_TAIL_AMBIGUITY',
        (False,False):'UNRESOLVED_COMPLETE_TAIL_CODE',
    }[persistent,useful]
    checkpoint(dict(stage='COMPLETE_TAIL_PATHS_FINISHED',outcome=outcome))
    return output | dict(outcome=outcome,summary=summary,balanced_recorded_retention=str(preserved),
                         balanced_ambiguous_recovered=str(recovered))


def fixture():
    raw, split, folds = prior.fixture()
    codes = {c:'A'+str(i) for i,c in enumerate('abcdef',1)}
    tails = (['ab','cd','ef'],['a','bc','def'],['ab','c','d','ef'])
    records = []
    for line in raw.splitlines():
        row = json.loads(line)
        locus = row['locus_id']
        if not locus.endswith('.1'):
            continue
        for i,tail in enumerate(tails,1):
            words = ['a',*tail]
            units = [[codes[c] for c in w] for w in words]
            spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(us)] for us in units]
            records.append(row | dict(locus_id=locus[:-1]+str(i),tokens=words,units=units,spans=spans))
    return b''.join(map(encode,records)),split,folds


def qualify():
    from itertools import combinations
    stream = 'abcdef'
    inventory = {w:(tuple(w),tuple(w)) for w in ('ab','cd','ef','a','bc','def','c','d','abcdef')}
    wanted = ['ab','cd','ef']
    positions = model.recorded_states(wanted,inventory)
    streams = stream,tuple(stream),tuple(stream)
    masks = []
    for k in range(2,len(stream)+1):
        for cuts in combinations(range(1,len(stream)),k-1):
            stops = (0,*cuts,len(stream))
            words = tuple(stream[a:b] for a,b in zip(stops[:-1],stops[1:],strict=True))
            if all(w in inventory for w in words):
                masks.append(words)
    for audit in (False,True):
        result = exact_law(streams,inventory,None,wanted,positions,audit,lambda:None)
        assert result['total']==len(masks) and result['recorded_accepted']
        assert result['nonlocal_at_recorded_count']==1 and result['at_recorded_count']==3
        for k, values in result['paths_by_count'].items():
            same = sorted(m for m in masks if len(m)==int(k))
            assert values['examples']==same[:2] and values['total']==len(same)
        roles = dict.fromkeys(inventory,{'FIRST','LAST','BODY'})
        roles['a'] = {'BODY'}
        reduced = exact_law(streams,inventory,roles,wanted,positions,audit,lambda:None)
        assert reduced['nonlocal_at_recorded_count']==0 and reduced['at_recorded_count']==2
        inconsistent = inventory | {'bc': (tuple('bc'),('B','C'))}
        reduced = exact_law(streams,inconsistent,None,wanted,positions,audit,lambda:None)
        assert reduced['at_recorded_count']==2
        shifted = {w:(tuple(code),tuple(w)) for w,code in (
            ('ab','X'),('cdef','YZW'),('a','X'),('b','Y'),('cd','Z'),('ef','W'))}
        states, final = model.graph((stream,tuple('XYZW'),tuple(stream)),shifted,None,audit,lambda:None)
        assert (2,1,2) in states and (2,2,2) in states
        assert {k:v[0] for k,v in model.summarize(states,final,audit).items()}=={2:1,4:1}
    return dict(all_literal_cut_masks_checked=True, one_witness_disagreement_excluded=True,
                nonlocal_excursion_and_same_count=True, forbidden_role_excluded=True,
                same_literal_position_different_grouped_offsets=True)


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p = folder+'/invented.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        checks = qualify()
        raw, split, folds = fixture()
        with (ROOT/p).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            data = prior.prior.prior.prior.read_archive(p,base.sha(p),True)
            result = evaluate(data,split,folds,audit,noop,noop,True,((1,1),(1,1)))
            assert 'summary' in result and result['summary']['role']['nonlocal_same_count']['tails']>=1
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_COMPLETE_TAIL_SUPPORT'
        checks.update(status='PASS', actual_gzip_json_lines=True, complete_candidate=True,
                      role_and_group_membership=True, support_refusal=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(type=type(error).__name__,error=str(error),source_payload_reads=0))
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
    for path in (REG,PROTOCOL,'tools/E1600.py','src/statistics/complete_tail_code.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start, peak, consumed = time.monotonic(),0,[]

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
            raw = prior.prior.prior.prior.read_archive(p,digest,True)
            roles = prior.prior.previous
            result = evaluate(raw,base.load(roles.SPLIT),base.load(roles.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
