"""Optimize frozen stretch-tail scores over all documented ZL gap choices."""

from collections import Counter, defaultdict
from fractions import Fraction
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
from tools import E1640 as gaps, E1653 as tail

base, encode, edits = tail.base,tail.encode,tail.edits
working_set, finalize = tail.working_set,tail.finalize
OUT = 'results/E1656'
REG = 'data/metadata/E1656_registration.json'
PROTOCOL = 'experiments/E1656_STRETCH_BOUNDARY_ROBUSTNESS_PROTOCOL.md'
SOURCES = {
 'producer':gaps.SOURCE | {'results/E1653/producer.json.gz':'d48c576e6e5e831d7070b9341b179a812794b4d3ae42ca7d211170baf1f41a1b'},
 'auditor':gaps.SOURCE | {'results/E1653/auditor_candidate.json.gz':'e9c5412459f77acefbeaadeb91ef564fc0db2efa83e8a67e1ab8c26d26afc4b4'},
}
SCALE = 10**10
COHORTS = ('ALL_PAIRED','VARIABLE_TAIL')


def fit(saved,split,folds,budget,owned):
    assert saved['outcome']=='STRETCH_TAIL_CHAIN'
    rows = saved['views']['ZL_EVA']['words']
    if not owned:
        assert len(rows)==5000
    tables = {}
    for fold in sorted(set(folds.values())):
        budget()
        h = defaultdict(Counter)
        for r in rows:
            g = r['group']
            assert split[g]['split']=='train' and r['page'] in split[g]['pages'] and folds[g]==r['fold']
            if r['fold']!=fold:
                h[r['role'],r['length'],r['occupied']][r['stretches']] += 1
        tables[fold] = h
    return tables


def word_score(word,role,fold,tables,cache,audit):
    _,k,r = tail.observed(word,audit)
    length = len(word)
    if r<2 or min(k,length-k+1)<3:
        return 0,0
    key = fold,role,length,k
    if key not in cache:
        hist = tables[fold].get((role,length,k),Counter())
        _,main,_,_ = tail.fit_cell(length,k,hist,False)
        if audit:
            _,other,_,_ = tail.fit_cell(length,k,hist,True)
            assert max(abs(x-other[name][n]) for name,d in main.items() for n,x in d.items())<=1e-11
        cache[key] = {n:round(SCALE*(p-main['ONE'][n])/tail.LN2) for n,p in main['CHAIN'].items()}
    return 1,cache[key][r]


def edges(text,start,fixed,optional,fold,tables,cache,audit):
    end = len(text)
    nodes = sorted({start,end,*fixed,*optional})
    right = sorted({*fixed,end})
    out = {}
    for i,a in enumerate(nodes[:-1]):
        limit = next(b for b in right if b>a)
        for b in nodes[i+1:]:
            if b>limit:
                break
            role = 'FIRST' if a==start else 'LAST' if b==end else 'BODY'
            out[a,b] = word_score(text[a:b],role,fold,tables,cache,audit)
    return nodes,out


def keep(d,n,low,high):
    a,b = d.get(n,(low,high))
    d[n] = min(a,low),max(b,high)


def path_frontier(nodes,links,audit):
    if audit:
        nexts = {nodes[-1]:{0:(0,0)}}
        for a in reversed(nodes[:-1]):
            f = {}
            for b in nodes:
                if (a,b) not in links:
                    continue
                m,g = links[a,b]
                for n,(lo,hi) in nexts[b].items():
                    keep(f,n+m,lo+g,hi+g)
            nexts[a] = f
        return nexts[nodes[0]]
    at = {x:{} for x in nodes}
    at[nodes[0]][0] = (0,0)
    for (a,b),(m,g) in links.items():
        for n,(lo,hi) in at[a].items():
            keep(at[b],n+m,lo+g,hi+g)
    return at[nodes[-1]]


def sum_path(nodes,links):
    counts = [links[a,b] for a,b in zip(nodes,nodes[1:])]
    return tuple(sum(x[i] for x in counts) for i in range(2))


def convolve(left,right):
    out = {}
    for a,(lo,hi) in left.items():
        for b,(mn,mx) in right.items():
            keep(out,a+b,lo+mn,hi+mx)
    return out


def line_results(raw,split,folds,tables,audit,budget,owned):
    (join,other),policies = gaps.parse(raw,split,folds,budget,owned)
    ledger,_ = gaps.project(join,other,audit,budget)
    results,cache = [],{}
    for row in ledger:
        budget()
        if row['status'] not in ('FIXED_TAIL','VARIABLE_TAIL'):
            continue
        role,words = join[row['locus']]
        text = ''.join(words)
        start = row['prefix_length']
        nodes,links = edges(text,start,row['fixed'],row['optional'],role['fold'],tables,cache,audit)
        f = path_frontier(nodes,links,audit)
        join_nodes = sorted({start,len(text),*row['fixed']})
        named = [sum_path(cuts,links) for cuts in (join_nodes,nodes)]
        assert all(k in f and f[k][0]<=g<=f[k][1] for k,g in named)
        results.append(dict(locus=row['locus'],group=role['folio_group'],variable=bool(row['optional']),
                            frontier=f,named=named,choices=2**len(row['optional'])))
    return results,ledger,policies


def cohort(rows,name,index,audit,budget,limits):
    groups = defaultdict(list)
    for r in rows:
        if name=='ALL_PAIRED' or r['variable']:
            groups[r['group']].append(r)
    tables,eligible = {},{}
    for g,lines in sorted(groups.items()):
        budget()
        f = {0:(0,0)}
        for line in lines:
            f = convolve(f,line['frontier'])
        lo,hi = min(f),max(f)
        stats = dict(lines=len(lines),counts=[lo,hi],eligible=lo>0,
                     frontier_sha256=sha256(encode([[k,*p] for k,p in sorted(f.items())])).hexdigest())
        tables[g] = stats
        if lo:
            minimum = min(Fraction(a,k*SCALE) for k,(a,_) in f.items())
            maximum = max(Fraction(b,k*SCALE) for k,(_,b) in f.items())
            named = []
            for i in range(2):
                n = sum(r['named'][i][0] for r in lines)
                p = sum(r['named'][i][1] for r in lines)
                named.append(Fraction(p,n*SCALE))
            assert minimum<=min(named)<=max(named)<=maximum
            eligible[g] = minimum,maximum,*named
    count = sum(tables[g]['counts'][0] for g in eligible)
    n,g = limits
    passes = count>=n and len(eligible)>=g
    result = dict(support=dict(worst_count=count,eligible_groups=len(eligible),all_groups=len(groups),passes=passes),
                  groups=tables)
    if not passes:
        return result
    mean = [sum(x[i] for x in eligible.values())/len(eligible) for i in range(4)]
    bands = []
    boot = base.reference_bootstrap if audit else base.bootstrap
    for i in range(2):
        d = boot([dict(group=g,glyphs=1,gain_bits=float(x[i])) for g,x in eligible.items()],1656000+index)
        d['summary']['negative_groups'] = sum(x[i]<0 for x in eligible.values())
        bands.append(d)
    return result | dict(exact=list(map(str,mean)),bounds={g:list(map(str,p)) for g,p in eligible.items()},
                         ranges=bands,robust=mean[0]>Fraction(1,20) and bands[0]['summary']['low']>1e-10)


def evaluate(raw,train,split,folds,audit,budget,checkpoint,owned=False,limits=(35,10)):
    tables = fit(train,split,folds,budget,owned)
    rows,ledger,policies = line_results(raw,split,folds,tables,audit,budget,owned)
    outputs = {}
    for i,name in enumerate(COHORTS):
        outputs[name] = cohort(rows,name,i,audit,budget,limits)
        checkpoint(dict(stage='BOUNDARY_TAIL_COHORT',cohort=name,support=outputs[name]['support'],
                        exact=outputs[name].get('exact')))
    summaries = [dict(locus=r['locus'],group=r['group'],variable=r['variable'],choices=r['choices'],
                      counts=[min(r['frontier']),max(r['frontier'])],
                      frontier_sha256=sha256(encode([[k,*p] for k,p in sorted(r['frontier'].items())])).hexdigest())
                 for r in rows]
    result = ('STRETCH_TAIL_ROBUST_ALL_RECORDED_BOUNDARIES' if all(d.get('robust',False) for d in outputs.values()) else
              'UNRESOLVED_STRETCH_BOUNDARY_ROBUSTNESS')
    return dict(outcome=result,cohorts=outputs,line_ledger=ledger,line_frontiers=summaries,source_policy_counts=policies)


def fixture():
    raw,split,folds = tail.fixture()
    noop = lambda *args:None
    train = tail.evaluate(raw,split,folds,False,noop,noop,True,(1,1))
    train['outcome'] = 'STRETCH_TAIL_CHAIN'
    rows = []
    for row in map(json.loads,raw.splitlines()):
        if row['source']!='ZL' or row['view']!='ZL|strict-v1':
            continue
        for p,words in zip(gaps.POLICIES,(['a','iaiaia','iaieaa'],['a','iai','aia','iaieaa']),strict=True):
            rows.append(row | dict(view=p,tokens=words))
    return b''.join(map(encode,rows)),train,split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        nodes = [0,1,2,3,4]
        links = {(a,b):((a+b)%2,(a+2*b)*((-1)**(a+b))) for a in nodes for b in nodes if a<b}
        truth = {}
        for flags in product((False,True),repeat=3):
            cuts = [0,*(i for i,ok in enumerate(flags,1) if ok),4]
            n,g = sum_path(cuts,links)
            keep(truth,n,g,g)
        assert truth==path_frontier(nodes,links,True)==path_frontier(nodes,links,False)
        doubled = {}
        for n,(a,b) in truth.items():
            for k,(c,d) in truth.items():
                keep(doubled,n+k,a+c,b+d)
        assert convolve(truth,truth)==doubled
        raw,train,split,folds = fixture()
        p,q = folder+'/invented.jsonl.gz',folder+'/fit.json.gz'
        for path,content in ((p,raw),(q,encode(train))):
            with (ROOT/path).open('xb') as f:
                f.write(gzip.compress(content,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            result = evaluate(edits.read_archive(p,base.sha(p),True),
                              json.loads(edits.archive.read_once(q,base.sha(q),cap=16*1024**2)),
                              split,folds,audit,noop,noop,True,(1,1))
            assert all(c['support']['passes'] for c in result['cohorts'].values())
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,train,split,folds,False,noop,noop,True,(10000,20))
        assert all('exact' not in d for d in refused['cohorts'].values())
        stress = result | dict(line_ledger=[result['line_ledger'][j%len(result['line_ledger'])] | dict(locus=f'owned.{j}')
                                            for j in range(1216)],
                               line_frontiers=[result['line_frontiers'][j%len(result['line_frontiers'])] | dict(locus=f'owned.{j}')
                                               for j in range(1216)])
        stress_result = finalize(stress,False,'0'*40,folder+'/scale_finalizer',[],0.,0)
        assert stress_result['status']=='COMPLETE'
        checks = dict(status='PASS',source_payload_reads=0,all_paths_and_group_convolution=True,
                      exact_gain_quantization=True,policy_pair_and_common_prefix=True,
                      actual_json_and_json_lines=True,full_size_finalizer_1216_lines=True,
                      support_refusal=True,complete_candidate=True,maximum_owned_delta=receipt['maximum_audit_delta'])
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
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1656.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES[phase],role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak<512*1024**2, 'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            inputs = []
            for path,digest in SOURCES[phase].items():
                budget()
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                inputs.append(edits.read_archive(path,digest,True) if path in gaps.SOURCE else
                              json.loads(edits.archive.read_once(path,digest,cap=16*1024**2)))
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(*inputs,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
