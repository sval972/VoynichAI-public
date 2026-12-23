"""Check local near-form order against a fixed page vocabulary."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, lcm
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1672 as prior, E1671 as invented

base,edits,encode = prior.base,prior.edits,prior.encode
OUT = 'results/E1673'
REG = 'data/metadata/E1673_registration.json'
PROTOCOL = 'experiments/E1673_FIXED_PAGE_VOCABULARY_ORDER_PROTOCOL.md'
CODE = 'tools/E1673.py'
SOURCE = prior.SOURCE
STATS = ('ADJ','ADJ_MINUS_SKIP')


def near(a,b):
    return a!=b and edits.model.adjacent(a,b)


def probability(a,b,same,audit):
    denominator = len(a)*(len(b)-int(same))
    assert denominator>0
    if audit:
        numerator = sum(near(x,y) for i,x in enumerate(a) for j,y in enumerate(b) if not same or i!=j)
    else:
        numerator = sum(n*m for x,n in Counter(a).items() for y,m in Counter(b).items() if near(x,y))
    assert 0<=numerator<=denominator
    return Fraction(numerator,denominator)


def prepare(queries,audit,budget):
    layout,_ = prior.plan(queries)
    buckets = defaultdict(list)
    words = []
    for i,(w,r,_) in enumerate(queries):
        key = r['page'],tuple(r['shape']),r['role'],r['novel']
        buckets[key].append(i)
        words.append(w)
    locations = {}
    cells,stocks = [],[]
    for j,(key,indices) in enumerate(sorted(buckets.items())):
        locations.update({i:j for i in indices})
        terms = [words[i] for i in indices]
        stocks.append(terms)
        cells.append(dict(key=list(key),indices=indices,words=[edits.word_hash(w) for w in terms]))
    pair_cache,expected,mobile = {},{},[Counter(),Counter()]
    for g,(_,adj,skip) in layout.items():
        budget()
        expected[g] = []
        for lag,edges in enumerate((adj,skip)):
            probabilities = []
            for i,j in edges:
                a,b = sorted((locations[i],locations[j]))
                key = a,b
                if key not in pair_cache:
                    pair_cache[key] = probability(stocks[a],stocks[b],a==b,audit)
                p = pair_cache[key]
                probabilities.append(float(p))
                if 0<p<1:
                    mobile[lag][g] += 1
            expected[g].append(fsum(probabilities))
    support = {name:dict(pairs=sum(m.values()),groups=len(m)) for name,m in zip(('ADJ','SKIP'),mobile,strict=True)}
    output = dict(cells=cells,support=support,expectations=[[list(k),str(p)] for k,p in sorted(pair_cache.items())],
                  opportunities={g:[len(a),len(b)] for g,(_,a,b) in layout.items()})
    return words,layout,expected,output


def count(words,layout):
    return {g:[sum(near(words[i],words[j]) for i,j in edges) for edges in row[1:]]
            for g,row in layout.items()}


def shuffle(words,cells,rng,audit):
    out = list(words)
    for cell in cells:
        positions = cell['indices']
        if len(positions)<2:
            continue
        choices = [words[i] for i in positions]
        if audit:
            for j in range(len(choices)-1,0,-1):
                k = rng.randrange(j+1)
                choices[j],choices[k] = choices[k],choices[j]
        else:
            rng.shuffle(choices)
        for i,w in zip(positions,choices,strict=True):
            out[i] = w
    return out


def weight_tables(opportunities):
    groups = [{g:x for g,x in opportunities.items() if x[0]},
              {g:x for g,x in opportunities.items() if x[0] and x[1]}]
    weights = []
    for j,roster in enumerate(groups):
        fraction = {g:[Fraction(1,len(roster)*a),-Fraction(1,len(roster)*b) if j else Fraction()]
                    for g,(a,b) in roster.items()}
        scale = lcm(*(x.denominator for pair in fraction.values() for x in pair))
        weights.append((scale,{g:[int(x*scale) for x in row] for g,row in fraction.items()}))
    return weights


def statistics(counts,weights):
    return [sum(sum(a*b for a,b in zip(row,counts[g],strict=True)) for g,row in table.items()) for _,table in weights]


def score(words,layout,expected,frame,audit,index,budget):
    opp = frame['opportunities']
    observed = count(words,layout)
    weights = weight_tables(opp)
    integer_observed = statistics(observed,weights)
    boot = base.reference_bootstrap if audit else base.bootstrap
    residual = [[],[]]
    for g,(a,b) in opp.items():
        o,e = observed[g],expected[g]
        if a:
            value = 1000*(o[0]-e[0])/a
            residual[0].append(dict(group=g,glyphs=1,gain_bits=value))
            if b:
                residual[1].append(dict(group=g,glyphs=1,gain_bits=value-1000*(o[1]-e[1])/b))
    ranges = {k:boot(rows,1673000+index) for k,rows in zip(STATS,residual,strict=True)}
    rng = Random(1673100+index)
    tails,draws = [0,0],[]
    for j in range(199):
        if j%10==0:
            budget()
        assignment = shuffle(words,frame['cells'],rng,audit)
        sampled = statistics(count(assignment,layout),weights)
        for k,v in enumerate(sampled):
            tails[k] += v>=integer_observed[k]
        draws.append(dict(digest=sha256(encode(assignment)).hexdigest(),
                          rates=[1000*x/s for x,(s,_) in zip(sampled,weights,strict=True)]))
    return dict(ranges=ranges,tails=dict(zip(STATS,tails,strict=True)),draws=draws,observed=observed,
                reference_mean_counts=expected,
                observed_rates=[1000*x/s for x,(s,_) in zip(integer_observed,weights,strict=True)])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(80,12)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,ready = {},{}
    for name in edits.VIEWS:
        rows,ledger,coverage = prior.prior.previous.project(entries[name],budget)
        queries,rejected,_,_,stocks = prior.prior.prepare(rows,audit,budget)
        assert owned or len(queries)=={'ZL_EVA':3047,'IT_EVA':7704}[name]
        words,layout,expected,frame = prepare(queries,audit,budget)
        identity = [[r['locus'],r['position'],r['group'],r['fold'],r['role'],r['shape'],r['novel'],r['word_sha256']]
                    for _,r,_ in queries]
        frame.update(identities=ledger,query_identities=identity,coverage=coverage,rejected=rejected,stock=stocks)
        views[name] = frame
        ready[name] = words,layout,expected
        checkpoint(dict(view=name,support=frame['support'],words=len(words)))
    if any(r['pairs']<limits[0] or r['groups']<limits[1] for v in views.values() for r in v['support'].values()):
        return dict(outcome='UNASSESSABLE_FIXED_VOCABULARY_ORDER_SUPPORT',views=views,source_policy_counts=policy)
    for i,name in enumerate(edits.VIEWS):
        views[name]['score'] = score(*ready[name],views[name],audit,i,budget)
    summaries = [(v['score']['ranges'][k]['summary'],v['score']['tails'][k]) for v in views.values() for k in STATS]
    positive = all(r['mean']>5 and r['low']>1e-10 and tail==0 for r,tail in summaries)
    small = all(-5<r['low']<=r['high']<5 for r,_ in summaries)
    outcome = 'ADJACENCY_EXCESS' if positive else 'SMALL_ADJACENCY_RESIDUAL' if small else 'UNRESOLVED_FIXED_VOCABULARY_ORDER'
    return dict(outcome=outcome,views=views,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False,limits=(80,12)):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,prior.prior.previous.prior.prior.prior.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned,limits)
        budget()
        return prior.prior.previous.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    from itertools import permutations
    words = ['aacad','aacad','aabad','accad']
    for mode in (False,True):
        reference = Fraction(sum(near(row[0],row[1]) for row in permutations(words)),24)
        assert reference==probability(words,words,True,mode)
        assert probability(words,['aacad'],False,mode)==Fraction(1,2)
    cells = [dict(indices=[0,2,3]),dict(indices=[1])]
    for seed in range(20):
        a,b = [shuffle(words,cells,Random(seed),audit) for audit in (False,True)]
        assert a==b and sorted(a[i] for i in cells[0]['indices'])==sorted(words[i] for i in cells[0]['indices'])
        assert a[1]==words[1]


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in invented.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True,limits=(1,1))
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['query_identities']) for v in r['views'].values())==17676
    assert all(len(v['score']['draws'])==199 for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive repeated-stock pair law','independent shuffles','gaps and roles',
                '17,676 rows','full 398 assignments','actual gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = base.load(prior.prior.owned_source.SPLIT),base.load(prior.prior.owned_source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
