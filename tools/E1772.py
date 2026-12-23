"""Compare conditional third-word forecasts with identical pair probabilities."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2, sqrt
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1762 as uniform, E1771 as matched_rates

base, page, edits, aligned, encode = uniform.base, uniform.page, uniform.edits, uniform.aligned, uniform.encode
matched, aligned_scope, bound = uniform.matched, uniform.aligned_scope, uniform.bound
previous, learned, relaxed = uniform.previous, uniform.learned, uniform.relaxed
SOURCE = uniform.SOURCE
PARAMS = uniform.PARAMS
OUT = 'results/E1772'
REG = 'data/metadata/E1772_registration.json'
PROTOCOL = 'experiments/E1772_IDENTICAL_PAIR_THIRD_WORD_PROTOCOL.md'
CODE = 'tools/E1772.py'
MODES = ('IID','COPY','FOCUSED','DIFFUSE')
SCORE_MARGIN = .005
RATE_MARGIN = .015


def cube_sums(rate):
    if not rate:
        return 0.,0.,0.,0.
    k = rate.denominator//rate.numerator
    assert k>=1 and k*rate<=1
    s = float(rate)*sqrt(float(rate))
    return 0.,0.,s,s/sqrt(k)


def probabilities(p, rate, audit):
    assert 0<p<=1 and 0<=rate<=F(1,3)
    if p==1 or not rate:
        return (p,)*len(MODES)
    a = float(rate)
    s3 = cube_sums(rate)
    if audit:
        odds = 1/p-1
        third = (1/p-2)*odds
        q = [p*(1+3*a*odds+s*third)/(1+a*odds) for s in s3[1:]]
    else:
        q = [(p*p*(1-3*a)+3*a*p+s*(1-p)*(1-2*p))/(p*(1-a)+a) for s in s3[1:]]
    assert all(0<x<1 for x in q)
    return p,*q


def word_counts(rows, audit):
    sizes = [r.total() for r in rows]
    pair, triple = previous.polynomial(sizes)
    if not triple:
        return pair,triple,{}
    total = sum(sizes)
    pair_projection = Counter()
    if not audit:
        for (i,a),(j,b) in combinations(enumerate(rows),2):
            outside = total-sizes[i]-sizes[j]
            for w in a.keys()&b.keys():
                pair_projection[w] += a[w]*b[w]*outside
    result = {}
    for w in sorted(set().union(*(set(r) for r in rows))):
        per = [r[w] for r in rows]
        p,t = previous.polynomial(per)
        if not p:
            continue
        q = total*p-sum(n*x*(sum(per)-x) for n,x in zip(sizes,per,strict=True)) if audit else pair_projection[w]
        assert 0<=3*t<=q
        if q:
            result[w] = q,3*t
    assert sum(q for q,_ in result.values())<=3*triple
    return pair,triple,result


def cell_score(rows, law, theta, audit):
    n,t,counts = word_counts(rows,audit)
    if not counts:
        return None
    assert t>0 and n>0
    sizes = [r.total() for r in rows]
    m = relaxed.geometry(sizes)[0]
    rate = theta*m/n
    rounds = sum(sizes)-(sum(sizes)%2==0)
    assert rate*rounds<=1 and rate*3<=1
    events, scores, predictions = [], [[] for _ in MODES], [[] for _ in MODES]
    for w,(q,h) in counts.items():
        probs = probabilities(law[w],rate,audit)
        for i,p in enumerate(probs):
            v = h*log2(p) if h else 0.
            v += (q-h)*log2(1-p) if q>h else 0.
            scores[i].append(v)
            predictions[i].append(q*p)
        events.append(dict(word_sha=edits.word_hash(w),contexts=q,matches=h,probabilities=list(probs)))
    return dict(contexts=sum(q for q,_ in counts.values()),matches=sum(h for _,h in counts.values()),
                pairs=n,triples=t,rate=str(rate),score=[fsum(x) for x in scores],predicted=[fsum(x) for x in predictions],
                ledger=events)


def project(rows, sites, stock, laws, rates, audit, budget):
    pages, identity = defaultdict(dict),{}
    for r in rows:
        p,g,l,k,w = (r[x] for x in ('page','group','locus','fold','word'))
        assert identity.setdefault(p,(g,k))==(g,k)
        if (l,r['i']) in sites and w in stock[k]:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][w] += 1
    out = defaultdict(list)
    for p,lines in sorted(pages.items()):
        budget()
        g,k = identity[p]
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            result = cell_score([z[c] for z in lines.values() if c in z],laws[k][c],rates[k],audit)
            if result:
                out[g].append(result | dict(page=p,role=c[0],kind=c[1],fold=k))
    return dict(sorted(out.items()))


def summarize(groups, seed, audit):
    table = {}
    for g,rows in groups.items():
        n,h = (sum(r[k] for r in rows) for k in ('contexts','matches'))
        table[g] = dict(contexts=n,matches=h,score=[fsum(r['score'][j] for r in rows) for j in range(len(MODES))],
                        rate=[fsum(r['predicted'][j] for r in rows)/n for j in range(len(MODES))])
    n,h = (sum(r[k] for r in table.values()) for k in ('contexts','matches'))
    support = len(groups)>=20 and n>=1000 and h>=50
    out = dict(support=support, groups=len(groups),contexts=n,matches=h,group_table=table,ledger=groups)
    if not support:
        return out
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts, calibration = {}, {}
    for i,a in enumerate(MODES):
        for j,b in enumerate(MODES):
            if i==j:
                continue
            rows = [dict(group=g,glyphs=r['contexts'],gain_bits=r['score'][i]-r['score'][j]) for g,r in table.items()]
            contrasts[a+'-'+b] = boot(rows,seed)['summary']
        vals = [r['matches']/r['contexts']-r['rate'][i] for r in table.values()]
        total = fsum(vals)
        gap = total/len(vals)
        deletions = [(total-x)/(len(vals)-1) for x in vals]
        calibration[a] = dict(gap=gap,deletions=[min(deletions),max(deletions)],
                              expected=fsum(r['rate'][i] for r in table.values())/len(vals),
                              passes=max(abs(v) for v in (gap,*deletions))<=RATE_MARGIN)
    return out | dict(contrasts=contrasts,calibration=calibration,
                      observed=fsum(r['matches']/r['contexts'] for r in table.values())/len(table))


def decision(views):
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE',[]
    winners = [a for a in MODES if all(z['contrasts'][a+'-'+b]['mean']>SCORE_MARGIN and
                                       z['contrasts'][a+'-'+b]['low']>1e-10
                                       for z in views.values() for b in MODES if a!=b)]
    calibrated = [a for a in MODES if all(z['calibration'][a]['passes'] for z in views.values())]
    return winners[0]+'_ADVANTAGE' if winners else 'UNRESOLVED', calibrated


def evaluate(raw, rates, split, folds, audit, budget, checkpoint, owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fits,training = {},{}
    for v,rs in rows.items():
        fits[v],training[v] = {},{}
        for k in sorted({r['fold'] for r in rs}):
            budget()
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in build}&{r['group'] for r in rs if r['fold']==k})
            fits[v][k],training[v][str(k)] = matched.prior.fit(build,audit,budget)
    stock = {k:set.intersection(*(f[k]['stock'] for f in fits.values())) for k in next(iter(fits.values()))}
    views,signatures = {},[]
    for i,(v,rs) in enumerate(rows.items()):
        laws = {k:learned.marginal(f,stock[k],audit) for k,f in fits[v].items()}
        groups = project(rs,sites[v],stock,laws,rates,audit,budget)
        signatures.append({g:[(r['page'],r['role'],r['kind'],r['contexts'],r['matches'],r['rate']) for r in cs]
                           for g,cs in groups.items()})
        views[v] = summarize(groups,1772000+i,audit) | dict(training=training[v])
        checkpoint(dict(view=v,support=views[v]['support'],groups=len(groups),contexts=views[v]['contexts']))
    assert signatures[0]==signatures[1]
    outcome, calibrated = decision(views)
    return dict(outcome=outcome,decision=dict(status=outcome,calibrated=calibrated),views=views,
                rates={str(k):str(v) for k,v in rates.items()},
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    matched_rates.projection.qualify()
    x = [Counter(a=2,b=1),Counter(a=1,c=2),Counter(a=1,b=1),Counter(b=1,c=1)]
    a,b,c = word_counts(x,False)
    assert (a,b,c)==word_counts(x,True)
    t,q,u = matched_rates.projection.matched_moments(x,False)
    assert b==t and sum(x[0] for x in c.values())==q and sum(x[1] for x in c.values())==3*u
    p = (.2,.3,.5)
    rate = F(1,4)
    models = [(0,0.),(1,.5),(4,.25)]
    for w, pw in enumerate(p):
        numerators, denominators = [], []
        for k,weight in models:
            pair, triples, joint = [],[[],[],[]],[[],[],[]]
            for anchors in product(range(len(p)),repeat=k):
                event = 1.
                for a in anchors:
                    event *= p[a]
                law = [(1-k*weight)*v+weight*anchors.count(i) for i,v in enumerate(p)]
                pair.append(event*law[w]**2)
                for j,v in enumerate(law):
                    triples[j].append(event*law[w]**2*v)
                    joint[j].append(event*law[w]*v)
            if k:
                expected_joint = [(1-float(rate))*pw*v+float(rate)*pw*(j==w) for j,v in enumerate(p)]
                assert max(abs(fsum(z)-y) for z,y in zip(joint,expected_joint,strict=True))<1e-14
            denominators.append(fsum(pair))
            numerators.append([fsum(x) for x in triples])
        copy_pair = (1-float(rate))*pw*pw+float(rate)*pw
        copy_all = (1-3*float(rate))*pw**3+3*float(rate)*pw*pw
        expected = (pw,copy_all/copy_pair,numerators[1][w]/copy_pair,numerators[2][w]/copy_pair)
        assert all(abs(x-copy_pair)<1e-14 for x in denominators[1:])
        for k in (1,2):
            nonmatches = [j for j in range(len(p)) if j!=w]
            assert abs(fsum(numerators[k])-copy_pair)<1e-14
            assert abs(numerators[k][nonmatches[0]]/p[nonmatches[0]]-
                       numerators[k][nonmatches[1]]/p[nonmatches[1]])<1e-14
        for audit in (False,True):
            assert max(abs(a-b) for a,b in zip(expected,probabilities(pw,rate,audit),strict=True))<1e-14
            assert probabilities(pw,F(0),audit)==(pw,)*4


def read_rates(path, digest, owned):
    data = (ROOT/path).read_bytes()
    assert len(data)<2*1024**2 and sha256(data).hexdigest()==digest
    r = json.loads(data)
    assert r['outcome']==('OWNED' if owned else 'UNRESOLVED') and r['audit']=='PASS' and r['protected_passes']==0
    p = r['parameters']
    assert all(v['qualified'] for v in p.values())
    rates = {int(k):F(str(v['theta'])) for k,v in p.items()}
    assert set(rates)==set(range(5)) and all(0<=v<=F(1,2) for v in rates.values())
    return rates


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        (path,digest),(param,pdigest) = sources.items()
        base.write(f'{out}/{phase}_parameter_journal.json',dict(path=param,sha256=pdigest))
        consumed.append(param)
        rates = read_rates(param,pdigest,owned)
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),rates,split,folds,audit,budget,checkpoint,owned)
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
    path,param = out+'/invented.jsonl.gz',out+'/invented_rates.json'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    base.write(param,dict(outcome='OWNED',audit='PASS',protected_passes=0,
               parameters={str(k):dict(qualified=True,theta=.2) for k in range(5)}))
    sources = {p:base.sha(p) for p in (path,param)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(v['support'] and v['matches']>0 for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['all matched pair outcomes by direct anchor enumeration','normalized three-word forecasts',
                'identical projected pair counts','full invented aligned forecast audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    text_path, = (k for k in SOURCE if k!=PARAMS)
    ordered = {text_path:SOURCE[text_path],PARAMS:SOURCE[PARAMS]}
    print(json.dumps(run_once(ordered,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
