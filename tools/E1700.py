"""Certify typed run moments under coherent recorded span alternatives."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1699 as bound

aligned,page,base,edits,encode = bound.aligned,bound.page,bound.base,bound.edits,bound.encode
SOURCE = bound.SOURCE
OUT = 'results/E1700'
REG = 'data/metadata/E1700_registration.json'
PROTOCOL = 'experiments/E1700_COHERENT_WITNESS_RUN_ENVELOPE_PROTOCOL.md'
CODE = 'tools/E1700.py'
SIGNS = bound.SIGNS
ZERO = (0,0,0)


def add(x,y):
    return tuple(a+b for a,b in zip(x,y,strict=True))


def run_counts(words,sign,audit):
    lengths = []
    for w in words:
        if audit:
            lengths.extend(sum(1 for _ in seq) for c,seq in groupby(w) if c==sign)
        else:
            lengths.extend(m.end()-m.start() for m in re.finditer(sign+'+',w))
    return len(lengths),sum(n>=2 for n in lengths),sum(n>=3 for n in lengths)


def project(entries,lineage,audit,budget):
    fixed = {s:defaultdict(lambda:ZERO) for s in SIGNS}
    choices = {s:defaultdict(list) for s in SIGNS}
    receipts = []
    anchors_total,uncertain = 0,0
    for row in lineage['receipts']:
        budget()
        locus,g = row['locus'],row['group']
        a,b = [entries[v][locus]['tokens'] for v in edits.VIEWS]
        anchors = [(i,j) for i,j,h1,h2,_,_ in row['matched'] if h1==h2 and a[i]==b[j]]
        anchors_total += len(anchors)
        assert all(i<j and p<q for (i,p),(j,q) in zip(anchors,anchors[1:]))
        pos_a,pos_b = 0,0
        reconstructed = [[],[]]
        gaps = []
        for k,(i,j) in enumerate([*anchors,(len(a),len(b))]):
            x,y = a[pos_a+1:i],b[pos_b+1:j]
            if x or y:
                uncertain += x!=y
                spec = dict(gap=k,spans=[sha256(encode(words)).hexdigest() for words in (x,y)],
                            tokens=[len(x),len(y)],disagrees=x!=y,counts={})
                for s in SIGNS:
                    p,q = run_counts(x,s,audit),run_counts(y,s,audit)
                    spec['counts'][s] = [p,q]
                    if p==q:
                        fixed[s][g] = add(fixed[s][g],p)
                    else:
                        choices[s][g].append((locus,k,p,q))
                gaps.append(spec)
            reconstructed[0].extend(x)
            reconstructed[1].extend(y)
            if k<len(anchors):
                w = a[i]
                assert w==b[j]
                for s in SIGNS:
                    fixed[s][g] = add(fixed[s][g],run_counts([w],s,audit))
                reconstructed[0].append(w)
                reconstructed[1].append(w)
            pos_a,pos_b = i,j
        assert reconstructed==[a[1:],b[1:]]
        receipts.append(dict(locus=locus,group=g,anchors=anchors,gaps=gaps,
            tail_hashes=[sha256(encode(seq)).hexdigest() for seq in reconstructed]))
    return fixed,choices,receipts,dict(exact_anchors=anchors_total,discordant_gaps=uncertain)


def prune(states):
    out = {}
    previous = None
    best_b = -1
    for (n,a,b),mask in sorted(states.items(),key=lambda r:(r[0][0],r[0][1],-r[0][2])):
        if n!=previous:
            best_b = -1
            previous = n
        if b>best_b:
            out[n,a,b] = mask
            best_b = b
    return out


def frontier(fixed,options,audit,budget,capacity):
    states = {fixed:0}
    order = range(len(options)-1,-1,-1) if audit else range(len(options))
    for j in order:
        budget()
        capacity[0] += 2*len(states)
        assert capacity[0]<=4_000_000
        _,_,a,b = options[j]
        next_states = {}
        for key,mask in states.items():
            for q,flag in ((a,0),(b,1<<j)):
                s = add(key,q)
                chosen = mask|flag
                next_states[s] = min(next_states.get(s,chosen),chosen)
        states = prune(next_states)
        assert len(states)<=200_000
    return states


def replay(fixed,options,mask):
    result = fixed
    for j,(_,_,a,b) in enumerate(options):
        result = add(result,b if mask>>j&1 else a)
    return result


def difference(states):
    x = sum(Fraction(a,n) for n,a,b in states)/len(states)
    y = sum(Fraction(b,n) for n,a,b in states)/len(states)
    return x*x-y,x,y


def assess(fixed,options,index,audit,budget,checkpoint,capacity):
    states,excluded = {},{}
    for g in sorted(fixed.keys()|options.keys()):
        rows = frontier(fixed[g],options[g],audit,budget,capacity)
        if min(n for n,_,_ in rows)==0:
            excluded[g] = 'ZERO_RUN_POSSIBLE'
        else:
            states[g] = rows
        checkpoint(dict(sign=SIGNS[index],group=g,frontier=len(rows)))
    support = dict(groups=len(states),guaranteed_runs=sum(min(n for n,_,_ in p) for p in states.values()),
                   variable_gaps=sum(len(options[g]) for g in states))
    out = dict(support=support,excluded_groups=excluded,
        frontier={g:[[list(x),hex(mask)] for x,mask in sorted(p.items())] for g,p in states.items()},
        choices={g:options[g] for g in states},fixed={g:fixed[g] for g in states})
    if support['groups']<20 or support['guaranteed_runs']<200:
        return out | dict(status='UNASSESSABLE_SUPPORT')
    lines = {g:[(Fraction(2*a,n),-Fraction(b,n),(n,a,b)) for n,a,b in p] for g,p in states.items()}
    lower,t,picked,count = bound.optimum(lines,audit,budget)
    certificates = []
    for g,(state,contribution) in picked.items():
        mask = states[g][state]
        assert replay(fixed[g],options[g],mask)==state
        certificates.append(dict(group=g,glyphs=1,gain_bits=float(contribution),state=state,mask=hex(mask),
                                 contribution=str(contribution)))
    upper,x,y = difference([r['state'] for r in certificates])
    assert lower<=upper
    boot = base.reference_bootstrap if audit else base.bootstrap
    r = boot(certificates,1700000+index)
    r['summary']['negative_groups'] = sum(x['gain_bits']<-1e-10 for x in certificates)
    endpoint = {name:dict(zip(('D','S2','S3'),map(str,difference([
        replay(fixed[g],options[g],(1<<len(options[g]))-1 if i else 0) for g in states])),strict=True))
                for i,name in enumerate(('ALL_ZL','ALL_IT'))}
    passes = lower>Fraction(3,100) and r['summary']['low']>1e-10
    return out | dict(status='OBSTRUCTION' if passes else 'MOMENT_ESCAPE' if upper<=0 else 'UNRESOLVED',
        exact_lower=str(lower),feasible_upper=str(upper),coincident=lower==upper,dual=str(t),breakpoints=count,
        witness_moments=[str(x),str(y)],certificates=certificates,resampling=r,endpoints=endpoint)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_MIXED_RUN_ALIGNMENT',alignment=lineage,source_policy_counts=policy)
    fixed,choices,receipts,projection = project(entries,lineage,audit,budget)
    assert owned or projection['exact_anchors']==4665
    signs,capacity = {},[0]
    for i,s in enumerate(SIGNS):
        signs[s] = assess(fixed[s],choices[s],i,audit,budget,checkpoint,capacity)
    primary = signs['i']['status']
    outcome = ('I_COHERENT_RUN_OBSTRUCTION' if primary=='OBSTRUCTION' else
               'I_COHERENT_MOMENT_ESCAPE' if primary=='MOMENT_ESCAPE' else
               'UNASSESSABLE_MIXED_RUN_SUPPORT' if primary=='UNASSESSABLE_SUPPORT' else
               'UNRESOLVED_MIXED_RUN_MOMENTS')
    return dict(outcome=outcome,signs=signs,projection=projection,alignment=lineage,lines=receipts,
                source_policy_counts=policy)


def qualify():
    assert len(aligned.edit.coverage.setup.layout_metadata())==2
    f = (4,3,1)
    options = [('a',0,(1,1,0),(1,0,0)),('a',1,(1,0,0),(2,1,1)),('b',1,(0,0,0),(1,1,1))]
    brute = {}
    for flags in product((0,1),repeat=len(options)):
        m = sum(x<<i for i,x in enumerate(flags))
        state = replay(f,options,m)
        brute[state] = min(m,brute.get(state,m))
    expected = prune(brute)
    for audit in (False,True):
        assert run_counts(['iiaii','biii','ii'],'i',audit)==(4,4,1)
        result = frontier(f,options,audit,lambda:None,[0])
        assert result==expected
        lines = [(Fraction(2*a,n),-Fraction(b,n),(n,a,b)) for n,a,b in result]
        lower,_,states,_ = bound.optimum({'g':lines},audit,lambda:None)
        actual = min(difference([state])[0] for state in brute)
        assert lower<=actual<=difference([states['g'][0]])[0]
        assert replay(f,options,result[states['g'][0]])==states['g'][0]
        z,it = ['first','dain','daiin','dei'],['first','dain','dei']
        entries = {'ZL_EVA':{'f1r.1':{'tokens':z}},'IT_EVA':{'f1r.1':{'tokens':it}}}
        matches = [[i,j,edits.word_hash(z[i]),edits.word_hash(it[j]),'MATCHED',[]] for i,j in ((1,1),(3,2))]
        fixed,choices,_,stats = project(entries,dict(receipts=[dict(locus='f1r.1',group='f1',matched=matches)]),audit,lambda:None)
        assert stats==dict(exact_anchors=2,discordant_gaps=1)
        assert replay(fixed['i']['f1'],choices['i']['f1'],0)==run_counts(z[1:],'i',audit)
        assert replay(fixed['i']['f1'],choices['i']['f1'],1)==run_counts(it[1:],'i',audit)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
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
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in bound.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['alignment']['lines']==682 and all('exact_lower' in a for a in r['signs'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['full recorded-tail reconstruction','exact exhaustive and reverse frontiers','feasible replay',
                'native metadata loader','682 invented common lines and retained audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        qualify()
        print('LAYOUT_AND_FORMULAS_PASS')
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
