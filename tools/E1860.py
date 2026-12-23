"""Recover an injected missing space on matched known historical examples."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from math import exp2,fsum,log,log1p,log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1859 as fusion, E1602 as historical

base,page,encode = fusion.base,fusion.page,fusion.encode
SOURCE = historical.SOURCES
OUT = 'results/E1860'
REG = 'data/metadata/E1860_registration.json'
PROTOCOL = 'experiments/E1860_KNOWN_MISSING_SPACE_RECOVERY_PROTOCOL.md'
CODE = 'tools/E1860.py'
FORMS = ('facs','dipl')
MODELS = ('FUSE','SEQUENCE')


def candidates(rows,known,widths,form,budget):
    pools = [defaultdict(list),defaultdict(list)]
    types = [set(),set()]
    counts = Counter()
    for i,r in enumerate(rows):
        if i%200==0:
            budget()
        words = r['forms'][form]
        p,run = r['page'],r['run']
        for j,w in enumerate(words):
            if len(w) in widths and w not in known and any(w[:k] in known and w[k:] in known for k in range(1,len(w))):
                pools[1][p,len(w)].append((w,None,run,j))
                types[1].add(w)
                counts['negative'] += 1
        for j,(a,b) in enumerate(zip(words,words[1:])):
            w = a+b
            if len(w) in widths and a in known and b in known and w not in known:
                pools[0][p,len(w)].append((w,len(a),run,j))
                types[0].add(w)
                counts['positive'] += 1
    conflict = types[0]&types[1]
    counts['conflicting_types'] = len(conflict)
    matched = []
    for key in sorted(pools[0].keys()&pools[1].keys()):
        def take(arm):
            seq = sorted(pools[arm][key],key=lambda q:(sha256(encode([form,arm,key,q[2],q[3]])).hexdigest(),q[2],q[3]))
            seen = set(conflict)
            out = []
            for q in seq:
                if q[0] not in seen:
                    seen.add(q[0])
                    out.append(q)
            return out
        left,right = take(0),take(1)
        for a,b in zip(left,right):
            assert a[0]!=b[0] and a[1] is not None and b[1] is None
            matched.append((key[0],a,b))
    counts['pairs'] = len(matched)
    return matched,dict(counts)


def table(rows,law):
    count = defaultdict(Counter)
    for r in rows:
        words = [law.shared.convert(w) for w in r['words']]
        for a,b in zip(words,words[1:]):
            count[a+b][len(a)] += 1
    return count


def components(word,law,counts):
    w = law.shared.convert(word)
    stock = law.fusion.words
    independent = Counter({i:stock[w[:i]]*stock[w[i:]] for i in range(1,len(w))
                           if stock[w[:i]] and stock[w[i:]]})
    adjacent = counts.get(w,Counter())
    assert set(adjacent)<=set(independent)
    return w,independent,adjacent


def scores(word,law,cuts,audit):
    w,independent,adjacent = components(word,law,cuts)
    z = len(w)
    if audit:
        values = (float(law.shared.rational(z,i,w[max(0,i-2):i],fusion.spelling.UNKNOWN,s))
                  for i,s in enumerate(w))
    else:
        values = (law.shared.distribution(z,i,w[max(0,i-2):i],fusion.spelling.UNKNOWN)[0][s]
                  for i,s in enumerate(w))
    b = fsum(log2(q) for q in values)
    a = F(independent.total(),law.fusion.convolution[2][z])
    c = F(adjacent.total(),law.fusion.sequence_total[2,z])
    ratios = [log_mixture_ratio(p,b) for p in (a,c)]
    return ratios,(independent,adjacent)


def log_mixture_ratio(component,base_bits):
    if component==0:
        return -1.
    d = log2(component.numerator)-log2(component.denominator)-base_bits
    return max(0.,d)+log1p(exp2(-abs(d)))/log(2.)-1.


def log_assignment(log_odds):
    return -max(0.,-log_odds)-log1p(exp2(-abs(log_odds)))/log(2.)


def cut_prediction(counts,true):
    if not counts:
        return None,None,False
    maximum = max(counts.values())
    candidates = [k for k,v in counts.items() if v==maximum]
    if len(candidates)!=1:
        return None,None,False
    cut = candidates[0]
    p = F(maximum,counts.total())
    return cut,str(p),p>=F(4,5) and cut==true


def compare(pairs,law,cuts,audit,budget):
    groups = defaultdict(list)
    cache = {}
    for j,(p,a,b) in enumerate(pairs):
        if j%100==0:
            budget()
        for w in (a[0],b[0]):
            if w not in cache:
                cache[w] = scores(w,law,cuts,audit)
        left,right = cache[a[0]],cache[b[0]]
        odds = [x-y for x,y in zip(left[0],right[0],strict=True)]
        log_probs = [log_assignment(q) for q in odds]
        guesses = [cut_prediction(z,a[1]) for z in left[1]]
        groups[p].append(dict(odds=odds,log_probs=log_probs,cut=guesses,true=a[1]))
    return groups


def summarize(groups,seed,audit):
    n = len(groups)
    pairs = sum(map(len,groups.values()))
    support = n>=25 and pairs>=200
    out = dict(pages=n,pairs=pairs,support=support,status='UNASSESSABLE',detectors={})
    if n<2:
        return out
    for i,name in enumerate(MODELS):
        j = 1-i
        per_page = {g:dict(
            blind=fsum(1+r['log_probs'][i] for r in z)/len(z),
            other=fsum(r['log_probs'][i]-r['log_probs'][j] for r in z)/len(z),
            accuracy=fsum(1 if r['odds'][i]>1e-12 else 0 if r['odds'][i]<-1e-12 else .5
                          for r in z)/len(z),
            unique=sum(r['cut'][i][0] is not None for r in z),
            accepted=sum(r['cut'][i][1] is not None and F(r['cut'][i][1])>=F(4,5) for r in z),
            correct=sum(r['cut'][i][2] for r in z)) for g,z in groups.items()}
        results = {}
        for s,k in enumerate(('blind','other')):
            q,_ = fusion.effects.effect({g:r[k] for g,r in per_page.items()},seed+2*i+s,audit)
            q['passes'] = min(q['mean'],*q['deletion'])>.025 and q['range'][0]>0
            results[k] = q
        accuracy = fsum(r['accuracy'] for r in per_page.values())/n
        coverage = {k:sum(r[k] for r in per_page.values()) for k in ('unique','accepted','correct')}
        enough = coverage['accepted']>=100 and 10*coverage['correct']>=9*coverage['accepted']
        passes = support and accuracy>.55 and all(z['passes'] for z in results.values())
        out['detectors'][name] = dict(results=results,accuracy=accuracy,cut=coverage,inverse=enough,
                                     passes=passes,ledger=per_page)
    out['status'] = next((m for m,z in out['detectors'].items() if z['passes']),'OPEN' if support else 'UNASSESSABLE')
    return out


def evaluate(aligned,runs,audit,budget,checkpoint,owned):
    rows,policy = historical.historical.paired_runs(BytesIO(aligned),BytesIO(runs),audit,budget,not owned)
    views = {}
    for i,form in enumerate(FORMS):
        groups,coverage = {},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [dict(locus=r['run'],words=r['forms'][form]) for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held]
            assert not ({r['page'] for r in rows if r['fold']!=held}&{r['page'] for r in test})
            known = {w for r in train for w in r['words']}
            model = fusion.Law([dict(word=w,role=0,locus=r['locus'],i=j) for r in train
                                for j,w in enumerate(r['words'])],audit)
            cut_table = table(train,model)
            widths = {n for k,n in model.fusion.sequence_total if k==2 and model.fusion.convolution[2][n]}
            pairs,details = candidates(test,known,widths,form,budget)
            additions = compare(pairs,model,cut_table,audit,budget)
            assert not groups.keys()&additions.keys()
            groups.update(additions)
            coverage[str(held)] = details
            checkpoint(dict(form=form,fold=held,groups=len(additions),**details))
        views[form] = summarize(groups,1860000+4*i,audit)|dict(coverage=coverage)
    statuses = {z['status'] for z in views.values()}
    outcome = 'KNOWN_SPACE_RECOVERY_'+(next(iter(statuses)) if len(statuses)==1 else
               'UNASSESSABLE' if 'UNASSESSABLE' in statuses else 'OPEN')
    joint = [m for m in MODELS if all(z['detectors'].get(m,{}).get('inverse',False) for z in views.values())]
    return dict(outcome=outcome,decision=dict(status=outcome,qualified_inverse=joint),
                views=views,source_policy_counts=policy['statuses'])


def qualify():
    assert log_assignment(0.)==-1.
    assert log_assignment(-1000.)==-1000.
    assert abs(exp2(log_assignment(3.))+exp2(log_assignment(-3.))-1.)<1e-14
    assert abs(log_mixture_ratio(F(1,4),-3.)-log2(1.5))<1e-14
    assert cut_prediction(Counter(),2)==(None,None,False)
    assert cut_prediction(Counter({2:3,3:3}),2)==(None,None,False)
    assert cut_prediction(Counter({2:9,3:1}),2)==(2,'9/10',True)
    assert cut_prediction(Counter({2:9,3:1}),3)==(2,'9/10',False)
    for audit in (False,True):
        for model in (0,1):
            q = [2.,0.] if model==0 else [0.,2.]
            row = dict(odds=q,log_probs=list(map(log_assignment,q)),cut=[(2,'1',True)]*2,true=2)
            groups = {str(i):[row]*9 for i in range(25)}
            z = summarize(groups,1860000,audit)
            assert z['status']==MODELS[model] and z['detectors'][MODELS[model]]['inverse']


def fixture():
    records,runs = [],[]
    def add(p,line,words):
        ids = []
        for f in words:
            n = len(records)
            d = f+'v' if len(f)==2 else f[:2]+'v'+f[2:]+'v'
            rid = f'r{n}'
            records.append(dict(record_id=rid,byte_start=n,page_event_path=p,line_event_path=line,
                status='accepted',facs=f,dipl=d,**{'class':'marked_changed'},
                outside_chunks=['',''],spans=[dict(facs=dict(text=f),dipl=dict(text=d))]))
            ids.append(rid)
        runs.append(dict(run_id=f'run{len(runs)}',record_ids=ids,page_event_path=p,line_event_path=line))
    stock = [chr(97+i)*2 for i in range(16)]
    for i in range(123):
        p = f'ownedpage{i}'
        fold = historical.historical.historical.fold(p)
        for j in range(83):
            a,b = stock[j%16],stock[(j//16)%5]
            c,d = stock[(j%12)+1],stock[fold+7]
            # A four-letter single word is specific to one fold. The expanded
            # form uses the same known components but a visibly marked cut.
            positive = (a,b)
            negative = c+d
            add(p,f'l{j}',[stock[(j+3)%16],*positive,stock[(j+5)%16],negative,stock[(j+7)%16]])
    return tuple(b''.join(map(encode,z)) for z in (records,runs))



def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,historical.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,h in sources.items():
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='HISTORICAL_E013_DERIVED')))
                journal.flush()
                consumed.append(path)
                inputs.append(historical.read(path,h))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        sources = {}
        for i,z in enumerate(fixture()):
            p = out+f'/invented_{i}.jsonl.gz'
            with gzip.open(ROOT/p,'xb') as stream:
                stream.write(z)
            sources[p] = base.sha(p)
        for audit in (False,True):
            receipt = run_once(sources,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert r['source_policy_counts']['accepted']>=59158
        assert all(z['pairs']>100 and len(z['detectors'])==2 for z in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['true cut and ambiguity checks','two-direction known score controls','held source and matched support',
                'both complete invented phases']))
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
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()
