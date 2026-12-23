"""Localize final-word unfamiliarity with two symmetric deletions."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1847 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
SOURCE = earlier.native.SOURCE
OUT = 'results/E1848'
REG = 'data/metadata/E1848_registration.json'
PROTOCOL = 'experiments/E1848_TAIL_REMOVAL_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1848.py'
PROJECTIONS = ('FULL','PREFIX','SUFFIX')
CONTRASTS = (('FULL','PREFIX'),('FULL','SUFFIX'),('SUFFIX','PREFIX'))


def project(word,mode,audit):
    word = tuple(word)
    if mode=='FULL':
        return word
    if audit:
        return tuple(c for i,c in enumerate(word) if
                     (i<len(word)-2 if mode=='PREFIX' else i>=2))
    return word[:-2] if mode=='PREFIX' else word[2:]


def targets(forms):
    widths = tuple(len(z[-1]) for z in forms)
    if min(widths)<4:
        return []
    return [i for i in range(1,len(forms[0])-1) if
            tuple(len(z[i]) for z in forms)==widths]


def fitting(lines,unit,mode,audit):
    by_fold = defaultdict(Counter)
    total = Counter()
    for _,f,forms in lines:
        for w in forms[unit]:
            z = project(w,mode,audit)
            by_fold[f][z] += 1
            total[z] += 1
    train = {f:total-c for f,c in by_fold.items()}
    sizes = {f:z.total() for f,z in train.items()}
    return train,sizes


def panel(lines,unit,audit,budget,checkpoint,label):
    tables = {mode:fitting(lines,unit,mode,audit) for mode in PROJECTIONS}
    sizes = tables['FULL'][1]
    assert all(z[1]==sizes for z in tables.values())
    assert len(sizes)==5 and min(sizes.values())>=earlier.WORD_BUDGET
    out = defaultdict(list)
    cache = defaultdict(dict)
    folds = Counter()
    for j,(g,f,forms) in enumerate(lines):
        if j%200==0:
            budget()
        valid = targets(forms)
        if not valid:
            continue
        data = []
        for mode in PROJECTIONS:
            stock = tables[mode][0][f]
            def novelty(i):
                k = stock[project(forms[unit][i],mode,audit)]
                if k not in cache[f]:
                    cache[f][k] = earlier.absence(sizes[f],k,earlier.WORD_BUDGET,audit)
                return cache[f][k]
            q = novelty(-1)
            p = [novelty(i) for i in valid]
            data.append((q,fsum(p)/len(p),any(q!=v for v in p)))
        out[g].append(data)
        folds[f] += 1
    for f,n in sorted(sizes.items()):
        checkpoint(dict(view=label,fold=f,fitting_words=n,matched_lines=folds[f]))
    return out,sizes


def summarize(groups,seed,audit):
    n = len(groups)
    lines = sum(map(len,groups.values()))
    varied = sum(r[0][2] for z in groups.values() for r in z)
    result = dict(groups=n,matched_lines=lines,variable_full=varied,support=n>=20 and lines>=120 and varied>=40,
                  effects={},contrasts={},status='UNASSESSABLE')
    if n<2:
        return result
    values = defaultdict(dict)
    ledger = {}
    for g,rows in sorted(groups.items()):
        m = len(rows)
        ledger[g] = dict(lines=m)
        for j,k in enumerate(PROJECTIONS):
            q = fsum(r[j][0] for r in rows)/m
            p = fsum(r[j][1] for r in rows)/m
            d = fsum(r[j][0]-r[j][1] for r in rows)/m
            values[k][g] = d
            ledger[g][k] = dict(final=q,body=p,delta=d)
    for k,v in values.items():
        result['effects'][k] = earlier.effect(v,seed,audit)[0]
    for a,b in CONTRASTS:
        d = {g:values[a][g]-values[b][g] for g in ledger}
        q = earlier.effect(d,seed,audit)[0]
        q['passes_025'] = min(q['mean'],*q['deletion'])>.025 and q['range'][0]>0
        result['contrasts'][a+'_'+b] = q
    full,prefix = (result['effects'][k] for k in ('FULL','PREFIX'))
    equivalent = max(abs(prefix['mean']),*map(abs,prefix['range']),*map(abs,prefix['deletion']))<=.025
    if result['support'] and full['passes']:
        status = 'OPEN'
        if prefix['passes']:
            status = 'PREFIX_PERSISTS'
        elif equivalent and result['contrasts']['SUFFIX_PREFIX']['passes_025']:
            status = 'ENDING_LOCALIZED'
        result['status'] = status
    result['prefix_equivalent'] = equivalent
    return result|dict(ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    witnesses,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for wi,(v,z) in enumerate(witnesses.items()):
        lines = earlier.native_lines(z)
        for ui,mode in enumerate(('EVA','STA1')):
            label = v+'_'+mode
            groups,sizes = panel(lines,ui,audit,budget,checkpoint,label)
            views[label] = summarize(groups,1848000+2*wi+ui,audit)|dict(fitting_words=sizes)
    statuses = {z['status'] for z in views.values()}
    state = 'OPEN'
    if statuses in ({'PREFIX_PERSISTS'},{'ENDING_LOCALIZED'}):
        state = next(iter(statuses))
    elif 'UNASSESSABLE' in statuses:
        state = 'UNASSESSABLE'
    outcome = 'TAIL_NOVELTY_'+state
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,source_policy_counts=policy)


def qualify():
    sample = ('head','body','x','m','ends'), (tuple('head'),tuple('body'),('x',),('m',),tuple('ends'))
    assert targets(sample)==[1]
    for audit in (False,True):
        assert project('abcde','PREFIX',audit)==tuple('abc')
        assert project('abcde','SUFFIX',audit)==tuple('cde')
        assert project('a','PREFIX',audit)==project('a','SUFFIX',audit)==()
        lines = [('a',0,sample),('b',1,sample)]
        for projection in PROJECTIONS:
            _,sizes = fitting(lines,0,projection,audit)
            assert sizes=={0:5,1:5}
        for d,status in ((.1,'PREFIX_PERSISTS'),(0.,'ENDING_LOCALIZED')):
            row = [(.6,.35,True),(.2+d,.2,True),(.4,.25,True)]
            z = summarize({str(g):[row]*6 for g in range(20)},1848000,audit)
            assert z['status']==status


fixture = earlier.native.fixture



def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==4 and all(p['matched_lines'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['fixed width geometry and training budgets','symmetric projection correctness','paired localization and persistence controls','both complete invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
