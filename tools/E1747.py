"""Test earlier-line reuse that preserves or crosses a word's line role."""
from collections import defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1741 as matched

base,page,edits,aligned,encode = matched.base,matched.page,matched.edits,matched.aligned,matched.encode
SOURCE = matched.SOURCE
OUT = 'results/E1747'
REG = 'data/metadata/E1747_registration.json'
PROTOCOL = 'experiments/E1747_EARLIER_LINE_ROLE_REUSE_PROTOCOL.md'
CODE = 'tools/E1747.py'
MODELS = ('FRESH','SAME','CROSS')
ROLES = ('SECOND','INTERIOR','LAST')
RATE = matched.WEIGHT
METRICS = {'NOVEL':.05,'WIDTH':.5,'PAGE_REPEAT':.03,'ADJ_REPEAT':.01,'ADJ_EDIT':.01}
REPLICATES = 19


def setup(rows):
    pages = defaultdict(dict)
    for r in rows:
        p,l = r['page'],r['locus']
        pages[p].setdefault(l,[]).append(r)
    keys = ('locus','page','group','fold','role','i','source_line_start')
    geometry = []
    for lines in pages.values():
        for rs in lines.values():
            slots = [{k:r[k] for k in keys} for r in rs]
            ranks = {role:sorted(range(len(slots)),key=lambda i:sha256(
                encode([role,matched.donor_identity(slots[i])])).digest()) for role in ROLES}
            geometry.append((slots,ranks))
    assert [matched.donor_identity(r) for rs,_ in geometry for r in rs]==list(map(matched.donor_identity,rows))
    return geometry


def add_line(history,slots,ranks,words,cells,audit):
    for role,order in ranks.items():
        buckets = defaultdict(lambda:[[],[]])
        for j in order:
            buckets[cells[j]][int(slots[j]['role']!=role)].append(words[j])
        for cell,values in buckets.items():
            same,cross = values
            n = min(len(same),len(cross))
            if n:
                chosen = ([same[i] for i in range(n)],[cross[i] for i in range(n)]) if audit else (same[:n],cross[:n])
                a,b = history[role,*cell]
                a.extend(chosen[0])
                b.extend(chosen[1])
                assert len(a)==len(b)


def summarize(groups,seed,audit):
    q = dict(words=sum(map(len,groups.values())),groups=len(groups),contrasts={})
    if not groups:
        return q
    boot = base.reference_bootstrap if audit else base.bootstrap
    for a,b in ((1,2),(2,1),(1,0),(2,0)):
        r = [dict(group=g,glyphs=len(xs),gain_bits=fsum(x[a]-x[b] for x in xs)) for g,xs in sorted(groups.items())]
        t = boot(r,seed)['summary']
        t['negative_groups'] = sum(x['gain_bits'] < -1e-10 for x in r)
        q['contrasts'][MODELS[a]+'-'+MODELS[b]] = t
    return q


def score(rows,geometry,fits,seed,audit,budget):
    observed = iter(rows)
    panels = {k:defaultdict(list) for k in ('COMPARABLE','ACTIVE','HIT','NOVEL')}
    ledger = []
    past = defaultdict(lambda:defaultdict(lambda:[[],[]]))
    for slots,ranks in geometry:
        budget()
        history = past[slots[0]['page']]
        comparable = {k[0] for k,xs in history.items() if xs[0]}
        words,cells = [],[]
        for s in slots:
            r = next(observed)
            assert matched.donor_identity(s)==matched.donor_identity(r)
            role,w,g = r['role'],r['word'],r['group']
            f = fits[r['fold']]
            raw,novel = matched.familiar.probabilities(f,r,audit)
            c = int(bool(r['kind']))
            words.append(w)
            cells.append((c,novel))
            if role not in comparable:
                continue
            a,b = history[role,c,novel]
            n = len(a)
            assert n==len(b)
            p = raw[3]
            hit = [False,False]
            q = [p]*3
            if n:
                mass = matched.cell_mass(f,role,c,novel)
                q[1:] = [(1-RATE)*p+RATE*mass*xs.count(w)/n for xs in (a,b)]
                hit = [w in a,w in b]
            bits = [log2(x) for x in q]
            assert any(hit) or abs(bits[1]-bits[2])<1e-10
            for k,take in zip(panels,(True,bool(n),any(hit),novel),strict=True):
                if take:
                    panels[k][g].append(bits)
            ledger.append(dict(locus=r['locus'],index=r['i'],group=g,role=role,novel=novel,
                               donors=n,hit=hit,bits=bits))
        add_line(history,slots,ranks,words,cells,audit)
    assert next(observed,None) is None
    summary = {k:summarize(v,seed+i,audit) for i,(k,v) in enumerate(panels.items())}
    x,h = summary['COMPARABLE'],summary['HIT']
    return summary,ledger,x['words']>=500 and x['groups']>=20 and h['words']>=150 and h['groups']>=15


def simulate(geometry,fits,mode,seed,audit,budget):
    history = defaultdict(lambda:defaultdict(lambda:[[],[]]))
    partition_rng,route_rng,word_rng = [Random(seed+j) for j in range(3)]
    output = []
    branch,max_attempts = 0,0
    for slots,ranks in geometry:
        budget()
        wset,cells = [],[]
        state = history[slots[0]['page']]
        f = fits[slots[0]['fold']]
        for r in slots:
            role = r['role']
            c = int(partition_rng.random()<f['base'][role]['class_mass'])
            n = partition_rng.random()<f['calibration'][role][c]['unseen']
            u,v = route_rng.random(),route_rng.random()
            candidates = state[role,c,n]
            if mode and candidates[mode-1] and u<RATE:
                xs = candidates[mode-1]
                w = xs[min(len(xs)-1,int(v*len(xs)))]
                branch += 1
            elif n:
                w,attempts = matched.familiar.draw_unseen(f,role,c,1,word_rng)
                max_attempts = max(max_attempts,attempts)
            else:
                cell = f['cells'][role][c]
                w = cell['words'][matched.whole.choose(cell['cdf'][c],word_rng)]
            assert bool(matched.whole.typed(w,audit))==bool(c) and (w not in f['stock'])==n
            wset.append(w)
            cells.append((c,n))
        if mode:
            add_line(state,slots,ranks,wset,cells,audit)
        output.extend(wset)
    return output,dict(copies=branch,max_attempts=max_attempts,sha=sha256(encode(output)).hexdigest())


def measures(layout,words,fits):
    groups = defaultdict(lambda:[0]*7)
    seen = defaultdict(set)
    previous = None
    for r,w in zip(layout,words,strict=True):
        a = groups[r['group']]
        page_words = seen[r['page']]
        a[0] += 1
        a[1] += w not in fits[r['fold']]['stock']
        a[2] += len(w)
        a[3] += w in page_words
        page_words.add(w)
        if previous and previous[0]==r['locus']:
            before = previous[1]
            a[4] += 1
            a[5] += before==w
            a[6] += before!=w and edits.model.adjacent(before,w)
        previous = r['locus'],w
    stats = {}
    for key,(i,j) in zip(METRICS,((1,0),(2,0),(3,0),(5,4),(6,4)),strict=True):
        z = [x[i]/x[j] for x in groups.values() if x[j]]
        stats[key] = fsum(z)/len(z)
    return stats


def generation(rows,geometry,fits,seed,audit,budget,checkpoint):
    layout = [r for slots,_ in geometry for r in slots]
    assert all('word' not in r and 'kind' not in r for r in layout)
    observed = measures(layout,[r['word'] for r in rows],fits)
    sims = {k:[] for k in MODELS}
    for i in range(REPLICATES):
        for j,k in enumerate(MODELS):
            ws,receipt = simulate(geometry,fits,j,seed+100*i,audit,budget)
            sims[k].append(dict(receipt=receipt,metrics=measures(layout,ws,fits)))
        if (i+1)%5==0 or i==REPLICATES-1:
            checkpoint(dict(seed=seed,cohorts=i+1))
    result = {}
    for k,cohorts in sims.items():
        result[k] = {}
        for name,tol in METRICS.items():
            x = [r['metrics'][name] for r in cohorts]
            lo,m,hi = min(x),median(x),max(x)
            y = observed[name]
            result[k][name] = dict(low=lo,median=m,high=hi,passes=lo<=y<=hi and abs(y-m)<=tol)
    return dict(observed=observed,summary=result,simulations=sims)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        geo = setup(rows)
        fits,training = {},{}
        for k in sorted({r['fold'] for r in rows}):
            train = [r for r in rows if r['fold']!=k]
            assert not ({r['group'] for r in train}&{r['group'] for r in rows if r['fold']==k})
            fits[k],training[str(k)] = matched.prior.fit(train,audit,budget)
        scores,ledger,support = score(rows,geo,fits,1747000+100*i,audit,budget)
        checkpoint(dict(view=v,support=support,comparable=len(ledger)))
        g = generation(rows,geo,fits,1747100+10000*i,audit,budget,checkpoint)
        views[v] = dict(support=support,forecasts=scores,ledger=ledger,training=training,generation=g)
    outcome = 'UNASSESSABLE_FORECAST'
    if all(z['support'] for z in views.values()):
        outcome = 'UNRESOLVED_FORECAST'
        for a,b in (('SAME','CROSS'),('CROSS','SAME')):
            z = [r['forecasts']['COMPARABLE']['contrasts'][a+'-'+k] for r in views.values() for k in (b,'FRESH')]
            if all(t['mean']>.02 and t['low']>1e-10 for t in z):
                outcome = a+'_FORECAST_ADVANTAGE'
    joint = [k for k in MODELS if all(t['passes'] for v in views.values() for t in v['generation']['summary'][k].values())]
    return dict(outcome=outcome,decision=dict(role=outcome,joint_generation=joint),views=views,source_policy_counts=policy)


def qualify():
    matched.qualify()
    rows = [dict(page='P',locus='P.0',source_line_start=1,i=i+1,role=role,fold=0,group='G')
            for i,role in enumerate(('SECOND','INTERIOR','INTERIOR','LAST'))]
    slots,ranks = setup(rows)[0]
    words = ['ab','cd','ef','gh']
    cells = [(0,False),(0,False),(1,True),(1,True)]
    states = []
    for audit in (False,True):
        state = defaultdict(lambda:[[],[]])
        add_line(state,slots,ranks,words,cells,audit)
        assert state['SECOND',0,False]==[['ab'],['cd']]
        assert state['LAST',1,True]==[['gh'],['ef']]
        assert not state['LAST',0,False][0]
        states.append(state)
    assert states[0]==states[1]
    assert abs(fsum((1-RATE)*p+RATE*.3*(w=='ab') for w,p in (('ab',.1),('cd',.2)))-.3)<1e-14


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in matched.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] and all(z['generation']['simulations'][k][0]['receipt']['copies']>0
        for k in ('SAME','CROSS')) for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['within-line role matching and unsupported cell refusal','exact mixture mass','geometry-only sequential generation','full invented forecast and cohort replay']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
