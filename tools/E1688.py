"""Fit external vocabulary coverage inside the fresh branch of page memory."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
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
from tools import E1684 as spelling, E1685 as setup

page,base,edits,encode,prior = setup.page,setup.base,setup.edits,setup.encode,setup.prior
SOURCE = setup.SOURCE
OUT = 'results/E1688'
REG = 'data/metadata/E1688_registration.json'
PROTOCOL = 'experiments/E1688_FRESH_COVERAGE_STAGES_PROTOCOL.md'
CODE = 'tools/E1688.py'
LAWS = ('RAW','SHARED','STAGE')
COHORTS = ('ALL','FIRST','LATER')
R = page.PRIOR


def inner_events(rows,identities,outer,audit,budget):
    training = [r for r in rows if r['fold']!=outer]
    offsets = {r['locus']:r['conversion_identity']['source_line_start'] for r in identities}
    order = sorted(training,key=lambda r:(r['page'],offsets[r['locus']],r['locus'],r['position']))
    folds = sorted({r['fold'] for r in training})
    menus = {}
    if audit:
        for f in folds:
            bins = defaultdict(set)
            for r in training:
                if r['fold']!=f:
                    w = r['word']
                    bins[prior.model.shape(w)].add(w)
            menus[f] = bins
    else:
        incidence = defaultdict(set)
        for r in training:
            incidence[r['word']].add(r['fold'])
        for f in folds:
            bins = defaultdict(set)
            for w,found in incidence.items():
                if found!={f}:
                    bins[prior.model.shape(w)].add(w)
            menus[f] = bins
    histories = defaultdict(lambda:[0,0])
    events,receipt = [],[]
    for r in order:
        budget()
        w,f,role = r['word'],r['fold'],r['role']
        shape = prior.model.shape(w)
        stock = menus[f].get(shape,())
        if len(stock)<2:
            continue
        key = f,r['page'],shape
        n,h = histories[key]
        y = w not in stock
        events.append((role,shape,int(n>0),(y,n,h)))
        receipt.append([f,r['locus'],r['position'],edits.word_hash(w),len(stock),y,n,h])
        histories[key] = [n+1,h+int(y)]
    digest = sha256(encode(receipt)).hexdigest()
    return events,dict(outer=outer,inner_folds=folds,digest=digest,
                       first=sum(s==0 for _,_,s,_ in events),later=sum(s==1 for _,_,s,_ in events))


def estimate(events,center,mass,audit):
    if not events:
        return center
    left,right = 0.,1.
    for _ in range(48):
        theta = (left+right)/2
        terms = [mass*center/theta,-mass*(1-center)/(1-theta)]
        for (y,n,h),count in events.items():
            if audit:
                predicted = (R*theta+h)/(R+n)
                part = (R/(R+n)) / (predicted if y else predicted-1)
            else:
                part = 1/(theta+h/R) if y else -1/(1-theta+(n-h)/R)
            terms.append(count*part)
        if fsum(terms)>0:
            left = theta
        else:
            right = theta
    value = (left+right)/2
    assert 0<value<1
    return value


def fitted(events,audit):
    shared,staged = defaultdict(Counter),defaultdict(Counter)
    for role,shape,stage,event in events:
        for k in ((),(role,shape[0]),(role,*shape)):
            shared[k][event] += 1
            staged[(stage,*k)][event] += 1
    common = {():estimate(shared[()],.5,2,audit)}
    separate = {}
    for k,counts in sorted(shared.items(),key=lambda item:(len(item[0]),item[0])):
        if k:
            parent = k[:2] if len(k)==4 else ()
            common[k] = estimate(counts,common[parent],8,audit)
    for k,counts in sorted(staged.items(),key=lambda item:(len(item[0]),item[0])):
        if len(k)==1:
            center = common[()]
        else:
            parent = k[:3] if len(k)==5 else k[:1]
            center = separate[parent]
        separate[k] = estimate(counts,center,8,audit)
    return common,separate


def lookups(fit,role,shape,stage):
    common,separate = fit
    role_length = role,shape[0]
    exact = role,*shape
    shared = common.get(exact,common.get(role_length,common[()]))
    split = separate.get((stage,*exact),separate.get((stage,*role_length),separate.get((stage,),common[()])))
    return shared,split


def mixed(q_word,q_novel,theta,y,n,copy):
    mass = q_novel if y else 1-q_novel
    fresh = theta if y else 1-theta
    return (R*(fresh*q_word/mass)+copy)/(R+n)


def score(queries,slots,audit,index,budget):
    histories = defaultdict(Counter)
    groups = defaultdict(list)
    ledger = []
    for w,r,key in queries:
        budget()
        q,gates = slots[r['role'],key]
        history = histories[page.history_key(r,key)]
        n,copy = history.total(),history[w]
        y = r['novel']
        p,qn = float(q.probability(w)),1-q.known
        theta = (qn,*gates[int(n>0)])
        values = [log2(mixed(p,qn,t,y,n,copy)) for t in theta]
        groups[r['group']].append((n>0,y,theta,values))
        ledger.append([r['locus'],r['position'],r['group'],r['word_sha256'],r['role'],list(key),y,n,copy,values])
        history[w] += 1
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for j,c in enumerate(COHORTS):
        result = {}
        for i,k in combinations(range(3),2):
            rows = []
            for g,data in sorted(groups.items()):
                gains = [r[i]-r[k] for later,_,_,r in data if c=='ALL' or later==(c=='LATER')]
                if gains:
                    rows.append(dict(group=g,glyphs=len(gains),gain_bits=fsum(gains)))
            b = boot(rows,1688000+3*index+j)
            b['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in rows)
            result[LAWS[i]+'-'+LAWS[k]] = b
        contrasts[c] = result
    seed_rows = {}
    for g,data in sorted(groups.items()):
        first = [(y,t) for later,y,t,_ in data if not later]
        if first:
            n = len(first)
            seed_rows[g] = [n,sum(y for y,_ in first),*[fsum(p)/n for p in zip(*(t for _,t in first),strict=True)]]
    observed = 1000*fsum(x[1]/x[0] for x in seed_rows.values())/len(seed_rows)
    expected = {law:1000*fsum(x[i+2] for x in seed_rows.values())/len(seed_rows) for i,law in enumerate(LAWS)}
    return dict(contrasts=contrasts,scored=ledger,
        seed=dict(observed=observed,expected=expected,passes={k:abs(v-observed)<=5 for k,v in expected.items()},groups=seed_rows),
        slot_gates=[[role,list(key),1-q.known,g] for (role,key),(q,g) in sorted(slots.items())])


def generate(frame,slots,law,rng,budget):
    histories = defaultdict(list)
    output = []
    for i,(role,key,folio) in enumerate(frame):
        if i%1024==0:
            budget()
        q,gates = slots[role,key]
        history = histories[folio,key[1:]]
        n = len(history)
        if n and rng.randrange(R+n)>=R:
            w = rng.choice(history)
        elif law==0:
            w = q.draw(rng)
        else:
            known = rng.random()>=gates[int(n>0)][law-1]
            w = q.conditional_draw(known,rng,budget)
        history.append(w)
        output.append(w)
    return output


def panel(queries,slots,stocks,index,budget,checkpoint):
    layout,opportunities = page.generation.plan(queries)
    actual = [w for w,_,_ in queries]
    frame = [(r['role'],key,r['page']) for _,r,key in queries]
    shape_frame = [(role,key) for role,key,_ in frame]
    stock = {k:((),s.words) for k,s in stocks.items()}
    counts,observed = page.generation.panel(actual,layout,shape_frame,stock)
    models = {}
    for i,law in enumerate(LAWS):
        rows = []
        for rep in range(page.REPLICATES):
            budget()
            seed = 1688100+10000*index+100*i+rep
            drawn = generate(frame,slots,i,Random(seed),budget)
            details,rates = page.generation.panel(drawn,layout,shape_frame,stock)
            rows.append(dict(seed=seed,hash=sha256(encode(drawn)).hexdigest(),details=details,rates=rates))
            if rep%10==9 or rep==page.REPLICATES-1:
                checkpoint(dict(view=index,law=law,replicates=rep+1,last_hash=rows[-1]['hash']))
        summary = {}
        for j,m in enumerate(page.METRICS):
            vals = [r['rates'][j] for r in rows]
            o,mean = observed[j],fsum(vals)/len(vals)
            low,high = min(vals),max(vals)
            summary[m] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=rows,summary=summary,passes=all(x['passes'] for x in summary.values()))
    return dict(opportunities=opportunities,observed=observed,observed_group_counts=counts,models=models)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        rows,identities,coverage = prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(rows,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==setup.owned_source.EXPECTED[v]
        queries = page.ordered(queries,identities)
        seen,groups = set(),[set(),set()]
        stages = [0,0]
        for _,r,key in queries:
            h = page.history_key(r,key)
            stage = int(h in seen)
            stages[stage] += 1
            groups[stage].add(r['group'])
            seen.add(h)
        inner = {f:inner_events(rows,identities,f,audit,budget) for f in sorted(tables)}
        support = dict(stage_words=stages,stage_groups=list(map(len,groups)),
                       fit_receipts={str(f):receipt for f,(_,receipt) in inner.items()})
        views[v] = dict(support=support,identities=identities,coverage=coverage,rejected=rejected,stocks=roster)
        prepared[v] = queries,tables,stocks,inner
        checkpoint(dict(view=v,support=support))
    for v in views.values():
        s = v['support']
        if min(s['stage_words'])<300 or min(s['stage_groups'])<20 or any(min(r['first'],r['later'])<100 for r in s['fit_receipts'].values()):
            return dict(outcome='UNASSESSABLE_FRESH_COVERAGE',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        queries,tables,stocks,inner = prepared[v]
        fits = {f:fitted(events,audit) for f,(events,_) in inner.items()}
        samplers = {f:page.generation.Sampler(t,audit) for f,t in tables.items()}
        slots = {}
        for _,r,key in queries:
            role,f,shape = r['role'],key[0],key[1:]
            slot = role,key
            if slot not in slots:
                q = spelling.Spelling(role,key,stocks[key],tables[f],samplers[f],audit,budget)
                slots[slot] = q,[lookups(fits[f],role,shape,s) for s in (0,1)]
        receipts = {str(f):[[[list(k),x] for k,x in sorted(model.items())] for model in pair] for f,pair in fits.items()}
        views[v].update(score(queries,slots,audit,i,budget),gates=receipts)
        views[v]['panel'] = panel(queries,slots,stocks,i,budget,checkpoint)
    def beats(label):
        return all(r['mean']<-.02 and r['high']<-1e-10
                   for r in (v['contrasts']['ALL'][label]['summary'] for v in views.values()))
    comparisons = dict(stage_over_shared=beats('SHARED-STAGE'),stage_over_raw=beats('RAW-STAGE'),
                       shared_over_raw=beats('RAW-SHARED'))
    joint = {k:all(v['panel']['models'][k]['passes'] for v in views.values()) for k in LAWS}
    seed = {k:all(v['seed']['passes'][k] for v in views.values()) for k in LAWS}
    return dict(outcome='STAGE_COVERAGE_WINS' if comparisons['stage_over_shared'] else 'UNRESOLVED_FRESH_COVERAGE_STAGES',
                comparisons=comparisons,joint=joint,seed=seed,views=views,source_policy_counts=policy)


def qualify():
    labels = Counter({(True,0,0):7,(False,0,0):3})
    assert abs(estimate(labels,.5,2,False)-2/3)<1e-14
    labels.update({(True,3,2):9,(False,4,1):6})
    assert abs(estimate(labels,.25,8,False)-estimate(labels,.25,8,True))<1e-14
    for theta in (.02,.3,.9):
        values = [mixed(q,.7,theta,i!=0,3,c) for i,(q,c) in enumerate(((.3,2),(.2,0),(.5,1)))]
        assert abs(sum(values)-1)<1e-14 and abs(sum(values[1:])-(7*theta+1)/10)<1e-14
    rows = [dict(word=w,role='BODY',group=f'g{f}',page=f'g{f}r',fold=f,locus=f'{f}.{i}',position=1)
            for f in range(5) for i,w in enumerate(('aabbd','aacbd','aabbd','aaobd'))]
    ids = [dict(locus=r['locus'],conversion_identity={'source_line_start':i+1}) for i,r in enumerate(rows)]
    for audit in (False,True):
        original,receipt = inner_events(rows,ids,0,audit,lambda:None)
        changed = [r | dict(word='aoood') if r['fold']==0 else r for r in rows]
        assert inner_events(changed,ids,0,audit,lambda:None)==(original,receipt)
        assert receipt['first']==4 and receipt['later']==12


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
    setup.layout_metadata()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in setup.owned_source.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['scored']) for v in r['views'].values())==17676
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['independent mixed-likelihood derivative','whole-word normalization','outer fold isolation and history',
                'native layout loader','17,676 full-size rows and 294 assignments','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        setup.layout_metadata()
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
    split,folds = setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
