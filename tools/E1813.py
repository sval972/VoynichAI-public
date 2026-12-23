"""Test exact-copy residuals on line pairs touching recorded uncertain breaks."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1640 as gaps, E1809 as prior

tails = prior.tails
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,bound,learned,model = prior.matched,prior.bound,prior.learned,prior.prior
SOURCE = prior.SOURCE
OUT = 'results/E1813'
REG = 'data/metadata/E1813_registration.json'
PROTOCOL = 'experiments/E1813_NEW_UNCERTAIN_TAIL_COPY_BOUND_PROTOCOL.md'
CODE = 'tools/E1813.py'
MODES = ('LITERAL','JOINT_EQ')


def frame(entries,joined,split_records,verified):
    z,it = entries.values()
    pages = defaultdict(lambda:defaultdict(list))
    alternatives = {'JOIN':{},'SPLIT':{}}
    outcomes = Counter()
    for l in sorted(z.keys()&it.keys()):
        a,b = z[l],it[l]
        f,g,p = (a[k] for k in ('fold','group','page'))
        assert (f,g,p)==tuple(b[k] for k in ('fold','group','page'))
        pages[f][g,p].append((l,False,('ZL_EVA','IT_EVA')))
        outcomes['common_strict'] += 1
    for row in verified:
        l = row['locus']
        if l in z:
            outcomes['already_strict'] += 1
            continue
        if l not in it:
            outcomes['no_IT_strict'] += 1
            continue
        if row['status']!='VARIABLE_TAIL':
            outcomes[row['status']] += 1
            continue
        if row['first_boundaries_differ']:
            outcomes['opening_cut_differs'] += 1
            continue
        a = it[l]
        f,g,p = (a[k] for k in ('fold','group','page'))
        for tag,records in (('JOIN',joined),('SPLIT',split_records)):
            role,words = records[l]
            assert (role['fold'],role['folio_group'],l.rsplit('.',1)[0])==(f,g,p)
            alternatives[tag][l] = dict(page=p,group=g,fold=f,tokens=words,role=role)
        pages[f][g,p].append((l,True,('JOIN','SPLIT','IT_EVA')))
        outcomes['new_uncertain_tail'] += 1
    return pages,alternatives,dict(outcomes)


def observations(pages,inventories,adjacency,audit,budget):
    groups = defaultdict(list)
    for (g,p),lines in sorted(pages.items()):
        budget()
        for (a,am,ax),(b,bm,bx) in combinations(sorted(lines),2):
            if not (am or bm):
                continue
            states = [tails.pair_counts(inventories[x][a],inventories[y][b],adjacency,audit)
                      for x,y in product(ax,bx)]
            if any(states):
                joined = 0
                split = int(am)*len(bx)+int(bm)
                it = len(states)-1
                groups[g].append((p,a,b,states,(joined,it,split)))
    return groups


def group_bounds(rows,alpha,audit):
    choices = [z for _,_,_,z,_ in rows]
    size = [[sum(n for n,_,_ in s.values()) for s in z] for z in choices]
    n_min = sum(map(min,size))
    n_max = sum(map(max,size))
    states = [[tails.contribution(c,alpha) for c in z] for z in choices]
    undefined = any(None in z for z in states)
    out = dict(guaranteed=n_min,maximum=n_max,touched=n_min,undefined=undefined,line_pairs=len(rows),
               alternatives=dict(sorted(Counter(map(len,states)).items())))
    if not n_min or undefined:
        return out
    exact = [sorted(set((n,F(s)) for n,s in z)) for z in states]
    lo,hi = (tails.ratio(exact,x,audit)[0] for x in (False,True))
    actual = []
    for i in range(3):
        selected = [z[r[4][i]] for r,z in zip(rows,states,strict=True)]
        n = sum(k for k,_ in selected)
        actual.append(sum(s for _,s in selected)/n)
    assert all(lo<=x<=hi for x in actual)
    return out|dict(rates=list(map(str,(lo,hi,*actual[:2]))),split_witness=str(actual[2]))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (joined,separated),other = gaps.parse(raw,split,folds,budget,owned)
    assert other==policy
    verified,_ = gaps.project(joined,separated,audit,budget)
    pages,alternatives,scope = frame(entries,joined,separated,verified)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    extra = {v:matched.whole.project(r,audit,budget) for v,r in alternatives.items()}
    views_by_fold = {v:{m:{} for m in MODES} for v in rows}
    receipts = {}
    for held,pages_for_fold in sorted(pages.items()):
        budget()
        fits,test = {},{}
        for v,z in rows.items():
            build = [r for r in z if r['fold']!=held]
            test[v] = [r for r in z if r['fold']==held]
            assert not ({r['group'] for r in build}&{r['group'] for r in test[v]})
            fits[v],_ = matched.prior.fit(build,audit,budget)
        test.update({v:[r for r in z if r['fold']==held] for v,z in extra.items()})
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        common = {l for z in pages_for_fold.values() for l,_,_ in z}
        n_new = sum(flag for z in pages_for_fold.values() for _,flag,_ in z)
        receipt = dict(fold=held,stock=len(stock),new_loci=n_new,mode_groups={})
        for m in MODES:
            variants = {w:prior.spelling(w,audit) if m=='JOINT_EQ' else (w,w) for w in sorted(stock)}
            stage = {w:x for w,(x,_) in variants.items()}
            mapping = {w:u for w,(_,u) in variants.items()}
            graph = edits.model.edges({w:w for w in set(mapping.values())},audit,budget)
            neighbors = model.neighbors(graph)
            inv = {v:prior.inventory(z,stock,mapping,stage,common)[0] for v,z in test.items()}
            cases = observations(pages_for_fold,inv,neighbors,audit,budget)
            for v,f in fits.items():
                alpha = {}
                for k,q in learned.marginal(f,stock,audit).items():
                    s,r = model.moments(prior.normalized.pushforward(q,mapping,audit),graph,neighbors,audit)
                    alpha[k] = r/(1-s) if s<1 else None
                assert not (views_by_fold[v][m].keys()&cases.keys())
                for g,z in sorted(cases.items()):
                    budget()
                    views_by_fold[v][m][g] = group_bounds(z,alpha,audit)
            receipt['mode_groups'][m] = len(cases)
        receipts[str(held)] = receipt
        checkpoint(receipt)
    n_new = scope.get('new_uncertain_tail',0)
    views = {v:{m:tails.summarize(z,n_new,1813000+2*i+j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(views_by_fold.items())}
    panels = [z for q in views.values() for z in q.values()]
    outcome = 'UNASSESSABLE_NEW_UNCERTAIN_TAILS'
    if n_new>=100 and all(z['support'] for z in panels):
        outcome = 'NEW_UNCERTAIN_TAIL_COPY_CONSTRAINT_OPEN'
        if all(z['metrics']['lower']['robust'] for z in panels):
            outcome = 'ROBUST_NEW_UNCERTAIN_TAIL_EDIT_EXCESS'
        elif all(z['metrics']['upper']['robust'] for z in panels):
            outcome = 'ROBUST_NEW_UNCERTAIN_TAIL_EDIT_DEFICIT'
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,folds=receipts,
                scope=scope,source_policy_counts=policy)


def qualify():
    tails.qualify()
    c = ('r',0)
    a = [[{}, {c:(4,1,2)}, {c:(3,0,1)}, {c:(2,0,1)}, {}, {c:(3,1,0)}],
         [{c:(2,0,1)}, {c:(3,1,0)}, {c:(1,0,0)}, {c:(3,0,2)}]]
    alpha = {c:F(1,5)}
    test = [('p','a','b',a[0],(0,5,3)),('p','c','d',a[1],(0,3,0))]
    values = []
    for choice in product(*a):
        states = [tails.contribution(z,alpha) for z in choice]
        values.append(sum(s for _,s in states)/sum(n for n,_ in states))
    for audit in (False,True):
        r = group_bounds(test,alpha,audit)
        assert r['guaranteed']==1 and r['alternatives']=={4:1,6:1}
        assert list(map(F,r['rates'][:2]))==[min(values),max(values)]


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    def convert(row,policy,words):
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        return row|dict(view=policy,tokens=words,units=units,spans=spans)
    for row,split,folds in bound.fixture():
        n = int(row['locus_id'].rsplit('.',1)[1])
        words = [('s'+w[1:]) if n%2 and w in ('dain','daiin') else w for w in row['tokens']]
        words.extend(('daiin','saiin','delo','dain','sain','dalo'))
        if row['source']!='ZL' or n%3:
            yield convert(row,row['view'],words),split,folds
            continue
        joined = [words[0],words[1]+words[2],*words[3:]]
        for policy,form in zip(gaps.POLICIES,(joined,words),strict=True):
            yield convert(row,policy,form),split,folds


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
                progress.write(encode(row));progress.flush()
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
        for r,split,folds in fixture():
            f.write(encode(r))
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['folds'])==5 and len(r['views'])==2 and r['scope']['new_uncertain_tail']>100
    assert all(z['guaranteed']>0 for q in r['views'].values() for z in q.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['new join and split cohort with fixed opening','multiple recorded line-pair alternatives',
                'exhaustive variable denominator and witnessed ratios','complete invented dual-policy audit']))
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
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
