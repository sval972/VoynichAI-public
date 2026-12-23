"""Measure mirror direction after cancelling fixed immediate junction weights."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import random
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1621 as prior

base, encode, edits = prior.base,prior.encode,prior.edits
working_set, finalize = prior.prior.prior.working_set,prior.prior.prior.finalize
SOURCE = prior.SOURCE
OUT = 'results/E1657'
REG = 'data/metadata/E1657_registration.json'
PROTOCOL = 'experiments/E1657_MIRROR_JUNCTION_PROTOCOL.md'


def reflect(w,audit):
    if audit:
        hits = list(re.finditer('[ie]',w))
        if not hits:
            return dict(status='NO_IE')
        start,end = hits[0].start(),hits[-1].end()
    else:
        hits = [i for i,c in enumerate(w) if c in 'ie']
        if not hits:
            return dict(status='NO_IE')
        start,end = hits[0],hits[-1]+1
    if start==0 or end==len(w):
        return dict(status='ENDPOINT_IE')
    core,outside = w[start:end],w[:start]+w[end:]
    n = len(outside)
    a,b = sorted((start,n-start))
    if a==b:
        return dict(status='CENTRED')
    sites = [outside[i-1:i+1] for i in (a,b)]
    words = [outside[:i]+core+outside[i:] for i in (a,b)]
    assert len(set(words))==2 and words[start==b]==w
    assert all(t[0]==w[0] and t[-1]==w[-1] and len(t)==len(w) for t in words)
    return dict(status='MIRROR',shape=[len(core),n,a,core[0],core[-1]],sites=sites,observed_late=start==b)


def project(data,audit,budget):
    identities,rows = [],[]
    for locus,r in sorted(data.items()):
        budget()
        words = r['tokens'][1:]
        common = {k:r[k] for k in ('group','page','fold')} | dict(locus=locus)
        identities.append(common | dict(source=r['role'],words=len(words),
                                         tail_sha256=sha256(encode(words)).hexdigest()))
        for i,w in enumerate(words,1):
            role = 'FIRST' if i==1 else 'LAST' if i==len(words) else 'BODY'
            row = common | dict(position=i,role=role,word_sha256=edits.word_hash(w)) | reflect(w,audit)
            rows.append(row)
    return identities,rows


def conditional(cell,rows,audit):
    sites = cell[-2:]
    g = cell[0]
    if sites[0]==sites[1]:
        assert len(rows)==1
        return dict(group=g,members=[rows[0][0]],size=1,observed=int(rows[0][1]['observed_late']),
                    expected='1/2',mobile=True,same=True)
    choices,orient,observed = [],[],0
    for _,r in rows:
        observed += r['observed_late']
        choices.append(r['sites'][r['observed_late']]==sites[0])
        orient.append(r['sites'][1]==sites[0])
    n,m,b = len(rows),sum(choices),sum(orient)
    if audit:
        p = Fraction(m,n)
        expected = sum(p if a else 1-p for a in orient)
    else:
        expected = Fraction(m*b+(n-m)*(n-b),n)
    assert sum(a==v for a,v in zip(choices,orient,strict=True))==observed
    return dict(group=g,members=[i for i,_ in rows],size=n,chosen=m,orientation=orient,
                observed=observed,expected=str(expected),mobile=0<m<n and 0<b<n,same=False)


def cells(rows,audit):
    terms = defaultdict(list)
    identical = []
    for i,r in enumerate(rows):
        if r['status']!='MIRROR':
            continue
        a,b = sorted(r['sites'])
        k = (r['group'],r['role'],*r['shape'],a,b)
        if a==b:
            identical.append((k,[(i,r)]))
        else:
            terms[k].append((i,r))
    return [dict(key=list(k),**conditional(k,items,audit)) for k,items in (*sorted(terms.items()),*identical)]


def calculate(cells,index,audit,budget,draws):
    active = [r for r in cells if r['mobile']]
    groups = defaultdict(lambda:[0,0,Fraction()])
    for r in active:
        g = groups[r['group']]
        g[0] += r['size']
        g[1] += r['observed']
        g[2] += Fraction(r['expected'])
    records = {g:dict(slots=n,observed=o,expected=str(e),residual=str((o-e)/n))
               for g,(n,o,e) in sorted(groups.items())}
    boot = base.reference_bootstrap if audit else base.bootstrap
    stats = boot([dict(group=g,glyphs=1,gain_bits=float(Fraction(d['residual']))) for g,d in records.items()],1657100+index)
    stats['summary']['negative_groups'] = sum(Fraction(d['residual'])<0 for d in records.values())
    actual = sum(Fraction(o,n) for n,o,_ in groups.values())/len(groups)
    rng = random.Random(1657000+index)
    reference = []
    for _ in range(draws):
        budget()
        total = Counter()
        digest = sha256()
        for r in active:
            if r['same']:
                flags = [rng.randrange(2)]
                n = flags[0]
            else:
                m,k = r['chosen'],r['size']
                flags = [1]*m+[0]*(k-m)
                if audit:
                    for i in range(k-1,0,-1):
                        j = rng.randrange(i+1)
                        flags[i],flags[j] = flags[j],flags[i]
                else:
                    rng.shuffle(flags)
                n = sum(a==b for a,b in zip(flags,r['orientation'],strict=True))
            total[r['group']] += n
            digest.update(encode([r['members'],flags]))
        y = sum(Fraction(total[g],n) for g,(n,_,_) in groups.items())/len(groups)
        reference.append(dict(late_rate=str(y),sha256=digest.hexdigest()))
    return dict(groups=records,summary=stats,observed_exact=str(actual),references=reference,
                upper=sum(Fraction(r['late_rate'])>=actual for r in reference),
                lower=sum(Fraction(r['late_rate'])<=actual for r in reference))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(40,10),draws=199):
    data,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for v,d in data.items():
        lines,rows = project(d,audit,budget)
        cs = cells(rows,audit)
        active = [r for r in cs if r['mobile']]
        n,g = sum(x['size'] for x in active),len({r['group'] for r in active})
        views[v] = dict(identities=lines,rows=rows,cells=cs,
                        dispositions=dict(Counter(r['status'] for r in rows)),
                        support=dict(mobile_slots=n,mobile_groups=g,mobile_cells=len(active),
                                     same_junction_slots=sum(x['same'] for x in active),
                                     passes=n>=limits[0] and g>=limits[1]))
    checkpoint(dict(stage='MIRROR_JUNCTION_SUPPORT',support={v:d['support'] for v,d in views.items()}))
    if not all(d['support']['passes'] for d in views.values()):
        return dict(outcome='UNASSESSABLE_MIRROR_JUNCTION_SUPPORT',views=views,source_policy_counts=policy)
    for i,(v,d) in enumerate(views.items()):
        d['analysis'] = calculate(d['cells'],i,audit,budget,draws)
        checkpoint(dict(stage='MIRROR_JUNCTION_VIEW',view=v,summary=d['analysis']['summary']['summary']))
    checks = [v['analysis'] for v in views.values()]
    stats = [d['summary']['summary'] for d in checks]
    if all(s['mean']>.05 and s['low']>1e-10 and d['upper']==0 for s,d in zip(stats,checks,strict=True)):
        outcome = 'LATE_MIRROR_PREFERENCE'
    elif all(s['mean']<-.05 and s['high']<-1e-10 and d['lower']==0 for s,d in zip(stats,checks,strict=True)):
        outcome = 'EARLY_MIRROR_PREFERENCE'
    elif all(s['low']>-.05 and s['high']<.05 for s in stats):
        outcome = 'SMALL_MIRROR_JUNCTION_EFFECT'
    else:
        outcome = 'UNRESOLVED_MIRROR_JUNCTION_EFFECT'
    return dict(outcome=outcome,views=views,source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.fixture()
    rows = []
    letters = {c:'A'+str(i) for i,c in enumerate('abcdiz',1)}
    for r in map(json.loads,raw.splitlines()):
        words = ['a','z','aibcd','cidab','aibab','abaib','z']
        units = [[letters[c] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(xs)] for xs in units]
        rows.append(r | dict(tokens=words,units=units,spans=spans))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        for w in ('aibcd','cidab','aibab','abaib','ieac','aie','aib'):
            assert reflect(w,False)==reflect(w,True)
        test = [dict(sites=s,observed_late=b) for s,b in ((['ab','cd'],False),(['cd','ab'],False),(['ab','cd'],True))]
        r = conditional(('owned','ab','cd'),list(enumerate(test)),False)
        n,m = r['size'],r['chosen']
        options = [sum((j in x)==v for j,v in enumerate(r['orientation'])) for x in combinations(range(n),m)]
        assert Fraction(sum(options),len(options))==Fraction(r['expected'])
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,(1,1),19)
            assert all(d['support']['passes'] and d['support']['same_junction_slots']>0 for d in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True,(10000,20),19)
        assert refused['outcome']=='UNASSESSABLE_MIRROR_JUNCTION_SUPPORT'
        sample = next(d for d in r['views']['ZL_EVA']['rows'] if d['status']=='MIRROR')
        stress = dict(outcome='OWNED_FINAL_SIZE',rows=[sample | dict(locus=f'owned.{i}',position=i) for i in range(17676)])
        assert finalize(stress,False,'0'*40,folder+'/scale_finalizer',[],0.,0)['status']=='COMPLETE'
        checks = dict(status='PASS',source_payload_reads=0,mirror_preservation=True,
                      conditional_expectation_exhaustive=True,exact_ties_and_references=True,
                      full_size_finalizer_17676=True,gzip_json_lines=True,support_refusal=True,
                      complete_candidate=True,maximum_owned_delta=receipt['maximum_audit_delta'])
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
    for path in (REG,PROTOCOL,'tools/E1657.py'):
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
