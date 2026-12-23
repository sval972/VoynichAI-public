"""Bound the fresh-law novelty floor under all recorded optional ZL cuts."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, product
from math import exp, expm1, fsum, log1p
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1676 as spacing, E1687 as floor, E1691 as fixture_source

base,edits,encode,prior = floor.base,floor.edits,floor.encode,floor.prior
SOURCE = floor.SOURCE
OUT = 'results/E1692'
REG = 'data/metadata/E1692_registration.json'
PROTOCOL = 'experiments/E1692_RECORDED_CUT_NOVELTY_ENVELOPE_PROTOCOL.md'
CODE = 'tools/E1692.py'
ROLES = ('BODY','FIRST','LAST')
WORLDS = ('STRICT','PAIRED')


def eligible(word):
    return 5<=len(word)<=12 and not (set(word)-set(prior.model.ALPHABET))


def fixed_line(locus,r,status):
    return dict(locus=locus,page=r['page'],group=r['group'],fold=r['fold'],
                prefix=r['tokens'][1:],start=0,end=0,links=[],status=status)


def layouts(entries,joined,split_rows,audit,budget):
    pairs,_ = spacing.gaps.project(joined,split_rows,audit,budget)
    lookup = {r['locus']:r for r in pairs}
    strict = [fixed_line(l,r,'STRICT') for l,r in sorted(entries.items())]
    paired = []
    for locus in sorted(entries.keys()|lookup.keys()):
        budget()
        original,row = entries.get(locus),lookup.get(locus)
        if row is None or row['status'] not in ('VARIABLE_TAIL','FIXED_TAIL'):
            if original:
                paired.append(fixed_line(locus,original,'UNPAIRED_STRICT'))
            continue
        role,tokens = joined[locus]
        text = ''.join(tokens)
        start,end = row['prefix_length'],len(text)
        fixed = sorted({start,end,*row['fixed']})
        opt = row['optional']
        prefix = []
        if original:
            words = original['tokens']
            bounds = [0,*accumulate(map(len,words))]
            original_role = {k:v for k,v in original['role'].items() if k!='view'}
            cuts = {p for p in bounds if p>=start}
            if (role!=original_role or text!=''.join(words) or
                    not set(fixed)<=cuts<=(set(fixed)|set(opt))):
                paired.append(fixed_line(locus,original,'DISCORDANT_STRICT_FIXED'))
                continue
            prefix = words[1:bounds.index(start)]
        choices = spacing.possible(text,fixed,opt,audit)
        paired.append(dict(locus=locus,page=locus.rsplit('.',1)[0],group=role['folio_group'],fold=role['fold'],
                           prefix=prefix,start=start,end=end,links=[(a,b,text[a:b]) for a,b in choices],
                           status='PAIRED_VARIABLE' if opt else 'PAIRED_FIXED'))
    return dict(STRICT=strict,PAIRED=paired),pairs


def grouped_links(line,audit):
    grouped = defaultdict(list)
    for a,b,w in line['links']:
        node,neighbor = (b,a) if audit else (a,b)
        grouped[node].append((neighbor,w))
    start,end = line['start'],line['end']
    return grouped,(end,start) if audit else (start,end)


def possible_and_mandatory(line,audit):
    prefix = {w for w in line['prefix'] if eligible(w)}
    possible = prefix|{w for _,_,w in line['links'] if eligible(w)}
    graph,(begin,finish) = grouped_links(line,audit)
    states = {begin:(set(),set())}
    for node in sorted(graph,reverse=audit):
        words,shapes = states[node]
        for neighbor,w in graph[node]:
            extra = {w} if eligible(w) else set()
            candidate = words|extra,shapes|{prior.model.shape(x) for x in extra}
            if neighbor in states:
                old_words,old_shapes = states[neighbor]
                candidate = old_words&candidate[0],old_shapes&candidate[1]
            states[neighbor] = candidate
    words,shapes = states[finish]
    required = prefix|words
    required_shapes = {prior.model.shape(x) for x in prefix}|shapes
    assert required<=possible
    return possible,required,required_shapes


def line_frontier(line,stock,admission,audit):
    def terms(w):
        if eligible(w) and prior.model.shape(w) in admission:
            return 1,int(w not in stock)
        return 0,0
    graph,(begin,finish) = grouped_links(line,audit)
    a,b = zip(*(terms(w) for w in line['prefix'])) if line['prefix'] else ((),())
    states = {begin:{sum(a):sum(b)}}
    for node in sorted(graph,reverse=audit):
        for neighbor,w in graph[node]:
            n,novel = terms(w)
            result = states.setdefault(neighbor,{})
            for k,v in states[node].items():
                result[k+n] = max(result.get(k+n,-1),v+novel)
    return states[finish]


def combine(left,right):
    result = {}
    for a,x in left.items():
        for b,y in right.items():
            result[a+b] = max(result.get(a+b,-1),x+y)
    return result


def stock_bounds(sets,strict_rows,tables):
    strict,possible,mandatory = defaultdict(set),defaultdict(set),defaultdict(set)
    for r in strict_rows:
        strict[r['fold']].add(r['word'])
    for line,(p,m,_) in sets:
        f = line['fold']
        possible[f].update(p)
        mandatory[f].update(m)
    upper,lower = {},{w:{} for w in WORLDS}
    for outer in tables:
        a,b,c = (set.union(set(),*(words for f,words in table.items() if f!=outer))
                 for table in (strict,possible,mandatory))
        upper[outer] = a|b
        lower['STRICT'][outer] = a
        lower['PAIRED'][outer] = a|c
        assert lower['PAIRED'][outer]<=upper[outer]
    return upper,lower


def seed_forecast(tables,stocks,upper,audit,budget):
    bins = defaultdict(set)
    for f,words in upper.items():
        for w in words:
            bins[f,*prior.model.shape(w)].add(w)
    results = {}
    for key,stock in sorted(stocks.items()):
        assert stock.words<=bins[key]
        forecasts = []
        for role in ROLES:
            values = []
            for w in sorted(bins[key]):
                budget()
                b = prior.model.baseline(role,w,tables[key[0]],audit)
                p,_ = stock.probabilities(w)
                values.append((1-prior.model.ACTIVE)*b+prior.model.ACTIVE*p['SPLICE'])
            q = 1-floor.setup.owned_source.total(values,audit)
            assert 0<q<1
            forecasts.append(q)
        results[key] = forecasts
    return results


def group_envelope(world,layouts_and_sets,lower,admission,forecasts,audit,budget):
    frontiers = defaultdict(lambda:{0:0})
    seed_keys = defaultdict(set)
    counts = Counter()
    lines = []
    for line,(possible,required,shapes) in layouts_and_sets:
        budget()
        g,p,f = (line[k] for k in ('group','page','fold'))
        keep = admission[f]
        frontier = line_frontier(line,lower[world][f],keep,audit)
        frontiers[g] = combine(frontiers[g],frontier)
        seed_keys[g].update((p,f,*s) for s in shapes&keep)
        counts[line['status']] += 1
        lines.append(dict(locus=line['locus'],page=p,group=g,fold=f,status=line['status'],
            prefix=sha256(encode(line['prefix'])).hexdigest(),links=sha256(encode(line['links'])).hexdigest(),
            possible=sorted(edits.word_hash(w) for w in possible),required=sorted(edits.word_hash(w) for w in required),
            mandatory_shapes=sorted(shapes&keep),frontier=sorted(frontier.items())))
    return frontiers,seed_keys,counts,lines


def summarize(frontiers,keys,forecasts,groups,index,audit,budget):
    rows = []
    for g in groups:
        budget()
        seeds = sorted(keys[g])
        qs = [min(forecasts[k[1:]]) for k in seeds]
        choices = sorted(frontiers[g].items())
        s = fsum(qs)
        delta = min((s-m)/n for n,m in choices)
        rows.append(dict(group=g,glyphs=1,gain_bits=1000*delta,seed_count=len(qs),
            floor_at_largest_count=1000*s/choices[-1][0],
            observed_upper=1000*float(max(Fraction(m,n) for n,m in choices)),
            frontier=choices,seed_keys=seeds,seed_q=qs))
    boot = base.reference_bootstrap if audit else base.bootstrap
    result = boot(rows,1692000+index)
    result['summary']['negative_groups'] = sum(r['gain_bits']<-1e-10 for r in rows)
    logs = []
    for t in floor.LAMBDA:
        budget()
        maxima = [max(t*m/n+fsum(log1p(q*expm1(-t/n)) for q in r['seed_q'])
                      for n,m in r['frontier']) for r in rows]
        logs.append([t,min(0,fsum(maxima))])
    strength,bound = min(logs,key=lambda x:x[1])
    s = result['summary']
    decision = s['mean']>5 and s['low']>1e-10 and exp(bound)<.01
    return result | dict(groups=rows,tail_logs=logs,chosen_lambda=strength,tail_bound=exp(bound),passes=decision)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (joined,split_rows),alternate_policy = spacing.gaps.parse(raw,split,folds,budget,owned)
    assert policy==alternate_policy
    zl = entries['ZL_EVA']
    rows,identities,coverage = prior.previous.project(zl,budget)
    queries,rejected,tables,stocks,roster = prior.prepare(rows,audit,budget)
    if not owned:
        assert (len(queries),sum(r['novel'] for _,r,_ in queries))==(3047,816)
    line_worlds,pairs = layouts(zl,joined,split_rows,audit,budget)
    if not owned:
        status = Counter(r['status'] for r in pairs)
        assert status['FIXED_TAIL']==738 and status['VARIABLE_TAIL']==473 and status['SPLIT_ONLY']==5
    typed = {name:[(line,possible_and_mandatory(line,audit)) for line in ls]
             for name,ls in line_worlds.items()}
    upper,lower = stock_bounds(typed['PAIRED'],rows,tables)
    forecasts = seed_forecast(tables,stocks,upper,audit,budget)
    admission = defaultdict(set)
    for f,*shape in stocks:
        admission[f].add(tuple(shape))
    worlds,prepared = {},{}
    for name in WORLDS:
        frontiers,keys,counts,line_receipt = group_envelope(name,typed[name],lower,admission,forecasts,audit,budget)
        worlds[name] = dict(line_status=dict(counts),lines=line_receipt,excluded_groups={})
        prepared[name] = frontiers,keys
    both = set(prepared['STRICT'][0])&set(prepared['PAIRED'][0])
    groups = sorted(g for g in both if all(0 not in data[g] for data,_ in prepared.values()))
    for name,(fr,keys) in prepared.items():
        worlds[name]['excluded_groups'] = {g:('ZERO_POSSIBLE_COUNT' if 0 in fr[g] else 'NOT_COMPARABLE')
                                           for g in sorted(set(fr)-set(groups))}
        worlds[name]['support'] = dict(groups=len(groups),page_shape_starts=sum(len(keys[g]) for g in groups))
        checkpoint(dict(world=name,support=worlds[name]['support'],lines=worlds[name]['line_status']))
    output = dict(worlds=worlds,source_policy_counts=policy,strict_identities=identities,
        strict_cohort=dict(words=len(queries),novel=sum(r['novel'] for _,r,_ in queries),rejected=rejected,coverage=coverage),
        variant_lineage=pairs,stocks=roster,query_groups=groups,role_order=ROLES,
        seed_forecasts=[[list(k),q] for k,q in sorted(forecasts.items())],
        stock_bounds={str(f):dict(upper=sorted(edits.word_hash(w) for w in ws),
                        lower={k:sorted(edits.word_hash(w) for w in lower[k][f]) for k in WORLDS})
                      for f,ws in sorted(upper.items())})
    if len(groups)<20 or any(w['support']['page_shape_starts']<300 for w in worlds.values()) or worlds['PAIRED']['line_status'].get('PAIRED_VARIABLE',0)<50:
        return output | dict(outcome='UNASSESSABLE_CUT_NOVELTY')
    for i,name in enumerate(WORLDS):
        worlds[name]['envelope'] = summarize(*prepared[name],forecasts,groups,i,audit,budget)
    wins = {k:v['envelope']['passes'] for k,v in worlds.items()}
    outcome = 'BOTH_CUT_NOVELTY_FLOORS' if all(wins.values()) else 'ONE_CUT_NOVELTY_FLOOR' if any(wins.values()) else 'UNRESOLVED_CUT_NOVELTY'
    return output | dict(outcome=outcome,decision=wins)


def qualify():
    assert len(floor.setup.layout_metadata())==2
    text = 'aabbaaabbbaaaabbba'
    fixed = [0,6,18]
    opt = [5,11,12]
    stock = {'aabbaa'}
    paths = []
    for flags in product((False,True),repeat=len(opt)):
        cuts = sorted(set(fixed)|{p for p,f in zip(opt,flags,strict=True) if f})
        words = [text[a:b] for a,b in zip(cuts,cuts[1:])]
        paths.append(['abadx',*[w for w in words if eligible(w)]])
    expected = {}
    shapes = [set(map(prior.model.shape,p)) for p in paths]
    admission = set.union(*shapes)
    for p in paths:
        expected[len(p)] = max(expected.get(len(p),0),sum(w not in stock for w in p))
    for audit in (False,True):
        links = spacing.possible(text,fixed,opt,audit)
        line = dict(start=0,end=len(text),prefix=['abadx'],links=[(a,b,text[a:b]) for a,b in links])
        possible,mandatory,required_shapes = possible_and_mandatory(line,audit)
        word_sets = list(map(set,paths))
        assert possible==set.union(*word_sets) and mandatory==set.intersection(*word_sets)
        assert required_shapes==set.intersection(*shapes)
        assert line_frontier(line,stock,admission,audit)==expected
    assert combine({1:1,2:1},{1:0,2:1})=={2:1,3:2,4:2}


def fixture():
    z = 0
    for row,split,folds in fixture_source.fixture():
        if row['source']!='ZL':
            yield row,split,folds
            continue
        cycle = ((row['source_line_start']-1)//90)%9
        first,last = 'abc'[cycle%3],'ady'[cycle//3]
        joined = [first+w[1:-1]+last for w in row['tokens']]
        codes = '123456789abcdefghijklmnopq'
        units = [['A'+codes[prior.model.ALPHABET.index(c)] for c in w] for w in joined]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        row = row | dict(tokens=joined,units=units,spans=spans)
        yield row,split,folds
        split_words = []
        for i,w in enumerate(joined):
            split_words.extend((w[:4],w[4:]) if i%3==2 and z%2==0 else (w,))
        for mode,words in zip(spacing.gaps.POLICIES,(joined,split_words),strict=True):
            yield row | dict(view=mode,tokens=words),split,folds
            if z<529:
                locus = row['locus_id'].split('.')[0]+'.'+str(10000+z)
                yield row | dict(view=mode,tokens=words,locus_id=locus),split,folds
        z += 1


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
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['worlds']['PAIRED']['lines'])==1211 and len(r['worlds']['STRICT']['lines'])==682
    assert all('envelope' in w for w in r['worlds'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['all legal owned cuts','forward and backward membership and novelty frontiers','exact group convolution',
                'fold stock inclusions','native metadata loader','1,211 paired and 682 strict invented lines','complete audit']))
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
