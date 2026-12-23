"""Forecast full i/e label masks conditional on recorded stretch geometry."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby, product
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1621 as prior

base, encode, edits = prior.base, prior.encode, prior.edits
working_set, finalize = prior.prior.prior.working_set, prior.prior.prior.finalize
SOURCE = prior.SOURCE
OUT = 'results/E1651'
REG = 'data/metadata/E1651_registration.json'
PROTOCOL = 'experiments/E1651_SIGN_STRETCH_GEOMETRY_PROTOCOL.md'
LAWS = ('RESET','SHARED','ALTERNATE')
PAIRS = (('SHARED','RESET'),('ALTERNATE','RESET'),('SHARED','ALTERNATE'))


def stretches(w,audit):
    if audit:
        parts = [(m.start(),m.end(),m.group()) for m in re.finditer('[ie]+',w)]
    else:
        parts = []
        start = 0
        for active,run in groupby(w,key=lambda x:x in 'ie'):
            text = ''.join(run)
            end = start+len(text)
            if active:
                parts.append((start,end,text))
            start = end
    return [(a,b,w[a-1] if a else '<',w[b] if b<len(w) else '>',x[0] if len(set(x))==1 else 'MIXED')
            for a,b,x in parts]


def project(records,audit,budget):
    lines,rows = [],[]
    for locus,d in sorted(records.items()):
        budget()
        words = d['tokens'][1:]
        ident = {k:d[k] for k in ('group','page','fold')} | dict(locus=locus)
        lines.append(ident | dict(role=d['role'],words=len(words),tail_sha256=edits.sha256(encode(words)).hexdigest()))
        for j,w in enumerate(words,1):
            assert re.fullmatch('[a-z]+',w)
            role = 'FIRST' if j==1 else 'LAST' if j==len(words) else 'BODY'
            parts = stretches(w,audit)
            classes = {r[4] for r in parts}
            geometry = ('HETEROGENEOUS' if 'MIXED' in classes else 'NONE' if not parts else
                        'ONE' if len(parts)==1 else 'SEPARATED')
            rows.append(ident | dict(position=j,role=role,parts=parts,geometry=geometry,
                                     both=len(classes)>1 or 'MIXED' in classes,
                                     word_sha256=edits.word_hash(w),skeleton=edits.word_hash(re.sub('[ie]','*',w))))
    return lines,rows


def keys(row,part):
    a,b,l,r,_ = part
    return (row['role'],b-a),(row['role'],b-a,l,r)


def fit(rows,budget):
    results,seen = {},{}
    for fold in sorted({r['fold'] for r in rows}):
        budget()
        wide = Counter()
        coarse,fine = defaultdict(Counter),defaultdict(Counter)
        seen[fold] = set()
        for r in rows:
            if r['fold']==fold or r['geometry']=='HETEROGENEOUS':
                continue
            if r['geometry']=='SEPARATED':
                seen[fold].add(r['skeleton'])
            for s in r['parts']:
                a,b = keys(r,s)
                label = s[4]
                assert label in 'ie'
                wide[label] += 1
                coarse[a][label] += 1
                fine[b][label] += 1
        results[fold] = wide,coarse,fine
    return results,seen


def marginals(row,fits):
    wide,coarse,fine = fits[row['fold']]
    p = Fraction(wide['i']+1,wide.total()+2)
    out = []
    for s in row['parts']:
        a,b = keys(row,s)
        c,d = coarse.get(a,Counter()),fine.get(b,Counter())
        p2 = (c['i']+4*p)/(c.total()+4)
        p3 = (d['i']+8*p2)/(d.total()+8)
        assert 0<p3<1
        out.append(p3)
    return out


def common_mask(ps,mask,alternate,audit):
    if audit:
        cuts = sorted({0,1,*(1-p if alternate and j%2 else p for j,p in enumerate(ps))})
        total = Fraction()
        for a,b in zip(cuts,cuts[1:]):
            u = (a+b)/2
            label = tuple(u>1-p if alternate and j%2 else u<p for j,p in enumerate(ps))
            if label==mask:
                total += b-a
        return total
    left,right = 0,1
    for j,(p,label) in enumerate(zip(ps,mask,strict=True)):
        if alternate and j%2:
            p,label = 1-p,not label
        if label:
            right = min(right,p)
        else:
            left = max(left,p)
    return max(Fraction(),right-left)


def probabilities(ps,mask,audit):
    reset = prod(p if flag else 1-p for p,flag in zip(ps,mask,strict=True))
    return (reset,*((reset+7*common_mask(ps,mask,flag,audit))/8 for flag in (False,True)))


def gate(rows,limits):
    targets = [r for r in rows if r['geometry']=='SEPARATED']
    groups = {r['group'] for r in targets}
    kinds = [[r for r in targets if r['both']==k] for k in (False,True)]
    count = list(map(len,kinds))
    breadth = [len({r['group'] for r in xs}) for xs in kinds]
    n,g,m,h = limits
    return dict(words=len(targets),groups=len(groups),uniform=count[0],mixed=count[1],
                uniform_groups=breadth[0],mixed_groups=breadth[1],
                passes=len(targets)>=n and len(groups)>=g and min(count)>=m and min(breadth)>=h)


def score(rows,fits,seen,index,audit,budget):
    groups = defaultdict(list)
    all_words = defaultdict(lambda:[0,0,0,[Fraction()]*3])
    ledger = []
    for r in rows:
        budget()
        g = all_words[r['group']]
        g[0] += 1
        g[1] += r['both']
        g[2] += r['geometry']=='HETEROGENEOUS'
        if r['geometry']!='SEPARATED':
            continue
        ps = marginals(r,fits)
        mask = tuple(x[4]=='i' for x in r['parts'])
        values = probabilities(ps,mask,audit)
        assert min(values)>0
        logs = [log2(x.numerator)-log2(x.denominator) for x in values]
        ns = probabilities(ps,(False,)*len(ps),audit)
        ys = probabilities(ps,(True,)*len(ps),audit)
        mixed = [1-x-y for x,y in zip(ns,ys,strict=True)]
        lower = max(ps)-min(ps)
        assert all(0<=lower<=p<=1 for p in mixed)
        novel = r['skeleton'] not in seen[r['fold']]
        groups[r['group']].append((logs,mixed,lower,r['both'],novel))
        for j,v in enumerate(mixed):
            g[3][j] += v
        ledger.append({k:r[k] for k in ('group','locus','position','fold','skeleton')} |
                      dict(p=list(map(str,ps)),probabilities=list(map(str,values)),mixed=list(map(str,mixed)),
                           lower=str(lower),novel=novel))
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for a,b in PAIRS:
        i,j = (LAWS.index(k) for k in (a,b))
        rs = [dict(group=g,glyphs=len(p),gain_bits=fsum(x[0][i]-x[0][j] for x in p))
              for g,p in sorted(groups.items())]
        d = boot(rs,1651000+index)
        d['summary']['negative_groups'] = sum(q['gain_bits']/q['glyphs']<-1e-10 for q in rs)
        comparisons[a+'_'+b] = d
    nr = [x for rs in groups.values() for x in rs if x[4]]
    novel = dict(words=len(nr),groups=sum(any(x[4] for x in p) for p in groups.values()))
    if nr:
        novel['pooled_gains'] = {a+'_'+b:fsum(x[0][LAWS.index(a)]-x[0][LAWS.index(b)] for x in nr)/len(nr) for a,b in PAIRS}
    group_stats = {}
    for g,entries in sorted(groups.items()):
        n = len(entries)
        group_stats[g] = [sum(x[3] for x in entries)/Fraction(n),
                          sum(x[2] for x in entries)/n,
                          *(sum(x[1][i] for x in entries)/n for i in range(3))]
    means = [sum(x[i] for x in group_stats.values())/len(group_stats) for i in range(5)]
    ds = [dict(group=g,glyphs=1,gain_bits=float(p[1]-p[0])) for g,p in group_stats.items()]
    band = boot(ds,1651000+index)
    band['summary']['negative_groups'] = sum(p[1]<p[0] for p in group_stats.values())
    n = len(all_words)
    full_obs = sum(Fraction(1000*y,m) for m,y,_,_ in all_words.values())/n
    full_fit = [sum(1000*(h+p[i])/m for m,_,h,p in all_words.values())/n for i in range(3)]
    return dict(scores=comparisons,ledger=ledger,novel=novel,full_conditional_rates=[str(full_obs),*map(str,full_fit)],
                eligible_exact=list(map(str,means)),eligible_groups={g:list(map(str,x)) for g,x in group_stats.items()},
                rate_pass={k:abs(m-means[0])<=Fraction(1,20) for k,m in zip(LAWS,means[2:],strict=True)},
                lower_obstruction=means[1]-means[0]>Fraction(1,20) and band['summary']['low']>1e-10,
                lower_resamples=band)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(40,10,8,5)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v,r in entries.items():
        lines,rows = project(r,audit,budget)
        groups = defaultdict(Counter)
        for row in rows:
            groups[row['group']][row['geometry']] += 1
            if row['both']:
                groups[row['group']][row['geometry']+'_BOTH'] += 1
        views[v] = dict(lines=lines,rows=rows,geometry_groups={g:dict(p) for g,p in sorted(groups.items())},
                        support=gate(rows,limits))
        prepared[v] = rows
    checkpoint(dict(stage='STRETCH_GEOMETRY_SUPPORT',support={v:d['support'] for v,d in views.items()}))
    if not all(d['support']['passes'] for d in views.values()):
        return dict(outcome='UNASSESSABLE_SIGN_STRETCH_SUPPORT',views=views,source_policy_counts=policy)
    for i,(v,rows) in enumerate(prepared.items()):
        fits,seen = fit(rows,budget)
        views[v].update(score(rows,fits,seen,i,audit,budget))
        checkpoint(dict(stage='SIGN_STRETCH_VIEW',view=v))
    def beats(d,a,b):
        if (a,b) in PAIRS:
            p = d['scores'][a+'_'+b]['summary']
            return p['mean']>.02 and p['low']>1e-10
        p = d['scores'][b+'_'+a]['summary']
        return p['mean']<-.02 and p['high']<-1e-10
    winner = next((a for a in LAWS if all(beats(d,a,b) for d in views.values() for b in LAWS if a!=b)),None)
    return dict(outcome='SIGN_STRETCH_'+winner if winner else 'UNRESOLVED_SIGN_STRETCH_LAW',
                winner=winner,lower_obstruction=all(d['lower_obstruction'] for d in views.values()),
                joint_rate_pass={k:all(d['rate_pass'][k] for d in views.values()) for k in LAWS},
                views=views,source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.fixture()
    lines = []
    for r in map(json.loads,raw.splitlines()):
        words = ['a','aiaea','aiaia','aeaea','aiea','a']
        alphabet = {c:'A'+str(j) for j,c in enumerate('aie',1)}
        units = [[alphabet[c] for c in w] for w in words]
        spans = [[dict(start=j,end=j+1,code=c,rule_line=1) for j,c in enumerate(x)] for x in units]
        lines.append(r | dict(tokens=words,units=units,spans=spans))
    return b''.join(map(encode,lines)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        for n in range(1,5):
            for p in product((Fraction(1,4),Fraction(1,2),Fraction(3,4)),repeat=n):
                r = {m:probabilities(p,m,False) for m in product((False,True),repeat=n)}
                assert all(sum(x)==1 for x in zip(*r.values(),strict=True))
                assert r=={m:probabilities(p,m,True) for m in r}
                for j,x in enumerate(p):
                    assert all(sum(v[i] for m,v in r.items() if m[j])==x for i in range(3))
                q = [common_mask(p,(flag,)*n,False,False) for flag in (False,True)]
                assert 1-sum(q)==max(p)-min(p)
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1,1,1))
            assert all(d['support']['passes'] and Fraction(d['eligible_exact'][0])==Fraction(1,3) for d in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True,(10000,20,10000,20))
        assert refused['outcome']=='UNASSESSABLE_SIGN_STRETCH_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,all_mask_marginals=True,
                      exact_independent_interval_calculation=True,sharp_lower_and_projection=True,
                      gzip_json_lines=True,support_refusal=True,complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error)))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1651.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = edits.read_archive(p,digest,True)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
