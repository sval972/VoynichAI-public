"""Score complete third words given two unequal observed context spellings."""
from fractions import Fraction as F
from itertools import combinations, product
from math import fsum, log2
from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1772 as earlier

base, page, edits, aligned, encode = earlier.base, earlier.page, earlier.edits, earlier.aligned, earlier.encode
matched, aligned_scope, bound = earlier.matched, earlier.aligned_scope, earlier.bound
previous, learned, relaxed = earlier.previous, earlier.learned, earlier.relaxed
SOURCE, PARAMS, MODES = earlier.SOURCE, earlier.PARAMS, earlier.MODES
read_rates = earlier.read_rates
OUT = 'results/E1773'
REG = 'data/metadata/E1773_registration.json'
PROTOCOL = 'experiments/E1773_UNEQUAL_PAIR_THIRD_WORD_PROTOCOL.md'
CODE = 'tools/E1773.py'


def context_mass(rows, sizes, pairs, projected, law, audit):
    mass = [fsum(n*law[w] for w,n in r.items()) for r in rows]
    if audit:
        whole = 2*fsum(mass[i]*sizes[j]*sizes[k]+mass[j]*sizes[i]*sizes[k]+mass[k]*sizes[i]*sizes[j]
                       for i,j,k in combinations(range(len(rows)),3))
    else:
        n = sum(sizes)
        whole = 2*fsum(z*(pairs-s*(n-s)) for z,s in zip(mass,sizes,strict=True))
    return whole-2*fsum(law[w]*q for w,(q,_) in projected.items())


def conditional_coefficients(rate):
    a = float(rate)
    assert 0<=rate<=F(1,3)
    coefficients = [(1.,0.)]
    for s in earlier.cube_sums(rate)[1:]:
        ratio, extra = (1-3*a+2*s)/(1-a), (a-s)/(1-a)
        assert ratio>=0 and extra>=0 and abs(ratio+2*extra-1)<1e-12
        coefficients.append((ratio,extra))
    return coefficients


def cell_score(rows, law, theta, audit):
    pairs,triples,projected = earlier.word_counts(rows,audit)
    if not triples:
        return None
    contexts = 3*triples-sum(q for q,_ in projected.values())
    if not contexts:
        return None
    one_pair = {w:q-h for w,(q,h) in projected.items()}
    distinct = triples-sum(q-2*(h//3) for q,h in projected.values())
    assert distinct>=0 and contexts==3*distinct+2*sum(one_pair.values())
    sizes = [r.total() for r in rows]
    m = relaxed.geometry(sizes)[0]
    rate = theta*m/pairs
    rounds = sum(sizes)-(sum(sizes)%2==0)
    assert rate*rounds<=1 and 3*rate<=1
    mass = context_mass(rows,sizes,pairs,projected,law,audit)
    assert -1e-9<=mass<=contexts+1e-9
    coefs = conditional_coefficients(rate)
    gains,predicted = [],[]
    for i,(ratio,extra) in enumerate(coefs):
        if audit and i:
            a,s = float(rate),earlier.cube_sums(rate)[i]
            def gain(p):
                return log2((1+a*(1/p-3)+s*(2-1/p))/(1-a))
        else:
            def gain(p):
                return log2(ratio+extra/p)
        score = (3*distinct*log2(ratio) if distinct else 0.)+2*fsum(n*gain(law[w]) for w,n in one_pair.items() if n)
        expected = ratio*mass+2*extra*contexts
        assert -1e-9<=expected<=contexts+1e-9
        gains.append(score)
        predicted.append(expected)
    return dict(contexts=contexts,matches=2*sum(one_pair.values()),pairs=pairs,triples=triples,rate=str(rate),
                score=gains,predicted=predicted,distinct_triples=distinct,context_mass=mass,
                ledger=[dict(word_sha=edits.word_hash(w),one_pair_triples=n,p=law[w]) for w,n in one_pair.items() if n])


def qualify():
    earlier.qualify()
    p = {'a':.2,'b':.3,'c':.5}
    for rows in ([Counter(a=2,b=1),Counter(a=1,c=2),Counter(a=1,b=1),Counter(b=1,c=1)],
                 [Counter(a=1),Counter(b=1),Counter(c=1)]):
        x = [list(r.elements()) for r in rows]
        theta = F(1,5)
        for audit in (False,True):
            r = cell_score(rows,p,theta,audit)
            rate = F(r['rate'])
            a = float(rate)
            count,hit = 0,0
            scores,pred = [0.]*len(MODES),[0.]*len(MODES)
            for triple in combinations(x,3):
                for words in product(*triple):
                    for i,y in enumerate(words):
                        visible = [v for j,v in enumerate(words) if j!=i]
                        if visible[0]==visible[1]:
                            continue
                        count += 1
                        hit += y in visible
                        for j,s in enumerate(earlier.cube_sums(rate)):
                            local_rate = a if j else 0.
                            q = {w:(pw*(1+local_rate*((1/pw if w in visible else 0)-3))+
                                    s*(2*pw-(w in visible)))/(1-local_rate) for w,pw in p.items()}
                            assert abs(fsum(q.values())-1)<1e-14 and min(q.values())>0
                            scores[j] += log2(q[y]/p[y])
                            pred[j] += fsum(q[w] for w in visible)
            assert count==r['contexts'] and hit==r['matches']
            assert max(abs(x-y) for x,y in zip(scores,r['score'],strict=True))<1e-11
            assert max(abs(x-y) for x,y in zip(pred,r['predicted'],strict=True))<1e-11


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
        views[v] = earlier.summarize(groups,1773000+i,audit) | dict(training=training[v])
        views[v]['support'] &= views[v]['contexts']>=10000
        checkpoint(dict(view=v,support=views[v]['support'],groups=len(groups),contexts=views[v]['contexts']))
    assert signatures[0]==signatures[1]
    outcome, calibrated = earlier.decision(views)
    return dict(outcome=outcome,decision=dict(status=outcome,calibrated=calibrated),views=views,
                rates={str(k):str(v) for k,v in rates.items()},
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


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
        checks=['exact unequal context projection','normalization and all-distinct fixtures','complete relative score by direct enumeration','full invented aligned unequal-context audit']))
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
