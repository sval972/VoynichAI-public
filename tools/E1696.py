"""Separate line-role and alphabet effects on compulsory novelty."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1694 as historical, E1687 as floor

base,edits,encode,prior = floor.base,floor.edits,floor.encode,floor.prior
fresh = historical.fresh
SOURCE = floor.SOURCE
OUT = 'results/E1696'
REG = 'data/metadata/E1696_registration.json'
PROTOCOL = 'experiments/E1696_ROLE_ALPHABET_NOVELTY_FACTORIAL_PROTOCOL.md'
CODE = 'tools/E1696.py'
ROLES = fresh.bound.ROLES
LAWS = ('RF','RA','PF','PA')
EFFECTS = ('TOTAL','ROLE','ALPHABET','INTERACTION','ROLE_MINUS_ALPHABET')


def adaptive(w,role,tables,alphabet,audit):
    shape = prior.model.shape(w)
    values = []
    for i in range(1,len(w)-1):
        char = w[i]
        pos = tables.get(('POSITION',role,len(w),i),Counter())
        p = historical.position_prob(char,pos,alphabet)
        for k in (('EDGES',role,shape,i),('CHAIN',role,shape,i,w[max(0,i-2):i])):
            counts = tables.get(k,Counter())
            n = counts.total()
            if audit and n:
                p = Fraction(n,n+8)*Fraction(counts[char],n)+Fraction(8,n+8)*p
            else:
                p = (counts[char]+8*p)/(n+8)
        values.append(p)
    return prod(values)


def q_at(stock,spliced,role,tables,alphabet,audit,budget):
    fixed,adapt = [],[]
    for w in sorted(stock):
        budget()
        fixed.append(prior.model.baseline(role,w,tables,audit))
        adapt.append(adaptive(w,role,tables,alphabet,audit))
    p = [1-(7*floor.setup.owned_source.total(b,audit)+spliced)/8 for b in (fixed,adapt)]
    assert all(0<q<1 for q in p)
    return p


def fits(rows,original_tables,stocks,seed_keys,audit,budget):
    needed = defaultdict(set)
    for _,_,key in seed_keys:
        needed[key[0]].add(key)
    forecasts = {law:{} for law in LAWS}
    receipts = {}
    for f,keys in sorted(needed.items()):
        budget()
        train = [r for r in rows if r['fold']!=f]
        alphabet = {c for r in train for c in r['word']}
        pooled = prior.model.fit([r | dict(role='BODY') for r in train])
        receipts[str(f)] = dict(words=len(train),groups=sorted({r['group'] for r in train}),alphabet=sorted(alphabet))
        for key in sorted(keys):
            stock = stocks[key].words
            spliced = float(historical.splice_mass(stock,audit))
            p = q_at(stock,spliced,'BODY',pooled,alphabet,audit,budget)
            role_probs = [q_at(stock,spliced,role,original_tables[f],alphabet,audit,budget) for role in ROLES]
            for j,law in enumerate(LAWS):
                forecasts[law][key] = [r[j] for r in role_probs] if j<2 else [p[j-2]]*len(ROLES)
    return forecasts,receipts


def effects(values):
    rf,ra,pf,pa = values
    role = ((rf-pf)+(ra-pa))/2
    alpha = ((rf-ra)+(pf-pa))/2
    interaction = (rf-pf)-(ra-pa)
    return rf-pa,role,alpha,interaction,role-alpha


def observed_frame(queries):
    cohorts,seeds = defaultdict(list),{}
    ledger = []
    for _,r,key in queries:
        g,p,role,y = r['group'],r['page'],r['role'],r['novel']
        cohorts[g].append(y)
        identity = [r['locus'],r['position'],g,p,role,list(key),r['word_sha256'],y]
        seeds.setdefault((g,p,key),identity)
        ledger.append(identity)
    shapes = {k:[r[4]] for k,r in seeds.items()}
    support = dict(words=len(queries),groups=len(cohorts),seeds=len(seeds),novel=sum(r[-1] for r in ledger))
    return cohorts,seeds,shapes,ledger,support


def contrast(rows,seed,audit):
    boot = base.reference_bootstrap if audit else base.bootstrap
    result = {}
    for j,effect in enumerate(EFFECTS):
        detail = [dict(group=g,glyphs=n,gain_bits=e[j]) for g,n,e in rows]
        b = boot(detail,seed)
        b['summary']['negative_groups'] = sum(x['gain_bits']/x['glyphs']<-1e-10 for x in detail)
        result[effect] = b
    return result


def summarize(cohorts,seeds,shapes,forecasts,index,audit,budget):
    groups = defaultdict(list)
    for (g,_,k),r in sorted(seeds.items()):
        role,y = r[4],r[-1]
        j = ROLES.index(role)
        q = [forecasts[m][k][j] for m in LAWS]
        scores = [log2(x if y else 1-x) for x in q]
        groups[g].append((y,q,scores))
    floor_rows,score_rows,details = [],[],[]
    for g,rows in sorted(groups.items()):
        n,m = len(cohorts[g]),len(rows)
        prob_sums = [fsum(r[1][j] for r in rows) for j in range(4)]
        score_sums = [fsum(r[2][j] for r in rows) for j in range(4)]
        floor_rows.append((g,n,effects([1000*x for x in prob_sums])))
        score_rows.append((g,m,effects(score_sums)))
        details.append(dict(group=g,words=n,seeds=m,novel=sum(y for y,_,_ in rows),prob_sums=prob_sums))
    floors = {m:fresh.floor_summary(cohorts,shapes,forecasts[m],False,audit,1696000+2*index,budget) for m in LAWS}
    observed = 1000*fsum(r['novel']/r['seeds'] for r in details)/len(details)
    expected = {m:1000*fsum(r['prob_sums'][j]/r['seeds'] for r in details)/len(details) for j,m in enumerate(LAWS)}
    return dict(floor_effects=contrast(floor_rows,1696000+2*index,audit),
                score_effects=contrast(score_rows,1696001+2*index,audit),floors=floors,
                calibration=dict(observed=observed,expected=expected,passes={m:abs(q-observed)<=5 for m,q in expected.items()},
                                 groups=details))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        rows,identities,coverage = prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(rows,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==floor.setup.owned_source.EXPECTED[v]
        queries = floor.setup.page.ordered(queries,identities)
        cohorts,seeds,shapes,ledger,support = observed_frame(queries)
        views[v] = dict(support=support,identities=identities,coverage=coverage,rejected=rejected,stocks=roster,
                        ledger=ledger,seeds=[r for _,r in sorted(seeds.items())])
        prepared[v] = rows,tables,stocks,cohorts,seeds,shapes
        checkpoint(dict(view=v,support=support))
    if any(v['support']['words']<1000 or v['support']['groups']<20 or v['support']['seeds']<300 for v in views.values()):
        return dict(outcome='UNASSESSABLE_ROLE_ALPHABET',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        rows,tables,stocks,cohorts,seeds,shapes = prepared[v]
        forecasts,receipts = fits(rows,tables,stocks,seeds,audit,budget)
        views[v].update(summarize(cohorts,seeds,shapes,forecasts,i,audit,budget),fit_receipts=receipts,
                        forecasts={m:[[list(k),q] for k,q in sorted(table.items())] for m,table in forecasts.items()})
    def positive(effect,sign):
        return all(sign*s['mean']>10 and sign*s['low' if sign==1 else 'high']>1e-10 for s in
                   (v['floor_effects'][effect]['summary'] for v in views.values()))
    role = positive('ROLE',1) and positive('ROLE_MINUS_ALPHABET',1)
    alpha = positive('ALPHABET',1) and positive('ROLE_MINUS_ALPHABET',-1)
    assert not (role and alpha)
    outcome = 'ROLE_DOMINATES_NOVELTY_SHIFT' if role else 'ALPHABET_DOMINATES_NOVELTY_SHIFT' if alpha else 'UNRESOLVED_ROLE_ALPHABET'
    return dict(outcome=outcome,views=views,source_policy_counts=policy)


def qualify():
    assert len(floor.setup.layout_metadata())==2
    role = 'BODY'
    stock = {'aaabd','aabab','aoabd'}
    shaped = {'aaabd','aoabd'}
    rows = [dict(word=w,role=role) for w in sorted(stock)]
    tables = prior.model.fit(rows)
    alphabet = set().union(*map(set,stock))
    missing = 'ꝛ'
    for audit in (False,True):
        total = Fraction()
        for letters in product(sorted(alphabet)+[missing],repeat=3):
            w = 'a'+''.join(letters)+'d'
            multiplicity = (historical.SCALARS-len(alphabet))**letters.count(missing)
            total += multiplicity*adaptive(w,role,tables,alphabet,audit)
        assert total==1
        old = prior.Stock(shaped,audit)
        p = sum(old.probabilities(w)[0]['SPLICE'] for w in shaped)
        assert p==historical.splice_mass(shaped,audit)
    t,r,a,_,d = effects(tuple(Fraction(x) for x in ('3/4','2/3','1/2','1/3')))
    assert t==r+a and d==r-a


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,floor.setup.page.working_set())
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
        return floor.setup.page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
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
        for row,split,folds in floor.setup.owned_source.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['ledger']) for v in r['views'].values())==17676
    assert all(len(v['floors'])==4 for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact full alphabet normalization and known splice mass','additive factor identity',
                'native layout loader','matched full-size 17,676-word seed frame and complete audit']))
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
    split,folds = floor.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
