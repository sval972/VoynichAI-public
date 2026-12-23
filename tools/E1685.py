"""Compare recent and delayed exact reuse within fixed page inventories."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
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
from tools import E1683 as page

base,edits,encode = page.base,page.edits,page.encode
prior,owned_source = page.prior,page.owned_source
SOURCE = page.SOURCE
OUT = 'results/E1685'
REG = 'data/metadata/E1685_registration.json'
PROTOCOL = 'experiments/E1685_RECENT_VS_EXCHANGEABLE_REPERTOIRE_PROTOCOL.md'
CODE = 'tools/E1685.py'
LAWS = ('UNIFORM','NEAR','DELAY')
GRID = tuple(Fraction(x) for x in ('0','1/4','1/2','1','2','4','8'))
METRICS = ('RECENT','DELAYED','RECENT_MINUS_DELAYED','LINE')


def layout_metadata():
    source = prior.owned_source
    return base.load(source.SPLIT),base.load(source.FOLDS)['folds']


def available(history,remaining):
    if len(history)<2:
        return ()
    a,b = history[-1],history[-2]
    return (a,b) if a!=b and remaining[a] and remaining[b] else ()


def cell_events(words,audit):
    history,remaining = [],Counter(words)
    out = []
    for i,w in enumerate(words):
        if audit:
            rest = words[i:]
            a,b = (words[i-1],words[i-2]) if i>=2 else (None,None)
            donors = (a,b) if a!=b and a in rest and b in rest else ()
            out.append((len(rest),rest.count(w),tuple((rest.count(x),x==w) for x in donors)))
        else:
            donors = available(history,remaining)
            out.append((len(words)-i,remaining[w],tuple((remaining[x],x==w) for x in donors)))
        remaining[w] -= 1
        history.append(w)
    return out


def gain(event,index,gamma,audit):
    n,_,donors = event
    if not donors:
        return Fraction(1)
    count,hit = donors[index]
    if audit:
        return (1+gamma*int(hit))/(1+gamma*Fraction(count,n))
    return Fraction((gamma.denominator+gamma.numerator*int(hit))*n,
                    gamma.denominator*n+gamma.numerator*count)


def fit(events,index,audit):
    by_group = defaultdict(list)
    for g,event in events:
        by_group[g].append(event)
    means = []
    for gamma in GRID:
        means.append(fsum(fsum(log2(float(gain(e,index,gamma,audit))) for e in rows)/len(rows)
                          for rows in by_group.values())/len(by_group))
    best = max(means)
    return next(g for g,m in zip(GRID,means,strict=True) if m>=best-1e-12),means


def frame(queries,audit,budget):
    buckets,words = defaultdict(list),[]
    for i,(w,r,key) in enumerate(queries):
        buckets[r['page'],r['role'],key[1:],r['novel']].append(i)
        words.append(w)
    cells,events = [],[]
    triplets,line_pairs = defaultdict(list),defaultdict(list)
    for key,indices in sorted(buckets.items()):
        budget()
        word_list = [words[i] for i in indices]
        records = [queries[i][1] for i in indices]
        group,fold = records[0]['group'],records[0]['fold']
        assert all(r['group']==group and r['fold']==fold for r in records)
        cells.append((key,group,fold,indices,word_list))
        events.extend((group,fold,i,e) for i,e in zip(indices,cell_events(word_list,audit),strict=True))
        if len(set(word_list))<2:
            continue
        triplets[group].extend(zip(indices[2:],indices[1:-1],indices[:-2],strict=True))
        lines = defaultdict(list)
        for i,r in zip(indices,records,strict=True):
            lines[r['locus']].append(i)
        for positions in lines.values():
            line_pairs[group].extend(combinations(positions,2))
    return words,cells,sorted(events,key=lambda item:item[2]),dict(triplets),{g:p for g,p in line_pairs.items() if p}


def scores(events,fits,audit,index):
    groups,all_groups = defaultdict(list),defaultdict(list)
    rows = []
    for g,f,i,event in events:
        n,count,donors = event
        q = Fraction(count,n)
        exact = [q,*[q*gain(event,j,gamma,audit) for j,gamma in enumerate(fits[f])]]
        values = [log2(p.numerator)-log2(p.denominator) for p in exact]
        rows.append([i,g,f,n,count,list(donors),[str(p) for p in exact]])
        all_groups[g].append(values)
        if donors:
            groups[g].append(values)
    boot = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for name,source in [('ACTIVE',groups),('COMPLETE',all_groups)]:
        out = {}
        for i,j in combinations(range(3),2):
            per_group = [dict(group=g,glyphs=len(rows),gain_bits=fsum(r[i]-r[j] for r in rows))
                         for g,rows in sorted(source.items())]
            result = boot(per_group,1685000+index)
            result['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in per_group)
            out[LAWS[i]+'-'+LAWS[j]] = result
        summaries[name] = out
    return summaries,rows


def sample(word_list,index,gamma,rng,audit):
    out = []
    remaining = Counter(word_list)
    terms = sorted(remaining)
    for n in range(len(word_list),0,-1):
        donors = available(out,remaining)
        bonus = donors[index] if donors and gamma else None
        if audit:
            # One ticket per denominator unit of each remaining occurrence.
            weights = [remaining[w]*(gamma.denominator+gamma.numerator*int(w==bonus))
                       for w in terms]
            w = terms[page.generation.ticket(page.generation.cumulative(weights),rng.randrange(sum(weights)),True)]
        else:
            rank = rng.randrange(n*gamma.denominator+gamma.numerator*remaining[bonus])
            for w in terms:
                rank -= remaining[w]*(gamma.denominator+gamma.numerator*int(w==bonus))
                if rank<0:
                    break
            assert rank<0
        remaining[w] -= 1
        out.append(w)
    assert not remaining.total()
    return out


def rates(words,triplets,line_pairs):
    details = {}
    by_metric = defaultdict(list)
    for g in sorted(triplets.keys()|line_pairs.keys()):
        triples,pairs = triplets.get(g,()),line_pairs.get(g,())
        a = sum(words[t]==words[n] for t,n,_ in triples)
        d = sum(words[t]==words[f] for t,_,f in triples)
        line = sum(words[x]==words[y] for x,y in pairs)
        details[g] = [len(triples),a,d,len(pairs),line]
        if triples:
            for k,n in zip(METRICS[:3],(a,d,a-d),strict=True):
                by_metric[k].append(n/len(triples))
        if pairs:
            by_metric['LINE'].append(line/len(pairs))
    return details,[1000*fsum(by_metric[k])/len(by_metric[k]) for k in METRICS]


def panel(words,cells,triplets,line_pairs,fits,audit,index,budget,checkpoint):
    counts,observed = rates(words,triplets,line_pairs)
    models = {}
    for i,law in enumerate(LAWS):
        rows = []
        for rep in range(page.REPLICATES):
            budget()
            seed = 1685100+10000*index+100*i+rep
            rng = Random(seed)
            generated = [None]*len(words)
            for _,_,f,indices,word_list in cells:
                gamma = fits[f][i-1] if i else Fraction()
                sample_words = sample(word_list,max(0,i-1),gamma,rng,audit)
                for t,w in zip(indices,sample_words,strict=True):
                    generated[t] = w
            details,values = rates(generated,triplets,line_pairs)
            rows.append(dict(seed=seed,hash=sha256(encode(generated)).hexdigest(),details=details,rates=values))
            if rep%10==9 or rep==page.REPLICATES-1:
                checkpoint(dict(view=index,law=law,replicates=rep+1,last_hash=rows[-1]['hash']))
        summary = {}
        for j,k in enumerate(METRICS):
            values = [r['rates'][j] for r in rows]
            o,mean = observed[j],fsum(values)/len(values)
            low,high = min(values),max(values)
            summary[k] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=rows,summary=summary,passes=all(x['passes'] for x in summary.values()))
    return dict(observed_group_counts=counts,models=models)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        rows,identities,coverage = prior.previous.project(entries[v],budget)
        queries,rejected,tables,_,roster = prior.prepare(rows,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==owned_source.EXPECTED[v]
        queries = page.ordered(queries,identities)
        words,cells,events,triplets,line_pairs = frame(queries,audit,budget)
        active = [(g,f,e) for g,f,_,e in events if e[2]]
        training = {f:[(g,e) for g,k,e in active if k!=f] for f in sorted(tables)}
        support = dict(words=len(words),active=len(active),active_groups=len({g for g,_,_ in active}),
                       trips=sum(map(len,triplets.values())),trip_groups=sum(bool(v) for v in triplets.values()),
                       line_pairs=sum(map(len,line_pairs.values())),line_groups=len(line_pairs),
                       training={str(f):[len(r),len({g for g,_ in r})] for f,r in training.items()})
        views[v] = dict(support=support,identities=identities,coverage=coverage,rejected=rejected,stocks=roster,
                        cells=[[list(k),g,f,indices,[edits.word_hash(w) for w in ws]] for k,g,f,indices,ws in cells])
        prepared[v] = words,cells,events,triplets,line_pairs,training
        checkpoint(dict(view=v,support=support))
    for v in views.values():
        s = v['support']
        if s['active']<120 or s['active_groups']<20 or any(a<50 or g<12 for a,g in s['training'].values()):
            return dict(outcome='UNASSESSABLE_REPERTOIRE_ORDER',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        words,cells,events,triplets,line_pairs,training = prepared[v]
        estimates = {f:[fit(rows,j,audit) for j in range(2)] for f,rows in training.items()}
        fits = {f:[g for g,_ in pair] for f,pair in estimates.items()}
        contrasts,scored = scores(events,fits,audit,i)
        views[v].update(contrasts=contrasts,scored=scored,fits={str(f):[[str(g),m] for g,m in pair]
                        for f,pair in estimates.items()})
        s = views[v]['support']
        if min(s['trips'],s['line_pairs'])>=100 and min(s['trip_groups'],s['line_groups'])>=15:
            views[v]['panel'] = panel(words,cells,triplets,line_pairs,fits,audit,i,budget,checkpoint)
    def wins(a,b):
        forward = LAWS.index(a)<LAWS.index(b)
        k = a+'-'+b if forward else b+'-'+a
        sign = 1 if forward else -1
        return all(sign*v['contrasts']['ACTIVE'][k]['summary']['mean']>.02 and
                   sign*v['contrasts']['ACTIVE'][k]['summary']['low' if forward else 'high']>1e-10 for v in views.values())
    winners = [a for a in LAWS[1:] if all(wins(a,b) for b in LAWS if a!=b)]
    assert len(winners)<=1
    joint = {law:all('panel' in v and v['panel']['models'][law]['passes'] for v in views.values()) for law in LAWS}
    return dict(outcome=winners[0]+'_WINS_FIXED_REPERTOIRE' if winners else 'UNRESOLVED_REPERTOIRE_ORDER',
                joint=joint,views=views,source_policy_counts=policy)


def qualify():
    bag = 'aabbc'
    assignments = set(permutations(bag))
    for audit in (False,True):
        assert not available(['a','a'],Counter(bag)) and not available(['a','c'],Counter('aab'))
        for j in range(2):
            total = Fraction()
            for order in assignments:
                p = Fraction(1)
                for event in cell_events(order,audit):
                    n,c,_ = event
                    p *= Fraction(c,n)*gain(event,j,Fraction(2),audit)
                total += p
            assert total==1
            a = cell_events(('a','b','b','a'),audit)[2]
            b = cell_events(('b','a','b','a'),audit)[2]
            assert gain(a,0,Fraction(2),audit)>gain(a,1,Fraction(2),audit)
            assert gain(b,0,Fraction(2),audit)<gain(b,1,Fraction(2),audit)
        for seed in range(20):
            expected = sample(bag,0,Fraction(2),Random(seed),False)
            assert sample(bag,0,Fraction(2),Random(seed),True)==expected and Counter(expected)==Counter(bag)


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


def fixture():
    # Preserve the size, roles and folded novelty of the earlier invented frame.
    alphabet = prior.model.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in owned_source.fixture():
        words = list(row['tokens'])
        for i in (2,3,4,5,6):
            length = len(words[i])
            words[i] = 'a'+('o' if i in (2,3,6) else 'b')*(length-2)+'d'
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    layout_metadata()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['scored']) for v in r['views'].values())==17676
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive multiset normalization','opposite deliberate delay and recency','equal ticket sampling',
                'outer fold isolation','native metadata loader','17,676 full-size rows and 294 draws','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        layout_metadata()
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
    split,folds = layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
