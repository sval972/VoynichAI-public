"""Compare independent, line-reset and page-shared lexical repertoires."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1671 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,edits,model,encode = prior.base,prior.edits,prior.model,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1680'
REG = 'data/metadata/E1680_registration.json'
PROTOCOL = 'experiments/E1680_PAGE_REPERTOIRE_PROTOCOL.md'
CODE = 'tools/E1680.py'
LAWS = ('IID','LINE','PAGE')
ALPHA = 7


def cell(row,key):
    return (row['role'],*key,row['novel'])


def support(queries):
    seen = defaultdict(set)
    groups = set()
    opportunities = 0
    for _,r,key in queries:
        prior = seen[r['page'],cell(r,key)]
        if prior-{r['locus']}:
            opportunities += 1
            groups.add(r['group'])
        prior.add(r['locus'])
    return dict(words=len(queries),cross_line=opportunities,cross_line_groups=len(groups))


def count_product(rows,q):
    counts = Counter(rows)
    terms = [log2(ALPHA*q[w]+i) for w,n in counts.items() for i in range(n)]
    return fsum(terms)-fsum(log2(ALPHA+i) for i in range(len(rows)))


def score(queries,tables,stocks,audit,budget):
    membership,probabilities = {},{}
    groups = defaultdict(list)
    page_counts,line_counts = defaultdict(Counter),defaultdict(Counter)
    q_by_cell = defaultdict(dict)
    proof = {'LINE':defaultdict(list),'PAGE':defaultdict(list)}
    for w,row,key in queries:
        budget()
        role,fold = row['role'],row['fold']
        slot = (role,*key)
        novel = row['novel']
        if slot not in membership:
            membership[slot] = prior.masses(role,stocks[key],tables[fold],audit,budget)[0]['SPLICE']
        if (slot,w) not in probabilities:
            b = model.baseline(role,w,tables[fold],audit)
            active,_ = stocks[key].probabilities(w)
            original = (1-model.ACTIVE)*b+model.ACTIVE*active['SPLICE']
            q = membership[slot]
            probabilities[slot,w] = float(original)/(1-q if novel else q)
        p = probabilities[slot,w]
        assert 0<p<=1+1e-12 and (w not in stocks[key].words)==novel
        frame = cell(row,key)
        assert q_by_cell[frame].setdefault(w,p)==p
        page_key = row['group'],row['page'],frame
        line_key = row['group'],row['locus'],frame
        past = page_counts[page_key]
        line = line_counts[line_key]
        assert line.keys()<=past.keys()
        earlier = fsum(q_by_cell[frame][x] for x in past)
        assert earlier<=1+1e-12
        earlier = min(1.,earlier)
        repeat = w in past
        result = dict(group=row['group'],locus=row['locus'],position=row['position'],novel=novel,cell=list(frame),
            word_sha256=row['word_sha256'],base_prob=p,actual_repeat=repeat,
            prior_counts=[line.total(),line[w],past.total(),past[w]],previous_base_mass=earlier)
        ll,rate = dict(IID=log2(p)),dict(IID=earlier)
        for law,c in (('LINE',line),('PAGE',past)):
            n = c.total()
            ll[law] = log2((ALPHA*p+c[w])/(ALPHA+n))
            rate[law] = (ALPHA*earlier+n)/(ALPHA+n)
        result.update(log2=ll,repeat=rate)
        groups[row['group']].append(result)
        for law,scope in (('LINE',line_key),('PAGE',page_key)):
            proof[law][scope].append(w)
        line[w] += 1
        past[w] += 1
    if audit:
        for law,states in proof.items():
            checked = defaultdict(list)
            for (g,_,frame),row in states.items():
                checked[g].append(count_product(row,q_by_cell[frame]))
            for g,row in groups.items():
                target = fsum(r['log2'][law] for r in row)
                assert abs(target-fsum(checked[g]))<1e-9
    return groups,[[list(k),p] for k,p in sorted(membership.items())]


def summary(groups,audit,index):
    boot = base.reference_bootstrap if audit else base.bootstrap
    cohorts = {}
    for label in ('ALL','NOVEL'):
        per = {g:[r for r in rows if label=='ALL' or r['novel']] for g,rows in sorted(groups.items())}
        per = {g:rows for g,rows in per.items() if rows}
        n = len(per)
        table = {}
        for a,b in combinations(LAWS,2):
            differences = [dict(group=g,glyphs=len(rows),gain_bits=fsum(r['log2'][a]-r['log2'][b] for r in rows))
                           for g,rows in per.items()]
            table[a+'-'+b] = boot(differences,1680000+index)
        observed = 1000*fsum(sum(r['actual_repeat'] for r in rows)/len(rows) for rows in per.values())/n
        rates = {}
        for k in LAWS:
            p = 1000*fsum(fsum(r['repeat'][k] for r in rows)/len(rows) for rows in per.values())/n
            rates[k] = dict(expected=p,passes=abs(p-observed)<=5)
        cohorts[label] = dict(contrasts=table,observed_repeat=observed,rates=rates)
    return cohorts


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(80,15)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for name in edits.VIEWS:
        words,ledger,coverage = prior.prior.previous.project(entries[name],budget)
        queries,rejected,tables,stocks,roster = prior.prior.prepare(words,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==prior.EXPECTED[name]
        counts = support(queries)
        views[name] = dict(support=counts,identities=ledger,coverage=coverage,rejected=rejected,stock=roster)
        prepared[name] = queries,tables,stocks
        checkpoint(dict(view=name,support=counts))
    if any(v['support']['cross_line']<limits[0] or v['support']['cross_line_groups']<limits[1] for v in views.values()):
        return dict(outcome='UNASSESSABLE_PAGE_REPERTOIRE_SUPPORT',views=views,source_policy_counts=policy)
    for i,name in enumerate(edits.VIEWS):
        group,membership = score(*prepared[name],audit,budget)
        fields = ('locus','position','group','word_sha256','cell','novel','base_prob','actual_repeat',
                  'prior_counts','previous_base_mass')
        compact = [[*(r[k] for k in fields),[r['log2'][k] for k in LAWS],[r['repeat'][k] for k in LAWS]]
                   for _,rows in sorted(group.items()) for r in rows]
        views[name].update(cohorts=summary(group,audit,i),membership=membership,
                           scored=compact,fields=[*fields,'log2','repeat'],law_order=LAWS)
        checkpoint(dict(view=name,scored=len(compact)))
    def wins(law,rival):
        direct = LAWS.index(law)<LAWS.index(rival)
        key = f'{law}-{rival}' if direct else f'{rival}-{law}'
        sign = 1 if direct else -1
        return all(
            sign*d['cohorts']['ALL']['contrasts'][key]['summary']['mean']>.02 and
            sign*d['cohorts']['ALL']['contrasts'][key]['summary']['low' if direct else 'high']>1e-10
            for d in views.values())
    winners = [law for law in LAWS if all(wins(law,r) for r in LAWS if r!=law)]
    assert len(winners)<=1
    rates = {law:all(v['cohorts']['ALL']['rates'][law]['passes'] for v in views.values()) for law in LAWS}
    return dict(outcome=(winners[0]+'_WINS' if winners else 'UNRESOLVED_PAGE_REPERTOIRE'),
                rates=rates,views=views,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,working_set())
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
        return finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    q = {'a':Fraction(2,5),'b':Fraction(3,5)}
    def law(words):
        seen = Counter()
        factors = []
        for i,w in enumerate(words):
            factors.append((ALPHA*q[w]+seen[w])/(ALPHA+i))
            seen[w] += 1
        return prod(factors)
    paths = list(product(q,repeat=2))
    assert sum(law(a+b) for a,b in product(paths,repeat=2))==1
    assert all(sum(law(a+b) for a in paths)==law(b) for b in paths)
    assert abs(count_product('aabb',q)-log2(law('aabb')))<1e-12
    assert law('aabb')==law('abab')
    prior.qualify()


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in prior.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['scored']) for v in r['views'].values())==17676
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['full finite normalization','equal one-line marginals','independent count-product evidence',
                'held-out Q and repeat prediction','17,676 full-size rows','gzip and complete retention']))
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
    source = prior.prior.owned_source
    split,folds = base.load(source.SPLIT),base.load(source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
