"""Locate binary vocabulary dependence at matched shape marginals."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1688 as shared, E1691 as fixture_source

page,base,edits,encode,prior = shared.page,shared.base,shared.edits,shared.encode,shared.prior
SOURCE = shared.SOURCE
OUT = 'results/E1695'
REG = 'data/metadata/E1695_registration.json'
PROTOCOL = 'experiments/E1695_MATCHED_NOVELTY_REGIMES_PROTOCOL.md'
CODE = 'tools/E1695.py'
LAWS = ('SHAPE','PAGE','GROUP')
GRID = (0.,.25,.5,.75,1.)
METRICS = ('NOVEL','CROSS_SHAPE_PAGE','CROSS_SHAPE_BETWEEN_PAGES')
R = page.PRIOR


def mixed_log(a,b):
    hi,lo = max(a,b),min(a,b)
    return hi+log2((1+2**(lo-hi))/2)


def chance(theta,eta,sign,n,h):
    shifted = theta+sign*eta*theta*(1-theta)
    return (R*shifted+h)/(R+n)


def components(events,eta,audit):
    values = []
    for sign in (-1,1):
        terms = []
        for theta,y,n,h in events:
            if audit:
                base_novel = (R*theta+h)/(R+n)
                tilt = (R/(R+n))*sign*eta*theta*(1-theta)
                p = base_novel+tilt
            else:
                p = chance(theta,eta,sign,n,h)
            assert 0<p<1
            terms.append(log2(p if y else 1-p))
        values.append(fsum(terms))
    return values


def inner_annotated(rows,identities,outer,audit,budget):
    events,receipt = shared.inner_events(rows,identities,outer,audit,budget)
    training = [r for r in rows if r['fold']!=outer]
    offsets = {r['locus']:r['conversion_identity']['source_line_start'] for r in identities}
    by_shape = defaultdict(lambda:defaultdict(set))
    for r in training:
        w = r['word']
        by_shape[prior.model.shape(w)][r['fold']].add(w)
    folds = sorted({r['fold'] for r in training})
    stocks = {}
    for f in folds:
        stocks[f] = {shape:set.union(set(),*(v for k,v in groups.items() if k!=f))
                     for shape,groups in by_shape.items()}
    eligible = []
    for r in sorted(training,key=lambda r:(r['page'],offsets[r['locus']],r['locus'],r['position'])):
        budget()
        shape = prior.model.shape(r['word'])
        stock = stocks[r['fold']][shape]
        if len(stock)>=2:
            eligible.append((r,shape,r['word'] not in stock))
    fitted = shared.fitted(events,audit)
    cells = defaultdict(list)
    checksum = sha256()
    for (r,shape,label),(role,s,stage,(y,n,h)) in zip(eligible,events,strict=True):
        assert (role,s,y,stage)==(r['role'],shape,label,int(n>0))
        key = r['group'],r['page'],shape
        seq = cells[key]
        assert n==len(seq) and h==sum(e[1] for e in seq)
        theta,_ = shared.lookups(fitted,role,shape,stage)
        seq.append((theta,y,n,h))
        checksum.update(encode([r['locus'],r['position'],*key,y,n,h]))
    return fitted,dict(cells),receipt | dict(annotated_sha256=checksum.hexdigest())


def fit_eta(cells,audit):
    totals = Counter()
    for (g,_,_),events in cells.items():
        totals[g] += len(events)
    means = []
    for eta in GRID:
        grouped = defaultdict(list)
        for (g,_,_),events in cells.items():
            grouped[g].append(mixed_log(*components(events,eta,audit)))
        means.append(fsum(fsum(v)/totals[g] for g,v in grouped.items())/len(grouped))
    best = max(means)
    return next(e for e,v in zip(GRID,means,strict=True) if v>=best-1e-12),means


def query_cells(queries,fits,budget):
    cells = defaultdict(list)
    counts = Counter()
    ledger = []
    for _,r,key in queries:
        budget()
        g,p,f,role = (r[k] for k in ('group','page','fold','role'))
        shape = key[1:]
        cell = g,p,shape
        seq = cells[cell]
        n,h = len(seq),counts[cell]
        theta,_ = shared.lookups(fits[f][0],role,shape,int(n>0))
        eta = fits[f][1]
        y = r['novel']
        seq.append((theta,y,n,h))
        counts[cell] += int(y)
        ledger.append([r['locus'],r['position'],g,p,role,list(key),r['word_sha256'],y,n,h,theta,eta])
    tree = defaultdict(lambda:defaultdict(dict))
    group_folds = {r['group']:r['fold'] for _,r,_ in queries}
    for (g,p,s),seq in sorted(cells.items()):
        tree[g][p][s] = seq
    return tree,group_folds,ledger


def joint_scores(pages,eta,audit):
    shapes,page_logs = [],[]
    words = 0
    for cells in pages.values():
        rows = []
        for seq in cells.values():
            words += len(seq)
            two = components(seq,eta,audit)
            shapes.append(mixed_log(*two))
            rows.append(two)
        page_logs.append([fsum(x) for x in zip(*rows,strict=True)])
    scores = [fsum(shapes),fsum(mixed_log(*x) for x in page_logs),
              mixed_log(*(fsum(x) for x in zip(*page_logs,strict=True)))]
    return words,scores


def score(tree,group_folds,fits,audit,index):
    groups = {}
    for g,pages in tree.items():
        n,values = joint_scores(pages,fits[group_folds[g]][1],audit)
        groups[g] = dict(words=n,scores=values)
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for i,j in combinations(range(3),2):
        detail = [dict(group=g,glyphs=r['words'],gain_bits=r['scores'][i]-r['scores'][j])
                  for g,r in sorted(groups.items())]
        result = boot(detail,1695000+index)
        result['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in detail)
        contrasts[LAWS[i]+'-'+LAWS[j]] = result
    return dict(group_scores=groups,contrasts=contrasts)


def unconditional(seq):
    previous = 0.
    out = []
    for theta,_,n,_ in seq:
        p = (R*theta+previous)/(R+n)
        out.append(p)
        previous += p
    return out


def arrange(tree):
    sizes,centers,actual = {},{},{}
    for g,pages in tree.items():
        sizes[g],centers[g],actual[g] = {},{},{}
        for p,cells in pages.items():
            sizes[g][p] = {s:len(seq) for s,seq in cells.items()}
            centers[g][p] = {s:fsum(unconditional(seq)) for s,seq in cells.items()}
            actual[g][p] = {s:sum(y for _,y,_,_ in seq) for s,seq in cells.items()}
    return sizes,centers,actual


def opportunities(sizes):
    group_pairs = {}
    for g,pages in sizes.items():
        within = sum(a*b for cells in pages.values() for a,b in combinations(cells.values(),2))
        between = sum(sum(a.values())*sum(b.values())-sum(a[s]*b.get(s,0) for s in a)
                      for a,b in combinations(pages.values(),2))
        group_pairs[g] = (within,between)
    return group_pairs


def rates(sizes,centers,actual,pairs):
    details = {}
    total,within,between = [],[],[]
    for g,pages in actual.items():
        n = sum(sum(shapes.values()) for shapes in sizes[g].values())
        novelty = sum(sum(shapes.values()) for shapes in pages.values())
        residual = {p:{s:k-centers[g][p][s] for s,k in cells.items()} for p,cells in pages.items()}
        a,b = pairs[g]
        local = fsum(x*y for cells in residual.values() for x,y in combinations(cells.values(),2))
        across = fsum(fsum(x.values())*fsum(y.values())-fsum(v*y.get(s,0.) for s,v in x.items())
                      for x,y in combinations(residual.values(),2))
        total.append(novelty/n)
        if a:
            within.append(local/a)
        if b:
            between.append(across/b)
        details[g] = [n,novelty,a,local,b,across]
    values = [1000*fsum(v)/len(v) if v else None for v in (total,within,between)]
    return details,values


def generate(tree,group_folds,fits,law,rng,budget):
    generated = {}
    history = bytearray()
    for g,pages in tree.items():
        budget()
        eta = fits[group_folds[g]][1]
        group_sign = 2*rng.randrange(2)-1 if law=='GROUP' else 0
        generated[g] = {}
        for p,cells in pages.items():
            sign = group_sign or (2*rng.randrange(2)-1 if law=='PAGE' else 0)
            generated[g][p] = {}
            for s,seq in cells.items():
                local_sign = sign or (2*rng.randrange(2)-1)
                h = 0
                for theta,_,n,_ in seq:
                    y = rng.random()<chance(theta,eta,local_sign,n,h)
                    h += int(y)
                    history.append(int(y))
                generated[g][p][s] = h
    return generated,sha256(history).hexdigest()


def panel(tree,group_folds,fits,index,budget,checkpoint):
    sizes,centers,actual = arrange(tree)
    pairs = opportunities(sizes)
    counts,observed = rates(sizes,centers,actual,pairs)
    models = {}
    for i,law in enumerate(LAWS):
        rows = []
        for rep in range(page.REPLICATES):
            budget()
            seed = 1695100+10000*index+100*i+rep
            generated,digest = generate(tree,group_folds,fits,law,Random(seed),budget)
            details,values = rates(sizes,centers,generated,pairs)
            rows.append(dict(seed=seed,hash=digest,details=details,rates=values))
            if rep%10==9 or rep==page.REPLICATES-1:
                checkpoint(dict(view=index,law=law,replicates=rep+1,last_hash=digest))
        summary = {}
        for j,m in enumerate(METRICS):
            vals = [r['rates'][j] for r in rows]
            o,mean = observed[j],fsum(vals)/len(vals)
            low,high = min(vals),max(vals)
            summary[m] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=rows,summary=summary,passes=all(x['passes'] for x in summary.values()))
    return dict(observed=observed,observed_group_counts=counts,models=models)


def support_of(queries):
    sizes = defaultdict(lambda:defaultdict(Counter))
    for _,r,key in queries:
        sizes[r['group']][r['page']][key[1:]] += 1
    pairs = opportunities(sizes)
    return dict(words=len(queries),groups=len(sizes),within=sum(v[0] for v in pairs.values()),
        within_groups=sum(v[0]>0 for v in pairs.values()),between=sum(v[1] for v in pairs.values()),
        between_groups=sum(v[1]>0 for v in pairs.values()))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        rows,identities,coverage = prior.previous.project(entries[v],budget)
        queries,rejected,tables,_,roster = prior.prepare(rows,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==shared.setup.owned_source.EXPECTED[v]
        queries = page.ordered(queries,identities)
        support = support_of(queries)
        views[v] = dict(support=support,identities=identities,coverage=coverage,rejected=rejected,stocks=roster)
        prepared[v] = rows,identities,queries,sorted(tables)
        checkpoint(dict(view=v,support=support))
    limits = dict(words=1000,groups=20,within=500,within_groups=20,between=300,between_groups=15)
    if any(any(v['support'][k]<n for k,n in limits.items()) for v in views.values()):
        return dict(outcome='UNASSESSABLE_NOVELTY_REGIMES',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        rows,identities,queries,fold_ids = prepared[v]
        fits,receipts = {},{}
        for f in fold_ids:
            theta,cells,receipt = inner_annotated(rows,identities,f,audit,budget)
            eta,scores = fit_eta(cells,audit)
            fits[f] = theta,eta
            receipts[str(f)] = dict(eta=eta,grid_scores=scores,inner=receipt,
                groups=len({k[0] for k in cells}),shape_cells=len(cells))
        tree,group_folds,ledger = query_cells(queries,fits,budget)
        views[v].update(score(tree,group_folds,fits,audit,i),fits=receipts,ledger=ledger)
        views[v]['panel'] = panel(tree,group_folds,fits,i,budget,checkpoint)
    def wins(a,b):
        forward = LAWS.index(a)<LAWS.index(b)
        k,sign = (a+'-'+b,1) if forward else (b+'-'+a,-1)
        return all(sign*s['mean']>.02 and sign*s['low' if forward else 'high']>1e-10 for s in
                   (v['contrasts'][k]['summary'] for v in views.values()))
    winners = [a for a in LAWS if all(wins(a,b) for b in LAWS if a!=b)]
    assert len(winners)<=1
    joint = {a:all(v['panel']['models'][a]['passes'] for v in views.values()) for a in LAWS}
    tests = dict(page_over_shape=wins('PAGE','SHAPE'),group_over_page=wins('GROUP','PAGE'))
    return dict(outcome=winners[0]+'_WINS_NOVELTY_REGIMES' if winners else 'UNRESOLVED_NOVELTY_REGIMES',
                joint=joint,tests=tests,views=views,source_policy_counts=policy)


def qualify():
    assert len(shared.setup.layout_metadata())==2
    eta = Fraction(1)
    theta = Fraction(1,2)
    shape = (5,'a','d')
    other = (6,'a','d')
    all_rates = defaultdict(Fraction)
    for labels in product((False,True),repeat=4):
        x,y,z,w = labels
        a = [(theta,x,0,0),(theta,y,1,int(x))]
        b = [(theta,z,0,0),(theta,w,1,int(z))]
        def p(seq,sign):
            result = Fraction(1)
            for t,event,n,h in seq:
                q = chance(t,eta,sign,n,h)
                result *= q if event else 1-q
            return result
        u,v = [p(a,s) for s in (-1,1)],[p(b,s) for s in (-1,1)]
        independent = sum(u)*sum(v)/4
        common = sum(q*r for q,r in zip(u,v,strict=True))/2
        all_rates['INDEPENDENT'] += independent
        all_rates['COMMON'] += common
        all_rates['marginal',x,'INDEPENDENT'] += independent
        all_rates['marginal',x,'COMMON'] += common
        for audit in (False,True):
            _,same = joint_scores({'p':{shape:a,other:b}},float(eta),audit)
            _,apart = joint_scores({'p':{shape:a},'q':{other:b}},float(eta),audit)
            assert all(abs(2**k-float(ref))<1e-12 for k,ref in zip(same,(independent,common,common),strict=True))
            assert all(abs(2**k-float(ref))<1e-12 for k,ref in zip(apart,(independent,independent,common),strict=True))
            if len(set(labels))==1:
                assert common>independent
            elif x==y and z==w and x!=z:
                assert common<independent
    assert all_rates['INDEPENDENT']==all_rates['COMMON']==1
    assert all(all_rates['marginal',x,m]==Fraction(1,2) for x in (False,True) for m in ('INDEPENDENT','COMMON'))


def fixture():
    for row,split,folds in fixture_source.fixture():
        g = row['folio_group']
        face = 'rv'[((row['source_line_start']-1)//45)%2]
        locus = g+face+'.'+row['locus_id'].split('.',1)[1]
        split = {k:v | dict(pages=[k+'r',k+'v']) for k,v in split.items()}
        yield row | dict(locus_id=locus),split,folds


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
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['ledger']) for v in r['views'].values())==17676
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive matched shape and page marginals','correlated and discordant cases',
                'independent inner identity alignment','native layout loader',
                '17,676 invented rows across two-page groups and 294 draws','full audit']))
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
    split,folds = shared.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
