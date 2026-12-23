"""Test a conditional covariance consequence of first-order word dependence."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1839 as earlier

base, page, edits, aligned, encode = earlier.base, earlier.page, earlier.edits, earlier.aligned, earlier.encode
matched, SOURCE = earlier.matched, earlier.SOURCE
OUT = 'results/E1845'
REG = 'data/metadata/E1845_registration.json'
PROTOCOL = 'experiments/E1845_ADJACENT_CHAIN_COVARIANCE_PROTOCOL.md'
CODE = 'tools/E1845.py'


@lru_cache(maxsize=20000)
def distance(a,b,audit):
    if audit:
        n,m = len(a),len(b)
        grid = {(0,j):j for j in range(m+1)} | {(i,0):i for i in range(n+1)}
        for i,j in product(range(1,n+1),range(1,m+1)):
            grid[i,j] = min(grid[i-1,j]+1,grid[i,j-1]+1,grid[i-1,j-1]+int(a[i-1]!=b[j-1]))
        return grid[n,m]
    previous = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        current = [i]
        for j,y in enumerate(b,1):
            current.append(min(previous[j]+1,current[-1]+1,previous[j-1]+int(x!=y)))
        previous = current
    return previous[-1]


def similarity(a,b,audit):
    width = max(len(a),len(b))
    return F(width-distance(a,b,audit),width)


def covariance(left,right,audit):
    n = len(left)
    assert len(right)==n and n>=2
    direct = sum(a*b for a,b in zip(left,right,strict=True))
    if audit:
        other = sum(a*b for i,a in enumerate(left) for j,b in enumerate(right) if i!=j)
        return direct/n-other/(n*(n-1))
    return (direct-sum(left)*sum(right)/n)/(n-1)


def project(entries,audit,budget):
    rows = matched.whole.project(entries,audit,budget)
    by_line = defaultdict(list)
    for r in rows:
        z = entries[r['locus']]
        by_line[r['locus']].append((r,(r['word'],tuple(z['units'][r['i']]))))
    cells = defaultdict(dict)
    total = discarded = 0
    for locus,z in sorted(by_line.items()):
        budget()
        ordered = sorted(z,key=lambda q:q[0]['i'])
        for (u,a),(v,b),(w,c) in zip(ordered,ordered[1:],ordered[2:]):
            assert (u['i']+1,v['i']+1)==(v['i'],w['i'])
            total += 1
            geometry = tuple(r['role'] for r in (u,v,w))
            key = v['group'],v['page'],b,geometry
            if locus in cells[key]:
                discarded += 1
            else:
                cells[key][locus] = (a,c)
    assert total-discarded==sum(map(len,cells.values()))
    return cells,dict(triples=total,same_line_repeats_excluded=discarded,cells=len(cells))


def values(cells,unit,width_sensitive,audit,budget):
    summary = defaultdict(list)
    for (g,p,center,roles),line in sorted(cells.items()):
        if len(line)<2:
            continue
        budget()
        matched = defaultdict(list)
        for ends in line.values():
            widths = tuple(tuple(map(len,w)) for w in ends) if width_sensitive else ()
            matched[widths].append(ends)
        for widths,rows in sorted(matched.items()):
            if len(rows)<2:
                continue
            word = center[unit]
            left = [similarity(a[unit],word,audit) for a,_ in rows]
            right = [similarity(word,b[unit],audit) for _,b in rows]
            if len(set(left))<2 or len(set(right))<2:
                continue
            n = len(rows)
            summary[g].append(dict(page=p,center_sha=sha256(encode(center)).hexdigest(),roles=roles,widths=widths,
                lines=n,effect=str(covariance(left,right,audit)),left=str(sum(left)/n),right=str(sum(right)/n)))
    return summary


def summarize(groups,seed,audit):
    cells = sum(map(len,groups.values()))
    triples = sum(r['lines'] for zs in groups.values() for r in zs)
    n = len(groups)
    support = n>=15 and cells>=40 and triples>=80
    result = dict(groups=n,informative_cells=cells,informative_triples=triples,support=support,
                  status='UNASSESSABLE',ledger=groups)
    if n<2:
        return result
    measures = {}
    for column in ('effect','left','right'):
        measures[column] = {g:sum(F(r[column])*(r['lines']-1) for r in zs)/sum(r['lines']-1 for r in zs)
                            for g,zs in groups.items()}
    stats = earlier.statistics(measures['effect'],seed,audit)
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if min(stats['mean'],*stats['deletion'])>.003 and stats['range'][0]>0:
            status = 'POSITIVE'
        elif max(stats['mean'],*stats['deletion'])<-.003 and stats['range'][1]<0:
            status = 'NEGATIVE'
    return result|stats|dict(status=status,left_mean=float(sum(measures['left'].values())/n),
                             right_mean=float(sum(measures['right'].values())/n))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    witnesses,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for wi,(v,entries) in enumerate(witnesses.items()):
        cells,coverage = project(entries,audit,budget)
        for ui,mode in enumerate(('EVA','STA1')):
            label = v+'_'+mode
            for j,panel in enumerate(('PRIMARY','MATCHED_WIDTH')):
                seed = 1845000+4*wi+2*ui+j
                groups = values(cells,ui,bool(j),audit,budget)
                z = summarize(groups,seed,audit)
                views[label+'_'+panel] = z|dict(coverage=coverage)
                checkpoint(dict(view=label,panel=panel,groups=z['groups'],
                                informative_cells=z['informative_cells'],
                                informative_triples=z['informative_triples'],**coverage))
    def status(panel):
        decisions = {z['status'] for k,z in views.items() if k.endswith(panel)}
        if decisions in ({'POSITIVE'},{'NEGATIVE'}):
            return next(iter(decisions))
        return 'UNASSESSABLE' if 'UNASSESSABLE' in decisions else 'OPEN'
    s,t = status('_PRIMARY'),status('_MATCHED_WIDTH')
    outcome = 'ADJACENT_CHAIN_'+s
    return dict(outcome=outcome,decision=dict(status=outcome,width_sensitivity=t),
                views=views,source_policy_counts=policy)


def qualify():
    @lru_cache(maxsize=None)
    def reference(a,b):
        if not a or not b:
            return len(a)+len(b)
        return min(reference(a[1:],b)+1,reference(a,b[1:])+1,reference(a[1:],b[1:])+int(a[0]!=b[0]))
    words = [tuple(z) for n in range(4) for z in product('ab',repeat=n)]
    for audit in (False,True):
        assert all(distance(a,b,audit)==reference(a,b) for a,b in product(words,repeat=2))
        left = [F(0),F(1,2),F(1)]
        assert covariance(left,left,audit)==F(1,4)
        assert covariance(left,left[::-1],audit)==F(-1,4)
        assert covariance([F(0)]*3,left,audit)==0
        for value,direction in ((F(1,4),'POSITIVE'),(F(-1,4),'NEGATIVE'),(F(0),'OPEN')):
            groups = {str(i):[dict(lines=3,effect=str(value),left='1/2',right='1/2')]*3 for i in range(16)}
            assert summarize(groups,1845000,audit)['status']==direction


def fixture():
    for row,split,folds in earlier.fixture():
        if row['source_line_start']%7:
            yield row,split,folds
            continue
        # Centers 3 and 4 share all three INTERIOR roles and the same form.
        words = list(row['tokens'])
        units = list(row['units'])
        spans = list(row['spans'])
        while len(words)<7:
            words.append(words[-1])
            units.append(units[-1])
            spans.append(spans[-1])
        donors = [aligned.edit.ALPHABET.index(c) for c in 'dalo']
        codes = '123456789abcdefghijklmnopq'
        for j in (3,4):
            words[j] = 'dalo'
            units[j] = ['A'+codes[i] for i in donors]
            spans[j] = [dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(units[j])]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds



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
        assert len(r['views'])==8 and all(p['coverage']['triples'] for p in r['views'].values())
        assert all(p['coverage']['same_line_repeats_excluded'] for p in r['views'].values())
        assert any(p['informative_cells'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['recursive edit distance oracle','exact product comparison','direction and null controls','one-per-line selection and both invented phases']))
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
