"""Test realizable paired spacing layouts and matched spelling-count refits."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import exp, expm1, fsum, log1p, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1692 as bound

base,edits,encode,prior = bound.base,bound.edits,bound.encode,bound.prior
SOURCE = bound.SOURCE
OUT = 'results/E1693'
REG = 'data/metadata/E1693_registration.json'
PROTOCOL = 'experiments/E1693_COHERENT_SPACING_REFIT_PROTOCOL.md'
CODE = 'tools/E1693.py'
POLICIES = ('JOIN','SPLIT')
LAWS = ('FROZEN','REFIT')


def render(line,mode,audit):
    start,end = line['start'],line['end']
    if start==end:
        return list(line['prefix'])
    links = line['links']
    if audit:
        nodes = sorted({x for a,b,_ in links for x in (a,b)})
        if mode=='JOIN':
            nodes = [x for x in nodes if not any(a<x<b for a,b,_ in links)]
        words = {(a,b):w for a,b,w in links}
        tail = [words[a,b] for a,b in zip(nodes,nodes[1:])]
    else:
        by_start = defaultdict(list)
        for a,b,w in links:
            by_start[a].append((b,w))
        choose = max if mode=='JOIN' else min
        tail = []
        p = start
        while p<end:
            p,w = choose(by_start[p])
            tail.append(w)
    return [*line['prefix'],*tail]


def coherent(lines,zl,joined,mode,audit,budget):
    words,receipt = [],[]
    for line in lines:
        budget()
        g,p,f,locus = (line[k] for k in ('group','page','fold','locus'))
        tail = render(line,mode,audit)
        role = joined[locus][0] if line['status'].startswith('PAIRED_') else zl[locus]['role']
        offset = role['source_line_start']
        receipt.append(dict(locus=locus,group=g,page=p,fold=f,status=line['status'],source_offset=offset,
                            words=len(tail),tail_hash=sha256(encode(tail)).hexdigest()))
        for i,w in enumerate(tail,1):
            if bound.eligible(w):
                position = 'FIRST' if i==1 else 'LAST' if i==len(tail) else 'BODY'
                words.append(dict(group=g,page=p,fold=f,locus=locus,offset=offset,position=i,role=position,word=w))
    return words,receipt


def budget_sample(rows,n):
    if len(rows)==n:
        return rows
    def rank(r):
        identity = r['group'],r['locus'],r['position']
        return sha256(encode(identity)).hexdigest(),identity
    return sorted(rows,key=rank)[:n]


def matched(strict,alternate):
    a,b = (defaultdict(list) for _ in range(2))
    for source,d in ((strict,a),(alternate,b)):
        for r in source:
            d[r['group']].append(r)
    kept = {m:[] for m in LAWS}
    receipt = []
    for g in sorted(a.keys()|b.keys()):
        n = min(len(a[g]),len(b[g]))
        trials = []
        for law,rows in zip(LAWS,(a[g],b[g]),strict=True):
            selected = budget_sample(rows,n)
            kept[law].extend(selected)
            identities = sorted((r['locus'],r['position']) for r in selected)
            trials.append(sha256(encode(identities)).hexdigest())
        receipt.append(dict(group=g,strict=len(a[g]),coherent=len(b[g]),matched=n,roster_hashes=trials))
    return kept,receipt


def fit_frames(strict,alternate,folds,budget):
    rows,receipt = matched(strict,alternate)
    tables = {m:{} for m in LAWS}
    stock = defaultdict(set)
    for r in [*strict,*alternate]:
        stock[r['fold']].add(r['word'])
    known = {}
    for f in folds:
        budget()
        known[f] = set.union(set(),*(v for k,v in stock.items() if k!=f))
        for m in LAWS:
            tables[m][f] = prior.model.fit([r for r in rows[m] if r['fold']!=f])
    return tables,known,receipt


def frame(rows,stocks,known,budget):
    ordered = sorted(rows,key=lambda r:(r['group'],r['page'],r['offset'],r['locus'],r['position']))
    cohorts,shapes = defaultdict(list),defaultdict(list)
    seeds,retained,rejected = {},[],[]
    for r in ordered:
        budget()
        w,f,g,p,role = (r[k] for k in ('word','fold','group','page','role'))
        shape = prior.model.shape(w)
        key = f,*shape
        if key not in stocks:
            rejected.append([r['locus'],r['position'],edits.word_hash(w)])
            continue
        y = w not in known[f]
        cell = g,p,key
        row = [r['locus'],r['position'],g,p,role,list(key),edits.word_hash(w),y]
        cohorts[g].append(y)
        shapes[cell].append(role)
        seeds.setdefault(cell,row)
        retained.append(row)
    assert set(shapes)==set(seeds)
    support = dict(words=len(retained),seeds=len(seeds),groups=len(cohorts),novel=sum(r[-1] for r in retained))
    return cohorts,shapes,seeds,retained,rejected,support


def floor_summary(cohorts,shapes,forecasts,all_roles,audit,seed,budget):
    n = {g:len(data) for g,data in cohorts.items()}
    actual = {g:sum(data)/len(data) for g,data in cohorts.items()}
    q = defaultdict(list)
    for (g,_,k),roles in sorted(shapes.items()):
        indices = range(len(bound.ROLES)) if all_roles else sorted({bound.ROLES.index(role) for role in roles})
        q[g].append(min(forecasts[k][i] for i in indices))
    details = []
    for g in sorted(cohorts):
        expected = fsum(q[g])/n[g]
        details.append(dict(group=g,glyphs=1,gain_bits=1000*(expected-actual[g]),floor=1000*expected,
                            observed=1000*actual[g],count=n[g],seeds=len(q[g])))
    boot = base.reference_bootstrap if audit else base.bootstrap
    r = boot(details,seed)
    r['summary']['negative_groups'] = sum(row['gain_bits']<-1e-10 for row in details)
    logs = []
    observed_sum = fsum(actual.values())
    for t in bound.floor.LAMBDA:
        budget()
        log_bound = t*observed_sum+fsum(log1p(x*expm1(-t/n[g])) for g in sorted(q) for x in q[g])
        logs.append([t,min(0,log_bound)])
    chosen,best = min(logs,key=lambda row:row[1])
    s = r['summary']
    violation = s['mean']>5 and s['low']>1e-10 and exp(best)<.01
    status = 'VIOLATION' if violation else 'ESCAPE' if s['high']<=0 else 'UNRESOLVED'
    return r | dict(status=status,tail_bound=exp(best),tail_logs=logs,chosen_lambda=chosen,details=details,
        mean_floor=fsum(x['floor'] for x in details)/len(details),
        mean_observed=fsum(x['observed'] for x in details)/len(details))


def first_score(seeds,forecasts,audit,seed):
    groups = defaultdict(list)
    for (g,_,k),r in sorted(seeds.items()):
        i = bound.ROLES.index(r[4])
        a,b = (forecasts[m][k][i] for m in LAWS)
        y = r[-1]
        gain = log2(b/a) if y else log2((1-b)/(1-a))
        groups[g].append((y,a,b,gain))
    details = []
    for g,rows in sorted(groups.items()):
        n = len(rows)
        details.append(dict(group=g,glyphs=n,gain_bits=fsum(r[-1] for r in rows),
                            observed=1000*sum(r[0] for r in rows)/n,
                            forecasts=[1000*fsum(r[j] for r in rows)/n for j in (1,2)]))
    boot = base.reference_bootstrap if audit else base.bootstrap
    r = boot(details,seed)
    r['summary']['negative_groups'] = sum(d['gain_bits']/d['glyphs']<-1e-10 for d in details)
    actual = fsum(d['observed'] for d in details)/len(details)
    expected = {m:fsum(d['forecasts'][j] for d in details)/len(details) for j,m in enumerate(LAWS)}
    return r | dict(details=details,observed=actual,expected=expected,rate_fit={m:abs(q-actual)<=5 for m,q in expected.items()})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (joined,split_rows),alternate_policy = bound.spacing.gaps.parse(raw,split,folds,budget,owned)
    assert policy==alternate_policy
    zl = entries['ZL_EVA']
    strict,identities,coverage = prior.previous.project(zl,budget)
    queries,rejected,original_tables,stocks,roster = prior.prepare(strict,audit,budget)
    if not owned:
        assert (len(queries),sum(r['novel'] for _,r,_ in queries))==(3047,816)
    line_worlds,pairs = bound.layouts(zl,joined,split_rows,audit,budget)
    if not owned:
        status = Counter(r['status'] for r in pairs)
        assert status['FIXED_TAIL']==738 and status['VARIABLE_TAIL']==473 and status['SPLIT_ONLY']==5
    worlds,prepared = {},{}
    for mode in POLICIES:
        rows,receipt = coherent(line_worlds['PAIRED'],zl,joined,mode,audit,budget)
        tables,known,match = fit_frames(strict,rows,sorted(original_tables),budget)
        same = all(g['matched']==g['strict'] for g in match)
        if same:
            assert tables['FROZEN']==original_tables
        cohorts,shapes,seeds,retained,rejected_query,support = frame(rows,stocks,known,budget)
        worlds[mode] = dict(support=support,layout=receipt,budgets=match,strict_table_exact=same,
            retained=retained,rejected=rejected_query,first_seeds=[r for _,r in sorted(seeds.items())],
            known={str(f):sorted(edits.word_hash(w) for w in words) for f,words in sorted(known.items())})
        prepared[mode] = tables,known,cohorts,shapes,seeds
        checkpoint(dict(policy=mode,support=support,strict_table_exact=same))
    output = dict(worlds=worlds,source_policy_counts=policy,strict_identities=identities,
        strict_cohort=dict(words=len(queries),novel=sum(r['novel'] for _,r,_ in queries),rejected=rejected,coverage=coverage),
        variant_lineage=pairs,strict_active_stocks=roster,role_order=bound.ROLES)
    if any(w['support']['words']<1000 or w['support']['seeds']<300 or w['support']['groups']<20 for w in worlds.values()):
        return output | dict(outcome='UNASSESSABLE_COHERENT_FLOOR')
    for i,mode in enumerate(POLICIES):
        tables,known,cohorts,shapes,seeds = prepared[mode]
        forecasts = {m:bound.seed_forecast(tables[m],stocks,known,audit,budget) for m in LAWS}
        floors = {}
        for m in LAWS:
            floors[m] = dict(actual_roles=floor_summary(cohorts,shapes,forecasts[m],False,audit,1693001+4*i,budget),
                             all_roles=floor_summary(cohorts,shapes,forecasts[m],True,audit,1693002+4*i,budget))
        worlds[mode].update(forecasts={m:[[list(k),q] for k,q in sorted(t.items())] for m,t in forecasts.items()},
                            first=first_score(seeds,forecasts,audit,1693000+4*i),floors=floors)
    win = all(w['first']['summary']['mean']>.02 and w['first']['summary']['low']>1e-10 for w in worlds.values())
    actual = [d['actual_roles']['status'] for w in worlds.values() for d in w['floors'].values()]
    outcome = ('ALL_COHERENT_FLOORS_VIOLATED' if all(s=='VIOLATION' for s in actual) else
               'COHERENT_FLOOR_ESCAPE' if 'ESCAPE' in actual else 'UNRESOLVED_COHERENT_FLOORS')
    return output | dict(outcome=outcome,refit_score_win=win)


def qualify():
    assert len(bound.floor.setup.layout_metadata())==2
    line = dict(prefix=['p'],start=0,end=5,links=[(0,2,'ab'),(0,5,'abcde'),(2,5,'cde')])
    for audit in (False,True):
        assert render(line,'JOIN',audit)==['p','abcde'] and render(line,'SPLIT',audit)==['p','ab','cde']
        boot = floor_summary({'g':[True,False]},{('g','p',(0,5,'a','d')):['FIRST','BODY']},
            {(0,5,'a','d'):[.25,.75,.1]},False,audit,0,lambda:None)
        assert boot['mean_floor']==125 and boot['mean_observed']==500
    base_rows = [dict(group='g',locus='g.1',position=i,word='known') for i in range(4)]
    a,receipt = matched(base_rows,base_rows[1:])
    assert [len(v) for v in a.values()]==[3,3] and receipt[0]['matched']==3
    changed = [r | dict(word='changed') for r in base_rows]
    assert matched(changed,base_rows[1:])[1]==receipt


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,bound.floor.setup.page.working_set())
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
        return bound.floor.setup.page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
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
        for row,split,folds in bound.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(len(w['layout'])==1211 and len(w['floors'])==2 for w in r['worlds'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['independent coherent cut paths','matched counts and identity-only budgets','actual role minima',
                'native metadata loader','1,211 invented paired lines in both worlds','full independent audit']))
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
    split,folds = bound.floor.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
