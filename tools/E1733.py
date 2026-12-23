"""Certify exact optional-width tail bounds across recorded coherent spans."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1729 as tailtest

whole,base,page,edits,aligned,encode = (tailtest.whole,tailtest.base,tailtest.page,
    tailtest.edits,tailtest.aligned,tailtest.encode)
SOURCE = tailtest.SOURCE
OUT = 'results/E1733'
REG = 'data/metadata/E1733_registration.json'
PROTOCOL = 'experiments/E1733_COHERENT_OPTIONAL_WIDTH_TAIL_PROTOCOL.md'
CODE = 'tools/E1733.py'


def add(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


def count(words,audit):
    sizes = [q[1] for w in words if (q:=whole.typed(w,audit))]
    return sum(n==3 for n in sizes),sum(n>=4 for n in sizes),sum(n==6 for n in sizes)


def project(entries,lineage,audit,budget):
    rows = []
    bit = 0
    n_anchors = 0
    for line in lineage['receipts']:
        budget()
        locus,g = line['locus'],line['group']
        a,b = [entries[v][locus]['tokens'] for v in edits.VIEWS]
        anchors = [(i,j) for i,j,x,y,_,_ in line['matched'] if x==y]
        assert all(a[i]==b[j] for i,j in anchors)
        assert all(i<j and k<l for (i,k),(j,l) in zip(anchors,anchors[1:]))
        n_anchors += len(anchors)
        fixed = count([a[i] for i,_ in anchors],audit)
        prev_i,prev_j = 0,0
        original = [],[]
        options = []
        for i,j in [*anchors,(len(a),len(b))]:
            spans = a[prev_i+1:i],b[prev_j+1:j]
            for restore,span in zip(original,spans,strict=True):
                restore.extend(span)
            if spans[0]==spans[1]:
                fixed = add(fixed,count(spans[0],audit))
            else:
                options.append(dict(index=bit,counts=[count(w,audit) for w in spans],
                                    spans=[sha256(encode(w)).hexdigest() for w in spans]))
                bit += 1
            if i<len(a):
                original[0].append(a[i])
                original[1].append(b[j])
            prev_i,prev_j = i,j
        assert original==(a[1:],b[1:])
        rows.append(dict(locus=locus,group=g,fixed=fixed,options=options,
                         original=[count(w,audit) for w in original],tail_sha=[sha256(encode(w)).hexdigest() for w in original]))
    return rows,n_anchors,bit


def combine(left,right,cap,budget):
    cap[0] += len(left)*len(right)
    assert cap[0]<=1_000_000
    budget()
    result = {}
    for x,a in left.items():
        for y,b in right.items():
            assert a&b==0
            q = add(x,y)
            mask = a|b
            result[q] = min(mask,result.get(q,mask))
    return result


def line_projection(q,law):
    three,other,six = q
    if law=='WHOLE_WORD':
        return three,six
    if law=='WHOLE_LINE':
        return int(three>0),int(not three and six>0)
    assert law=='PER_MARK'
    return three,other


def replay(rows,mask,law,excluded=None):
    total = (0,0)
    for row in rows:
        if row['group']==excluded:
            continue
        counts = row['fixed']
        for alt in row['options']:
            counts = add(counts,alt['counts'][int(bool(mask & (1<<alt['index'])))])
        total = add(total,line_projection(counts,law))
    return total


def frontier(rows,audit,cap,budget):
    full = {m:defaultdict(list) for m in tailtest.CAPS}
    for r in rows:
        possible = {tuple(r['fixed']):0}
        order = reversed(r['options']) if audit else r['options']
        for alt in order:
            a,b = map(tuple,alt['counts'])
            choices = {a:0}
            if a!=b:
                choices[b] = 1<<alt['index']
            possible = combine(possible,choices,cap,budget)
        assert all(tuple(q) in possible for q in r['original'])
        for law in full:
            result = {}
            for q,mask in possible.items():
                key = line_projection(q,law)
                result[key] = min(mask,result.get(key,mask))
            full[law][r['group']].append(result)
    result = {}
    for law,groups in full.items():
        result[law] = {}
        for g,states in sorted(groups.items()):
            possible = {(0,0):0}
            for q in reversed(states) if audit else states:
                possible = combine(possible,q,cap,budget)
            result[law][g] = possible
    return result


def bound(rows,states,law,bits,audit,cap,budget):
    p = tailtest.CAPS[law]
    support = {g:min(sum(q) for q in table) for g,table in states.items()}
    n = sum(support.values())
    g = sum(q>0 for q in support.values())
    eligible = n>=15 and g>=8
    def worst(drop):
        total = {(0,0):0}
        order = sorted(states,reverse=audit)
        for group in order:
            if group!=drop:
                total = combine(total,states[group],cap,budget)
        s,f = max(total,key=lambda q:(tailtest.tail(sum(q),q[0],p,audit),-total[q],q))
        mask = total[s,f]
        assert replay(rows,mask,law,drop)==(s,f)
        rate = tailtest.tail(s+f,s,p,audit)
        return dict(success=s,failure=f,mask=hex(mask),bound=str(rate),bound_float=float(rate),states=len(total)),rate
    top,value = worst(None)
    deletions = {}
    worst_deleted = value
    for drop in sorted(states):
        deletions[drop],v = worst(drop)
        worst_deleted = max(worst_deleted,v)
    sources = [replay(rows,mask,law) for mask in (0,(1<<bits)-1)]
    for i,pure in enumerate(sources):
        total = (0,0)
        for r in rows:
            total = add(total,line_projection(r['original'][i],law))
        assert pure==total
    return dict(guaranteed_units=n,guaranteed_groups=g,supported=eligible,support_by_group=support,full_worst=top,
                worst_deleted=str(worst_deleted),worst_deleted_float=float(worst_deleted),group_deletions=deletions,
                pure=sources,contradicts=eligible and worst_deleted<=tailtest.THRESHOLD)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision={},laws={},source_policy_counts=policy)
    rows,anchors,choices = project(entries,lineage,audit,budget)
    assert owned or (anchors==4665 and len(rows)==679)
    cap = [0]
    states = frontier(rows,audit,cap,budget)
    laws = {}
    for law,g in states.items():
        laws[law] = bound(rows,g,law,choices,audit,cap,budget)
        checkpoint(dict(law=law,guaranteed_units=laws[law]['guaranteed_units'],supported=laws[law]['supported']))
    rejected = [m for m in laws if laws[m]['contradicts']]
    unsupported = [m for m in laws if not laws[m]['supported']]
    status = ('ALL_THREE_COHERENT_CONTRADICTIONS' if len(rejected)==3 else 'PARTIAL_COHERENT_CONTRADICTION' if rejected
              else 'UNASSESSABLE' if len(unsupported)==3 else 'UNRESOLVED')
    checkpoint(dict(phase_transitions=cap[0]))
    return dict(outcome=status,decision=dict(rejected=rejected,unassessable=unsupported),laws=laws,
                anchors=anchors,choices=choices,lines=len(rows),lineage=rows,source_policy_counts=policy)


def qualify():
    rows = [dict(group='a',fixed=(0,0,0),options=[dict(index=0,counts=[(1,0,0),(0,1,1)]),
             dict(index=1,counts=[(1,0,0),(0,1,0)])],original=[(2,0,0),(0,2,1)]),
            dict(group='b',fixed=(1,0,0),options=[dict(index=2,counts=[(0,1,0),(1,0,0)])],original=[(1,1,0),(2,0,0)])]
    expected = {law:{replay(rows,i,law) for i in range(8)} for law in tailtest.CAPS}
    for audit in (False,True):
        states = frontier(rows,audit,[0],lambda:None)
        for law,by_group in states.items():
            full = combine(by_group['a'],by_group['b'],[0],lambda:None)
            assert set(full)==expected[law]
            for q,m in full.items():
                assert q==replay(rows,m,law)
                assert m==min(i for i in range(8) if replay(rows,i,law)==q)
            r = bound(rows,by_group,law,3,audit,[0],lambda:None)
            brute = max(tailtest.tail(s+f,s,tailtest.CAPS[law],False) for s,f in expected[law])
            assert not r['supported'] and r['full_worst']['bound']==str(brute)


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for r,split,folds in whole.fixture():
        words = list(r['tokens'])
        if r['source']=='IT' and r['source_line_start']%43==0:
            words[1] = 'd'+'i'*6+'n'
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield r | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<120
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['choices']>0 and all(x['guaranteed_units']>=15 for x in r['laws'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['brute finite choice set with sixes','line and word distinction','exact replay of worst masks',
                       'opposite composition order and full invented alignment']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
