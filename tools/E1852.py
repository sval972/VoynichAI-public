"""Bound final novelty over coherent, complete recorded spacing alternatives."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1813 as recorded, E1847 as earlier

base,page,edits,aligned,encode = recorded.base,recorded.page,recorded.edits,recorded.aligned,recorded.encode
SOURCE = recorded.SOURCE
OUT = 'results/E1852'
REG = 'data/metadata/E1852_registration.json'
PROTOCOL = 'experiments/E1852_RECORDED_SPACING_FINAL_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1852.py'
FITS = ('ZL_EVA','IT_EVA')
PANELS = ('COMBINED','NEW_ONLY')
WITNESSES = ('JOIN','SPLIT','IT_EVA')


def complete_choices(raw,entries,split,folds,audit,budget,owned):
    gaps = recorded.gaps
    (joined,separated),counts = gaps.parse(raw,split,folds,budget,owned)
    verified,_ = gaps.project(joined,separated,audit,budget)
    pages,alternatives,scope = recorded.frame(entries,joined,separated,verified)
    policy_tags = dict(zip(gaps.POLICIES,('JOIN','SPLIT'),strict=True))
    recovered = {name:{} for name in policy_tags.values()}
    for line in raw.splitlines():
        if not line:
            continue
        z = json.loads(line)
        tag = policy_tags.get(z['view'])
        if tag is None or z['locus_id'] not in alternatives[tag]:
            continue
        budget()
        locus = z['locus_id']
        old = alternatives[tag][locus]
        assert old['tokens']==z['tokens'] and all(z[k]==v for k,v in old['role'].items())
        words,units,spans = (z[k] for k in ('tokens','units','spans'))
        widths = [edits.projection.unit_count(w,u,s,audit) for w,u,s in zip(words,units,spans,strict=True)]
        assert widths==list(map(len,units)) and locus not in recovered[tag]
        recovered[tag][locus] = (words,widths)
    assert all(recovered[k].keys()==v.keys() for k,v in alternatives.items())
    for k,records in entries.items():
        recovered[k] = {l:(z['tokens'],list(map(len,z['units']))) for l,z in records.items()}
    return pages,recovered,scope,counts


def fit(entries,m):
    by_fold = defaultdict(Counter)
    counts = Counter()
    for r in entries.values():
        by_fold[r['fold']].update(r['tokens'])
        counts.update(r['tokens'])
    stock = {f:counts-q for f,q in by_fold.items()}
    sizes = {f:q.total() for f,q in stock.items()}
    assert len(sizes)==5 and min(sizes.values())>=m
    den = {f:comb(n,m) for f,n in sizes.items()}
    cache = defaultdict(dict)
    def numerator(word,f):
        freq = stock[f][word]
        if freq not in cache[f]:
            n = sizes[f]-freq
            cache[f][freq] = comb(n,m) if n>=m else 0
        return cache[f][freq]
    return numerator,den,sizes


def contribution(form,f,numerator):
    words,widths = form
    assert len(words)==len(widths)
    final = words[-1]
    w,u = len(final),widths[-1]
    body = [v for v,s in zip(words[1:-1],widths[1:-1],strict=True) if (len(v),s)==(w,u)]
    if not body:
        return 0,F(0)
    return 1,F(numerator(final,f))-F(sum(numerator(v,f) for v in body),len(body))


def optimum(choices,upper,audit):
    operator = max if upper else min
    optional = []
    selection = []
    count = 0
    mass = F(0)
    for j,row in enumerate(choices):
        eligible = [(s,i) for i,(n,s) in enumerate(row) if n]
        missing = [i for i,(n,_) in enumerate(row) if not n]
        best = operator(eligible,default=None)
        if missing:
            selection.append(missing[0])
            if best is not None:
                optional.append((best[0],j,best[1]))
        else:
            assert best is not None
            mass += best[0]
            count += 1
            selection.append(best[1])
    assert count>0
    for s,j,i in sorted(optional,reverse=upper):
        if (s>mass/count if upper else s<mass/count):
            count += 1
            mass += s
            selection[j] = i
        else:
            break
    value = mass/count
    selected = [z[i] for z,i in zip(choices,selection,strict=True)]
    assert count==sum(n for n,_ in selected) and mass==sum(x for _,x in selected)
    assert sum(operator(x-value*n for n,x in z) for z in choices)==0
    if audit:
        q,_ = recorded.tails.ratio(choices,upper,True)
        assert q==value
    return value,selection,count


def group_panel(groups,seed,audit):
    summary = {}
    excluded = {}
    for group,rows in sorted(groups.items()):
        n = sum(min(n for _,(n,_) in tags) for _,_,_,tags in rows)
        if not n:
            excluded[group] = len(rows)
            continue
        scales = {s for _,_,s,_ in rows}
        assert len(scales)==1
        scale = next(iter(scales))
        choices = [[z for _,z in tags] for _,_,_,tags in rows]
        lo,hi = [optimum(choices,upper,audit) for upper in (False,True)]
        witnesses = {}
        for w in WITNESSES:
            known = [dict(tags)[w if new or w=='IT_EVA' else 'ZL_EVA'] for _,new,_,tags in rows]
            total = sum(d for d,_ in known)
            value = sum(x for _,x in known)/total/scale
            assert lo[0]/scale<=value<=hi[0]/scale
            witnesses[w] = float(value)
        certificates = []
        for value,select,count in (lo,hi):
            witness = [(l,tags[i][0]) for (l,_,_,tags),i in zip(rows,select,strict=True)]
            certificates.append(dict(rate=float(value/scale),scored=count,
                                     choices_sha=sha256(encode(witness)).hexdigest(),choices=witness))
        summary[group] = dict(guaranteed=n,loci=len(rows),new=sum(z[1] for z in rows),
                              certificates=certificates,witnesses=witnesses)
    n = len(summary)
    lines = sum(z['guaranteed'] for z in summary.values())
    new = sum(z['new'] for z in summary.values())
    support = n>=20 and lines>=100 and new>=75
    out = dict(groups=n,guaranteed=lines,new_loci=new,excluded=excluded,support=support,
               status='UNASSESSABLE',ledger=summary)
    if n<2:
        return out
    values = {k:{g:z['witnesses'][k] for g,z in summary.items()} for k in WITNESSES}
    values |= {k:{g:z['certificates'][i]['rate'] for g,z in summary.items()}
               for i,k in enumerate(('LOWER','UPPER'))}
    stats = {k:earlier.effect(v,seed,audit)[0] for k,v in values.items()}
    status = 'UNASSESSABLE'
    if support:
        status = 'OPEN'
        if stats['LOWER']['passes']:
            status = 'POSITIVE'
        elif max(stats['UPPER']['mean'],*stats['UPPER']['deletion'])<-.02 and stats['UPPER']['range'][1]<0:
            status = 'NEGATIVE'
    return out|dict(status=status,effects=stats)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    pages,forms,scope,counts = complete_choices(raw,entries,split,folds,audit,budget,owned)
    assert counts==policy
    views = {}
    for wi,v in enumerate(FITS):
        q,scale,sizes = fit(entries[v],8 if owned else earlier.WORD_BUDGET)
        groups = {k:defaultdict(list) for k in PANELS}
        for f,pack in sorted(pages.items()):
            n_new = n_loci = 0
            for (g,_),loci in sorted(pack.items()):
                budget()
                for l,new,options in sorted(loci):
                    tags = [(k,contribution(forms[k][l],f,q)) for k in options]
                    row = l,new,scale[f],tags
                    groups['COMBINED'][g].append(row)
                    n_loci += 1
                    if new:
                        n_new += 1
                        groups['NEW_ONLY'][g].append(row)
            checkpoint(dict(fit=v,fold=f,loci=n_loci,new_loci=n_new,fitting_words=sizes[f]))
        for j,k in enumerate(PANELS):
            z = group_panel(groups[k],1852000+2*wi+j,audit)
            views[v+'_'+k] = z
            checkpoint(dict(fit=v,panel=k,groups=z['groups'],guaranteed=z['guaranteed'],support=z['support']))
    def verdict(panel):
        results = {z['status'] for k,z in views.items() if k.endswith(panel)}
        if len(results)==1:
            return next(iter(results))
        return 'UNASSESSABLE' if 'UNASSESSABLE' in results else 'OPEN'
    outcome = 'RECORDED_SPACING_NOVELTY_'+verdict('COMBINED')
    return dict(outcome=outcome,decision=dict(status=outcome,new_only=verdict('NEW_ONLY')),
                views=views,scope=scope,source_policy_counts=policy)


def qualify():
    rows = [[(1,F(1,4)),(1,F(1,2))],[(0,F(0)),(1,F(-1,2)),(1,F(1,4))],
            [(0,F(0)),(1,F(3,4))]]
    ratios = [sum(x for _,x in s)/sum(n for n,_ in s) for s in product(*rows)]
    for audit in (False,True):
        for up,value in ((False,min(ratios)),(True,max(ratios))):
            assert optimum(rows,up,audit)[0]==value
        stock = {'test':10,'body':3,'head':20,'c':5}
        q = lambda w,_:stock[w]
        assert contribution((('head','body','test'),(4,4,4)),0,q)==(1,F(7))
        assert contribution((('head','body','test'),(4,3,4)),0,q)==(0,F(0))


fixture = recorded.fixture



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
        assert len(r['views'])==4 and r['scope']['new_uncertain_tail']>100
        assert all(p['guaranteed'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact whole-reading ratio extrema','independent ratio verifier','source-span and first-word exclusion','both complete invented phases']))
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
