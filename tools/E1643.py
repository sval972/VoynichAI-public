"""Bound literal window counts for any dependence at fixed piece marginals."""

from collections import defaultdict
from fractions import Fraction
from itertools import accumulate, groupby, product
from math import prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1628 as prior

base, encode, edits, emission = prior.base, prior.encode, prior.edits, prior.emission
working_set, finalize = prior.working_set, prior.finalize
SOURCE = prior.SOURCE
OUT = 'results/E1643'
REG = 'data/metadata/E1643_registration.json'
PROTOCOL = 'experiments/E1643_PIECE_WINDOW_ENVELOPE_PROTOCOL.md'
METRICS = tuple((s,k) for s in ('i','e') for k in range(1,5))
PRIMARY = 'i2'


def intersection(ps):
    return max(0,sum(ps)-len(ps)+1),prod(ps),min(ps)


def piece_mass(law,sign,start,end,audit):
    if audit:
        seen = sum(n for w,n in law['count'].items() if all(w[i]==sign for i in range(start,end)))
        back = prod(law['prior'][i][sign] for i in range(start,end))
    else:
        seen = sum(n for w,n in law['count'].items() if w[start:end]==sign*(end-start))
        back = prod(r[sign] for r in law['prior'][start:end])
    p = (seen+emission.WEIGHT*back)/(law['n']+emission.WEIGHT)
    assert 0<p<=1
    if end==start+1:
        assert p==law['independent'][start][sign]
    return p


def widths_mass(shapes,f,conditional,cache,audit):
    widths = [s[-1] for s in shapes]
    cuts = [0,*accumulate(widths)]
    coords = [(j,i) for j,w in enumerate(widths) for i in range(w)]
    values = []
    for sign,k in METRICS:
        total = [Fraction(),Fraction(),Fraction()]
        for start in range(cuts[-1]-k+1):
            end = start+k
            if audit:
                parts = [(j,max(0,start-a),min(end,b)-a) for j,(a,b) in enumerate(zip(cuts,cuts[1:]))
                         if a<end and b>start]
            else:
                parts = []
                for j,g in groupby(coords[start:end],key=lambda x:x[0]):
                    indices = [x[1] for x in g]
                    parts.append((j,indices[0],indices[-1]+1))
            assert sum(b-a for _,a,b in parts)==k
            ps = []
            for j,a,b in parts:
                key = f,shapes[j],sign,a,b
                if key not in cache:
                    cache[key] = piece_mass(conditional[f,shapes[j]],sign,a,b,audit)
                ps.append(cache[key])
            for j,x in enumerate(intersection(ps)):
                total[j] += x
        assert total[0]<=total[1]<=total[2]
        values.append(total)
    return values


def envelope(plans,conditional,audit,budget):
    cache,masses,results = {},{},{}
    for key,(counts,_,terms) in sorted(plans.items()):
        budget()
        f = key[0]
        n = counts.total()
        totals = [[Fraction(),Fraction(),Fraction()] for _ in METRICS]
        weights = {w:Fraction(c,n) for w,c in counts.items()}
        assert sum(weights.values())==1
        for width,shapes,_ in terms:
            k = f,tuple(shapes)
            if k not in masses:
                masses[k] = widths_mass(shapes,f,conditional,cache,audit)
            p = weights[width]
            for dst,src in zip(totals,masses[k],strict=True):
                for j,value in enumerate(src):
                    dst[j] += p*value
        assert all(lo<=r<=hi for lo,r,hi in totals)
        results[key] = totals
    return results


def observed(word,audit):
    if audit:
        counts = {s:[sum(1 for _ in run) for c,run in groupby(word) if c==s] for s in ('i','e')}
        return [sum(max(0,n-k+1) for n in counts[s]) for s,k in METRICS]
    return [sum(word[j:j+k]==s*k for j in range(len(word)-k+1)) for s,k in METRICS]


def summarize(rows,estimates,index,audit,budget):
    groups = defaultdict(lambda:[0,[[0,Fraction(),Fraction(),Fraction()] for _ in METRICS]])
    native_cache,ledger = {},[]
    for r in rows:
        budget()
        word = r['word']
        if word not in native_cache:
            native_cache[word] = observed(word,audit)
        native = native_cache[word]
        g = groups[r['group']]
        g[0] += 1
        for dst,n,src in zip(g[1],native,estimates[prior.key(r)],strict=True):
            dst[0] += n
            for j,p in enumerate(src,1):
                dst[j] += p
        ledger.append(dict(locus=r['locus'],position=r['position'],group=r['group'],fold=r['fold'],
                           word_sha256=edits.word_hash(word),native=native))
    packed = {}
    means = []
    for group,(count,values) in sorted(groups.items()):
        rates = [[Fraction(1000)*v/count for v in xs] for xs in values]
        means.append(rates)
        packed[group] = dict(words=count,values=[list(map(str,r)) for r in values],
                             rates=[list(map(str,r)) for r in rates])
    totals = [[sum(xs[i][j] for xs in means)/len(means) for j in range(4)] for i in range(len(METRICS))]
    rates = {s+str(k):dict(zip(('observed','lower','reset','upper'),map(str,rate),strict=True))
             for (s,k),rate in zip(METRICS,totals,strict=True)}
    boot = base.reference_bootstrap if audit else base.bootstrap
    gaps = {}
    ix = METRICS.index(('i',2))
    for direction in ('ABOVE','BELOW'):
        r = []
        neg = 0
        for g,xs in zip(packed,means,strict=True):
            obs,lo,_,hi = xs[ix]
            gap = obs-hi if direction=='ABOVE' else lo-obs
            neg += gap<0
            r.append(dict(group=g,glyphs=1,gain_bits=float(gap)))
        d = boot(r,1643000+index)
        d['summary']['negative_groups'] = neg
        gaps[direction] = d
    return dict(metrics=[s+str(k) for s,k in METRICS],exact_rates=rates,groups=packed,gaps=gaps,observed_ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(200,20)):
    entries,policy = prior.prior.prior.read_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v,records in entries.items():
        rows,_,identities = prior.prior.project(records,audit,budget)
        plans,conditional,known,training = prior.prepare(rows,budget)
        rows,gates = prior.support(rows,plans,known,(limits,(1,1)))
        views[v] = dict(identities=identities,support=gates['ALL'],training=training)
        prepared[v] = rows,plans,conditional
    checkpoint(dict(stage='PIECE_WINDOW_SUPPORT',support={v:r['support'] for v,r in views.items()}))
    if not all(r['support']['passes'] for r in views.values()):
        return dict(outcome='UNASSESSABLE_PIECE_WINDOW_SUPPORT',views=views,source_policy_counts=policy)
    for i,(v,(rows,plans,conditional)) in enumerate(prepared.items()):
        estimates = envelope(plans,conditional,audit,budget)
        views[v].update(summarize(rows,estimates,i,audit,budget))
        views[v]['plans'] = [[f,role,length,[[width,count] for width,count in sorted(plan[0].items())],
                              [[str(p) for p in metric] for metric in estimates[f,role,length]]]
                             for (f,role,length),plan in sorted(plans.items())]
        checkpoint(dict(stage='PIECE_WINDOW_VIEW_COMPLETE',view=v,primary=views[v]['exact_rates'][PRIMARY]))
    def passes(v,d):
        q = v['exact_rates'][PRIMARY]
        observed,lower,upper = (Fraction(q[k]) for k in ('observed','lower','upper'))
        exact = observed-upper if d=='ABOVE' else lower-observed
        return exact>5 and v['gaps'][d]['summary']['low']>1e-10
    if all(passes(v,'ABOVE') for v in views.values()):
        outcome = 'LITERAL_II_ABOVE_ANY_FIXED_PIECE_COUPLING'
    elif all(passes(v,'BELOW') for v in views.values()):
        outcome = 'LITERAL_II_BELOW_ANY_FIXED_PIECE_COUPLING'
    else:
        outcome = 'NO_JOINT_LITERAL_II_ENVELOPE_OBSTRUCTION'
    return dict(outcome=outcome,views=views,source_policy_counts=policy)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        for a,b in product(range(5),repeat=2):
            possibilities = [sum(x and y for x,y in zip((1,)*a+(0,)*(4-a),bs,strict=True))
                             for bs in product((0,1),repeat=4) if sum(bs)==b]
            p = [Fraction(a,4),Fraction(b,4)]
            assert intersection(p)==(Fraction(min(possibilities),4),prod(p),Fraction(max(possibilities),4))
        assert intersection([Fraction(1,7)])==(Fraction(1,7),)*3
        for n in range(6):
            for chars in product('iea',repeat=n):
                word = ''.join(chars)
                assert observed(word,False)==observed(word,True)
        raw,split,folds = prior.prior.prior.fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1))
            for v in r['views'].values():
                assert v['support']['passes'] and Fraction(v['exact_rates']['i2']['observed'])>0
                assert v['exact_rates']['i1']['lower']==v['exact_rates']['i1']['upper']
                assert any(Fraction(v['exact_rates'][metric]['lower'])<Fraction(v['exact_rates'][metric]['upper'])
                           for metric in ('i2','e2'))
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True,(10000,20))
        assert refused['outcome']=='UNASSESSABLE_PIECE_WINDOW_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,extreme_exact_couplings=True,
                      all_intersections_and_window_counts=True,width_weights_normalized=True,
                      complete_candidate=True,gzip_json_lines=True,support_refusal=True,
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
    for path in (REG,PROTOCOL,'tools/E1643.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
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
