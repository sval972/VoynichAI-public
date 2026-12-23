"""Compare fixed-budget final novelty before marked and ordinary junctions."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1831 as marked, E1847 as earlier

base,encode,edges = marked.base,marked.encode,marked.edges
SOURCE,CATEGORIES = marked.SOURCE,marked.CATEGORIES
OUT = 'results/E1851'
REG = 'data/metadata/E1851_registration.json'
PROTOCOL = 'experiments/E1851_MARKED_JUNCTION_FINAL_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1851.py'


def fit(records,m,audit):
    by_fold = defaultdict(Counter)
    total = Counter()
    for line in records.values():
        by_fold[line['fold']].update(line['tokens'])
        total.update(line['tokens'])
    stocks = {f:total-c for f,c in by_fold.items()}
    sizes = {f:s.total() for f,s in stocks.items()}
    assert len(sizes)==5 and min(sizes.values())>=m
    cache = defaultdict(dict)
    def probability(word,fold):
        k = stocks[fold][word]
        if k not in cache[fold]:
            cache[fold][k] = earlier.absence(sizes[fold],k,m,audit)
        return cache[fold][k]
    return probability,sizes


def score_page(p,lines,probability,audit):
    stock = defaultdict(list)
    for locus in p['lines']:
        r = lines[locus]
        for j in range(1,len(r['tokens'])-1):
            word,units = r['tokens'][j],r['units'][j]
            stock[len(word),len(units)].append((locus,probability(word,r['fold'])))
    output = {k:[] for k in CATEGORIES}
    unmatched = Counter()
    for a,_,category in p['edges']:
        r = lines[a]
        word,units = r['tokens'][-1],r['units'][-1]
        body = stock.get((len(word),len(units)),())
        if audit:
            # Derive count and sum by subtraction of the target line.
            same = [v for locus,v in body if locus==a]
            n = len(body)-len(same)
            count = fsum(v for _,v in body)-fsum(same)
        else:
            other = [v for locus,v in body if locus!=a]
            n,count = len(other),fsum(other)
        if n==0:
            unmatched[category] += 1
            continue
        expected = count/n
        actual = probability(word,r['fold'])
        output[category].append(dict(locus=a,width=[len(word),len(units)],candidates=n,
                                     final=actual,body=expected,residual=actual-expected))
    return output,unmatched


def summarize(pages,seed,audit):
    groups = defaultdict(list)
    raw,excluded,kept,unmatched = Counter(),Counter(),Counter(),Counter()
    varied = 0
    for g,p,z,n in pages:
        unmatched.update(n)
        raw.update({k:len(z[k])+n[k] for k in CATEGORIES})
        if not all(z.values()):
            excluded.update({k:len(z[k]) for k in CATEGORIES})
            continue
        means = {}
        for k,items in z.items():
            kept[k] += len(items)
            means[k] = fsum(r['residual'] for r in items)/len(items)
        varied += sum(abs(r['residual'])>1e-12 for r in z['MARKED'])
        groups[g].append(dict(page=p,means=means,links=z))
    n = len(groups)
    support = n>=8 and all(kept[k]>=12 for k in CATEGORIES) and varied>=8
    out = dict(groups=n,pages=sum(map(len,groups.values())),support=support,counts=dict(raw=dict(raw),
        unmatched=dict(unmatched),excluded_scored=dict(excluded),matched=dict(kept),varied_marked=varied),
        status='UNASSESSABLE',ledger=groups)
    if n<2:
        return out
    group_values = {g:{k:fsum(r['means'][k] for r in z)/len(z) for k in CATEGORIES} for g,z in groups.items()}
    diff = {g:z['MARKED']-z['ORDINARY'] for g,z in group_values.items()}
    results = {k:earlier.effect({g:z[k] for g,z in group_values.items()},seed,audit)[0] for k in CATEGORIES}
    d = earlier.effect(diff,seed,audit)[0]
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if min(d['mean'],*d['deletion'])>.05 and d['range'][0]>0:
            status = 'MARKED_INCREASE'
        elif max(d['mean'],*d['deletion'])<-.05 and d['range'][1]<0:
            status = 'MARKED_DECREASE'
        elif max(abs(d['mean']),*map(abs,d['deletion']),*map(abs,d['range']))<=.05:
            status = 'SMALL_DIFFERENCE'
    return out|dict(status=status,category=results,difference=d)


def evaluate(raw,zl,it,split,folds,audit,budget,checkpoint,owned):
    records,policy = edges.convert.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,roster) in enumerate(zip(edges.convert.VIEWS,(zl,it),strict=True)):
        assert owned or sum(r['eligible'] for r in roster)==edges.links.EDGE_COUNTS[v]
        lines = records[v]
        pages,identity,table = edges.prepare(lines,roster,split,budget)
        probability,sizes = fit(lines,8 if owned else earlier.WORD_BUDGET,audit)
        rows = []
        for name,p in sorted(pages.items()):
            budget()
            if p['edges']:
                rows.append((p['group'],name,*score_page(p,lines,probability,audit)))
        z = summarize(rows,1851000+i,audit)
        views[v] = z|dict(fitting_words=sizes,identity_sha=sha256(encode(identity)).hexdigest(),
            edge_dispositions=dict(Counter(x['disposition'] for x in table.values())))
        checkpoint(dict(view=v,groups=z['groups'],pages=z['pages'],support=z['support']))
    states = {z['status'] for z in views.values()}
    status = 'UNASSESSABLE' if 'UNASSESSABLE' in states else 'OPEN'
    if len(states)==1:
        status = next(iter(states))
    outcome = 'MARKED_JUNCTION_FINAL_NOVELTY_'+status
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        line = lambda words,units:dict(tokens=words,units=units,fold=0)
        lines = dict(a=line(('x','aa','bb'),('x','aa','bb')),
                     b=line(('bb','cc','zz'),('aa','cc','z')),
                     c=line(('d','ab','q'),('d','a','q')))
        p = dict(lines=lines,edges=[('a','b','MARKED')])
        q = {'aa':.5,'bb':.9,'cc':.2,'ab':.8}
        z,n = score_page(p,lines,lambda w,_:q[w],audit)
        assert z['MARKED'][0]['candidates']==1 and abs(z['MARKED'][0]['body']-.2)<1e-14
        assert not n
        for d,want in ((.2,'MARKED_INCREASE'),(-.2,'MARKED_DECREASE'),(0.,'SMALL_DIFFERENCE')):
            rows = [(str(j),str(j),dict(ORDINARY=[dict(residual=.1)]*2,
                                       MARKED=[dict(residual=.1+d)]*2),Counter()) for j in range(8)]
            assert summarize(rows,1851000,audit)['status']==want


def fixture():
    inputs,split,folds = marked.fixture()
    records = [json.loads(line) for line in inputs[0].splitlines()]
    group = 'f900'
    assert group not in split
    split[group] = dict(split='train',pages=[group+'r'])
    folds[group] = 4
    template = {v:next(r['folio_group'] for r in records if r['source']+'_EVA'==v and r['fold']==0)
                for v in edges.convert.VIEWS}
    def relocate(locus):
        return None if locus is None else group+'r.'+locus.rsplit('.',1)[1]
    copies = [r|dict(folio_group=group,fold=4,locus_id=relocate(r['locus_id'])) for r in records
              if r['folio_group']==template[r['source']+'_EVA']]
    edge_inputs = []
    for v,z in zip(edges.convert.VIEWS,inputs[1:],strict=True):
        rows = json.loads(z)
        rows.extend([r|dict(group=group,page=group+'r',locus=relocate(r['locus']),
                            next_locus=relocate(r['next_locus'])) for r in rows if r['group']==template[v]])
        edge_inputs.append(encode(rows))
    return (b''.join(map(encode,records+copies)),*edge_inputs),split,folds



def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,edges.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for j,(path,h) in enumerate(sources.items()):
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='DERIVED_TRAIN')))
                journal.flush()
                consumed.append(path)
                inputs.append(edges.links.read_archive(path,h,j==0))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,split,folds,audit,budget,checkpoint,owned)
        budget()
        return edges.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    inputs,split,folds = fixture()
    sources = {}
    for j,raw in enumerate(inputs):
        path = f'{out}/invented_{j}.json.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(raw,mtime=0))
        sources[path] = base.sha(path)
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['groups'] and all(z['counts']['matched'].get(k) for k in CATEGORIES)
               for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact two-width reference and source-line exclusion','edge roles and direction controls',
                'same-page weighting and both full invented phases']))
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
    role = edges.frame.prior.previous
    print(json.dumps(run_once(SOURCE,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],OUT,audit,freeze)))


if __name__=='__main__':
    main()
