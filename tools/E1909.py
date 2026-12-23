"""Condition the E1908 partition laws on recorded word counts without refitting."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations
from math import exp2, fsum, log2
from pathlib import Path
import gc
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1908 as free

partition,markers = free.partition,free.markers
base,page,encode = free.base,free.page,free.encode
SOURCE,LAWS = free.SOURCE,free.LAWS
OUT = 'results/E1909'
REG = 'data/metadata/E1909_registration.json'
PROTOCOL = 'experiments/E1909_FIXED_COUNT_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1909.py'
METRICS = ('recurrence','novelty')


def condition_words(raw,nodes,edges,source,sink,cuts,audit):
    k = len(cuts)+1
    index = {node:i for i,node in enumerate(nodes)}
    assert index[source]==0 and index[sink]==len(nodes)-1
    paths = [(np.array([index[b] for b,_ in edges[a]],dtype=np.intp),
              np.array([w for _,w in edges[a]],dtype=np.float64)) for a in nodes[:-1]]
    log_suffix = np.zeros(len(nodes))
    for i,(children,weights) in reversed(list(enumerate(paths))):
        log_suffix[i] = partition.logsum((weights+log_suffix[children]).tolist())
    transition = [(children,np.exp2(weights+log_suffix[children]-log_suffix[i]))
                  for i,(children,weights) in enumerate(paths)]
    suffix = np.zeros((len(nodes),k+1))
    suffix[-1,0] = 1.
    for i,(children,p) in reversed(list(enumerate(transition))):
        suffix[i,1:] = np.sum(p[:,None]*suffix[children,:k],axis=0)
    mass = float(suffix[0,k])
    assert 1e-200<mass<=1.+1e-10
    reaches = np.zeros_like(suffix)
    reaches[0,0] = 1.
    words = defaultdict(float)
    for i,(children,p) in enumerate(transition):
        remaining = suffix[children,:k][:,::-1]
        if audit:
            denom = suffix[i,1:][::-1]
            conditional = np.divide(p[:,None]*remaining,denom,out=np.zeros_like(remaining),where=denom>0.)
            flow = conditional*reaches[i,:k]
            weights = np.sum(flow,axis=1)
        else:
            flow = p[:,None]*reaches[i,:k]
            weights = np.sum(flow*remaining,axis=1)/mass
        reaches[children,1:] += flow
        start = nodes[i][0]
        for b,weight in zip(children,weights,strict=True):
            words[raw[start:nodes[b][0]]] += float(weight)
    assert abs(float(reaches[-1,k])/(1. if audit else mass)-1.)<1e-8
    assert abs(fsum(words.values())-k)<1e-8
    assert abs(fsum(len(w)*p for w,p in words.items())-len(raw))<1e-8
    truth = [(i,1 if j==0 else 2) for j,i in enumerate(cuts)]+[sink]
    truth_log = fsum(next(w for d,w in edges[a] if d==b)
                     for a,b in zip([source,*truth[:-1]],truth,strict=True))
    score = (truth_log-float(log_suffix[0]))/k
    return words,score-log2(mass)/k,score,-log2(mass)


def score_group(rows,law,stock,audit,budget):
    moments = {name:free.GroupMoments() for name in ('OBSERVED',*LAWS)}
    surprises = defaultdict(list)
    free_scores = defaultdict(list)
    for words in rows:
        budget()
        raw = ''.join(words)
        cuts = tuple(accumulate(map(len,words[:-1])))
        nodes,graphs,source,sink = law.weight_graphs(raw,budget)
        moments['OBSERVED'].add(Counter(words),stock)
        for name,graph in zip(LAWS,graphs,strict=True):
            counts,score,unconditioned,surprise = condition_words(raw,nodes,graph,source,sink,cuts,audit)
            moments[name].add(counts,stock,score)
            free_scores[name].append(unconditioned)
            surprises[name].append(surprise)
    result = {name:z.summary() for name,z in moments.items()}
    for name in LAWS:
        assert abs(result[name]['word_count']-result['OBSERVED']['word_count'])<1e-8
        result[name].update(free_log_score=fsum(free_scores[name])/len(rows),
                            count_surprise=fsum(surprises[name])/len(rows))
    return result


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(view,src) in enumerate(entries.items()):
        rows = markers.spelling.project(src,audit,budget)
        ledger,fits = {},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            fitting = [r for r in src.values() if r['fold']!=held]
            stock = {w for r in fitting for w in r['tokens']}
            query = defaultdict(list)
            for r in src.values():
                if r['fold']==held:
                    query[r['group']].append(r['tokens'])
            assert set(query).isdisjoint({r['group'] for r in fitting}) and set(query).isdisjoint(ledger)
            law = free.PosteriorLaw(fitting,[r for r in rows if r['fold']!=held],audit)
            for g in sorted(query):
                ledger[g] = score_group(query[g],law,stock,audit,budget)
            info = dict(fit_lines=len(fitting),query_lines=sum(map(len,query.values())),
                        groups=len(query),edge_opportunities=law.edge_opportunities)
            fits[str(held)] = info
            law.log_symbol.cache_clear()
            del law
            gc.collect()
            checkpoint(dict(view=view,fold=held,**info))
        lines = sum(z['OBSERVED']['lines'] for z in ledger.values())
        pair_groups = sum(z['OBSERVED']['line_pairs']>0 for z in ledger.values())
        support = lines>=200 and pair_groups>=25 and all(f['edge_opportunities']>=500 for f in fits.values())
        geometry = [(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in src.items()]
        views[view] = dict(support=support,lines=lines,groups=len(ledger),recurrence_groups=pair_groups,
            geometry=sha256(encode(geometry)).hexdigest(),ledger=ledger,fits=fits,
            comparison=free.compare(ledger,1908000+100*i,audit))
    eligible = all(z['support'] for z in views.values())
    qualified = [law for law in LAWS if eligible and all(
        all(z['comparison'][law][k]['within'] for k in METRICS) for z in views.values())]
    outcome = 'UNASSESSABLE' if not eligible else 'JOINT_MATCH' if qualified else 'JOINT_MATCH_NOT_ESTABLISHED'
    return dict(outcome='FIXED_COUNT_RECURRENCE_'+outcome,jointly_matching_models=qualified,views=views,
                source_policy_counts=policy)


def qualify():
    free.qualify()
    raw = 'abcabcab'
    nodes,topology,source,sink = partition.graph(len(raw))
    weighted = {a:[(b,-float((b[0]-a[0])**2)) for b,_ in rows] for a,rows in topology.items()}
    for k in (3,4,7,8):
        reference = Counter()
        mass = 0.
        for cuts in combinations(range(1,len(raw)),k-1):
            starts,stops = (0,*cuts),(*cuts,len(raw))
            p = exp2(-sum((b-a)**2 for a,b in zip(starts,stops,strict=True)))
            mass += p
            reference.update({w:n*p for w,n in Counter(raw[a:b] for a,b in zip(starts,stops,strict=True)).items()})
        cuts = tuple(range(1,k))
        truth_log = -(k-1)-(len(raw)-k+1)**2
        for audit in (False,True):
            predicted,score,unconditioned,surprise = condition_words(raw,nodes,weighted,source,sink,cuts,audit)
            assert max(abs(predicted[w]-reference[w]/mass) for w in predicted)<1e-12
            assert abs(score-(truth_log-log2(mass))/k)<1e-12 and surprise>=0.
            assert abs(unconditioned-free.expected_words(raw,nodes,weighted,source,sink,cuts,audit)[1])<1e-12


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in markers.fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(r['support'] and set(r['comparison'])==set(LAWS) for r in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,numpy=np.__version__,
        checks=['exhaustive fixed-count partition probabilities','forced-count path and length conservation',
                'original complete score agreement','both full-size invented phases']))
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
    qualification = base.load(reg['qualification'])
    assert qualification['status']=='PASS' and qualification['numpy']==np.__version__
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
