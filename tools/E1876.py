"""Assess held recorded cut assignments at matched literal widths."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import exp, fsum, log, log1p
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1875 as joins

base,page,edits,aligned,encode = joins.base,joins.page,joins.edits,joins.aligned,joins.encode
spelling,effects = joins.spelling,joins.effects
SOURCE = joins.SOURCE
OUT = 'results/E1876'
REG = 'data/metadata/E1876_registration.json'
PROTOCOL = 'experiments/E1876_RECORDED_CUT_ASSOCIATION_PROTOCOL.md'
CODE = 'tools/E1876.py'
LAWS = ('CHANCE','MARG','FULL','H','H_AUG')
CONTRASTS = ((4,1),(4,0),(2,1),(2,0),(3,0),(1,0),(4,2))
LN2 = log(2)
fixture = joins.fixture


def opportunities(lines,budget):
    strata = defaultdict(lambda:[[],[]])
    for locus,r in sorted(lines.items()):
        budget()
        group,page = r['group'],r['page']
        words = r['tokens']
        for i,w in enumerate(words[1:],1):
            if i+1<len(words):
                z = words[i+1]
                if min(len(w),len(z))>=2:
                    key = group,page,(len(w),len(z))
                    strata[key][1].append(((locus,i,len(w)),(w[-1],z[0])))
            for j in range(2,len(w)-1):
                key = group,page,(j,len(w)-j)
                strata[key][0].append(((locus,i,j),(w[j-1],w[j])))
    return strata


def match(strata):
    by_group = defaultdict(lambda:defaultdict(list))
    stats = Counter()
    digest = sha256()
    for (g,p,widths),arms in sorted(strata.items()):
        ranked = [sorted(z,key=lambda row:(sha256(encode(row[0])).digest(),row[0])) for z in arms]
        n = min(map(len,ranked))
        stats['inner_unused'] += len(arms[0])-n
        stats['gap_unused'] += len(arms[1])-n
        stats['matched'] += n
        for (a,x),(b,y) in zip(*ranked):
            by_group[g][p].append((x,y))
            digest.update(encode([g,p,widths,a,b]))
    return by_group,dict(stats),digest.hexdigest()


def cell_ratios(counts,n,audit):
    tables = []
    for c in counts:
        total = c.total()+.5*n*n
        p = {(a,b):(c[a,b]+.5)/total for a in range(n) for b in range(n)}
        if audit:
            left = [fsum(p[a,b] for b in range(n)) for a in range(n)]
            right = [fsum(p[a,b] for a in range(n)) for b in range(n)]
        else:
            lc,rc = Counter(),Counter()
            for (a,b),v in c.items():
                lc[a] += v
                rc[b] += v
            left = [(lc[a]+.5*n)/total for a in range(n)]
            right = [(rc[b]+.5*n)/total for b in range(n)]
        tables.append((p,left,right,joins.association(c,n)))
    inner,gap = tables
    ratios = {}
    for a,b in inner[0]:
        p,q = inner[3][a,b],gap[3][a,b]
        if audit:
            marg = log((gap[1][a]*gap[2][b])/(inner[1][a]*inner[2][b]))
            h = log(q*(1-p)/(p*(1-q)))
            full = log(gap[0][a,b]/inner[0][a,b])
        else:
            marg = log(gap[1][a])-log(inner[1][a])+log(gap[2][b])-log(inner[2][b])
            h = log(q)-log1p(-q)-log(p)+log1p(-p)
            full = log(gap[0][a,b])-log(inner[0][a,b])
        ratios[a,b] = 0.,marg,full,h,marg+h
    return ratios


def log_score(d,audit):
    if audit:
        return (d-log1p(exp(d)) if d<0 else -log1p(exp(-d)))/LN2
    return (-max(-d,0)-log1p(exp(-abs(d))))/LN2


def evaluate_view(lines,audit,budget,checkpoint,view,seed):
    rows = spelling.project(lines,audit,budget)
    strata = opportunities(lines,budget)
    matched,coverage,identity = match(strata)
    fold_for_group = {r['group']:r['fold'] for r in rows}
    ledger,training = {},{}
    for held in sorted(set(fold_for_group.values())):
        budget()
        train = [r for r in rows if r['fold']!=held]
        query = [g for g in sorted(matched) if fold_for_group[g]==held]
        assert not ({r['group'] for r in train}&set(query))
        symbols = sorted({c for r in train for c in r['word']})
        indices = {s:i for i,s in enumerate(symbols)}
        unknown = len(symbols)
        def convert(w):
            return tuple(indices.get(s,unknown) for s in w)
        counts = joins.paired_counts(train,convert)
        n = counts[0].total()
        ratios = cell_ratios(counts,unknown+1,audit)
        for g in query:
            pages = matched[g]
            per_page = []
            for p,pairs in sorted(pages.items()):
                values = [[],[],[]]
                for a,b in pairs:
                    diffs = [y-x for x,y in zip(ratios[convert(a)],ratios[convert(b)],strict=True)]
                    for out,z in zip(values,([log_score(d,audit) for d in diffs],
                                              [1. if d>1e-12 else 0. if d< -1e-12 else .5 for d in diffs],
                                              [abs(d)<=1e-12 for d in diffs]),strict=True):
                        out.append(z)
                per_page.append([[fsum(z)/len(z) for z in zip(*out,strict=True)] for out in values])
            columns = [[fsum(z)/len(z) for z in zip(*(p[i] for p in per_page),strict=True)] for i in range(3)]
            ledger[g] = dict(fold=held,pages=len(pages),pairs=sum(map(len,pages.values())),
                             log_scores=columns[0],accuracy=columns[1],ties=columns[2])
        training[str(held)] = dict(opportunities=n,alphabet=unknown+1,groups=len(query))
        checkpoint(dict(view=view,fold=held,groups=len(query),map_pairs=n))
    stats = {}
    if len(ledger)>=2:
        for i,(a,b) in enumerate(CONTRASTS):
            z,_ = effects.effect({g:t['log_scores'][a]-t['log_scores'][b] for g,t in ledger.items()},seed+i,audit)
            stats[LAWS[a]+'_'+LAWS[b]] = z|dict(passes=min(z['mean'],*z['deletion'])>.025 and z['range'][0]>0)
    support = len(ledger)>=20 and coverage['matched']>=200 and all(x['opportunities']>=500 for x in training.values())
    accuracy = {m:fsum(z['accuracy'][i] for z in ledger.values())/len(ledger) for i,m in enumerate(LAWS)} if ledger else {}
    ties = {m:fsum(z['ties'][i] for z in ledger.values())/len(ledger) for i,m in enumerate(LAWS)} if ledger else {}
    return dict(coverage=coverage,match_identity=identity,groups=len(ledger),contrasts=stats,
                support=support,training=training,accuracy=accuracy,ties=ties,ledger=ledger)


def decide(views):
    if not all(x['support'] for x in views.values()):
        return 'UNASSESSABLE'
    z = [x['contrasts'] for x in views.values()]
    if all(r['H_AUG_MARG']['passes'] and r['H_AUG_CHANCE']['passes'] for r in z):
        return 'H_AUG'
    if all(r['FULL_MARG']['passes'] and r['FULL_CHANCE']['passes'] for r in z):
        return 'FULL_ONLY'
    if all(all(max(abs(r[k]['mean']),*map(abs,r[k]['range']),*map(abs,r[k]['deletion']))<=.025
               for k in ('H_AUG_MARG','FULL_MARG')) for r in z):
        return 'SMALL'
    return 'OPEN'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {v:evaluate_view(z,audit,budget,checkpoint,v,1876000+100*i) for i,(v,z) in enumerate(data.items())}
    state = decide(views)
    return dict(outcome='RECORDED_CUT_'+state,decision=dict(status=state),views=views,source_policy_counts=policy)


def qualify():
    a = Counter({(0,0):8,(1,1):8})
    b = Counter({(0,1):8,(1,0):8})
    for audit in (False,True):
        r = cell_ratios((a,b),2,audit)
        assert abs(r[0,1][1])<1e-12 and r[0,1][3]>0>r[0,0][3]
        assert r[0,1][4]>r[0,0][4]
        s = cell_ratios((Counter({(0,0):10}),Counter({(1,1):10})),2,audit)
        assert s[1,1][1]>s[0,0][1]
        for d in (-1000.,-2.,0.,1.,1000.):
            assert abs(2**log_score(d,audit)+2**log_score(-d,audit)-1)<1e-12
    lines = {'a':dict(group='g',page='p',tokens=('head','ab','cd')),
             'b':dict(group='g',page='p',tokens=('head','aabb','abcd'))}
    z,counts,_ = match(opportunities(lines,lambda:None))
    assert counts==dict(inner_unused=1,gap_unused=1,matched=1)
    assert z['g']['p'][0][1]==('b','c')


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
        assert len(encode(result)) <= 16*1024**2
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
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert p['support'] and p['coverage']['matched']>=200
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact paired width and class identities','normalized held assignments and synthetic associations','nested fold source isolation','both full-size invented phases']))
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
