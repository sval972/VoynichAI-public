"""Forecast unfamiliar word roles from held interior substitution neighbors."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1837 as earlier

base,page,edits,aligned,encode = earlier.base,earlier.page,earlier.edits,earlier.aligned,earlier.encode
matched,bound,SOURCE,ROLES = earlier.matched,earlier.bound,earlier.SOURCE,earlier.ROLES
OUT = 'results/E1838'
REG = 'data/metadata/E1838_registration.json'
PROTOCOL = 'experiments/E1838_NOVEL_INTERIOR_ROLE_PROTOCOL.md'
CODE = 'tools/E1838.py'
LAWS = ('TEMPLATE','SHAM','EDGE')
CONTRASTS = (('TEMPLATE','EDGE'),('TEMPLATE','SHAM'),('SHAM','EDGE'),('SHAM','TEMPLATE'))
PRIOR = 25


def observations(rows,entries):
    result = []
    for r in rows:
        w,l,i = (r[k] for k in ('word','locus','i'))
        line = entries[l]
        assert line['tokens'][i]==w
        shape = (len(w),len(line['units'][i]),int(bool(r['kind'])))
        result.append(dict(word=w,shape=shape,group=r['group'],fold=r['fold'],locus=l,index=i,role=ROLES.index(r['role'])))
    return result


def fit(rows):
    shape,edges,types = defaultdict(Counter),defaultdict(Counter),defaultdict(lambda:defaultdict(Counter))
    for r in rows:
        w,s,y = (r[k] for k in ('word','shape','role'))
        k = s,w[0],w[-1]
        shape[s][y] += 1
        edges[k][y] += 1
        types[k][w][y] += 1
    return shape,edges,types


def interior(a,b,audit):
    assert len(a)==len(b) and a[0]==b[0] and a[-1]==b[-1]
    if audit:
        return len([i for i in range(1,len(a)-1) if a[i]!=b[i]])
    return sum(x!=y for x,y in zip(a[1:-1],b[1:-1],strict=True))


def forecast(w,s,fitted,audit):
    shape,edges,types = fitted
    k = s,w[0],w[-1]
    a,b = shape.get(s,Counter()),edges.get(k,Counter())
    prior = [(b[r]+PRIOR*F(a[r]+1,a.total()+3))/(b.total()+PRIOR) for r in range(3)]
    groups = [defaultdict(list),defaultdict(list)]
    data = types.get(k,{})
    assert w not in data
    for u,z in data.items():
        distance = interior(w,u,audit)
        assert distance>0
        groups[int(distance>1)][z.total().bit_length()-1].append(u)
    selections = [[],[]]
    def order(u):
        return sha256(encode(['E1838',u])).hexdigest(),u
    left,right = groups
    for k in sorted(left.keys()&right.keys()):
        n = min(4,len(left[k]),len(right[k]))
        for i,source in enumerate((left[k],right[k])):
            selections[i].extend(sorted(source,key=order)[:n])
    n = len(selections[0])
    assert n==len(selections[1])
    p = [[(sum(F(data[u][r],data[u].total()) for u in z)+PRIOR*prior[r])/(n+PRIOR) for r in range(3)]
         for z in selections]
    p.append(prior)
    assert all(sum(q)==1 and min(q)>0 for q in p)
    return p,selections


def summarize(groups,coverage,seed,audit):
    rows = [r for z in groups.values() for r in z]
    matched_rows = [r for r in rows if r['donors']]
    info_groups = sum(any(r['donors'] for r in z) for z in groups.values())
    info_types = len({r['word_sha'] for r in matched_rows})
    changed = sum(r['probs'][0][r['role']]!=r['probs'][1][r['role']] for r in matched_rows)
    support = info_groups>=20 and len(matched_rows)>=120 and info_types>=60 and changed>=40
    n = len(groups)
    out = dict(support=support,status='UNASSESSABLE',groups=n,words=len(rows),matched=len(matched_rows),
               informative_groups=info_groups,informative_types=info_types,changed=changed,coverage=coverage,ledger=groups)
    if not support:
        return out
    gains,counts = {},{}
    for g,z in sorted(groups.items()):
        gains[g],counts[g] = {},{}
        for i,m in enumerate(LAWS):
            prob = [[F(x) for x in r['probs'][i]] for r in z]
            truth = [r['role'] for r in z]
            q = [p[y] for p,y in zip(prob,truth,strict=True)]
            gains[g][m] = fsum(log2(x.numerator)-log2(x.denominator) for x in q)/len(z)
            counts[g][m] = [(sum(p[j] for p in prob)-truth.count(j))/len(z) for j in range(3)]
    boot = base.reference_bootstrap if audit else base.bootstrap
    differences = {}
    for j,(a,b) in enumerate(CONTRASTS):
        values = {g:p[a]-p[b] for g,p in gains.items()}
        total = fsum(values.values())
        mean = total/n
        leave = [(total-x)/(n-1) for x in values.values()]
        q = boot([dict(group=g,glyphs=1,gain_bits=x) for g,x in values.items()],seed+j)['summary']
        differences[a+'_'+b] = dict(mean=mean,range=[q['low'],q['high']],deletion=[min(leave),max(leave)],
                                    passes=min(mean,*leave)>.015 and q['low']>0)
    calibration = {}
    for m in LAWS:
        law = {}
        for j,y in enumerate(ROLES):
            z = [p[m][j] for p in counts.values()]
            total = sum(z)
            mean = total/n
            omit = [(total-x)/(n-1) for x in z]
            law[y] = dict(mean=float(mean),deletion=[float(min(omit)),float(max(omit))],
                          passes=max(abs(mean),*map(abs,omit))<=F(1,20))
        calibration[m] = law
    winner = 'OPEN'
    for a,b in (LAWS[:2],LAWS[1::-1]):
        if all(differences[a+'_'+k]['passes'] for k in (b,'EDGE')) and all(z['passes'] for z in calibration[a].values()):
            assert winner=='OPEN'
            winner = a
    return out|dict(status=winner,contrasts=differences,calibration=calibration)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,z) in enumerate(entries.items()):
        rows = observations(matched.whole.project(z,audit,budget),z)
        groups = defaultdict(list)
        coverage = {}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            test = [r for r in rows if r['fold']==held]
            assert not ({r['group'] for r in train}&{r['group'] for r in test})
            stock = {w for line in z.values() if line['fold']!=held for w in line['tokens']}
            fitted = fit(train)
            novel = [r for r in test if r['word'] not in stock]
            cache = {}
            matched_n=0
            for r in novel:
                w,s = r['word'],r['shape']
                if (w,s) not in cache:
                    prob,donors = forecast(w,s,fitted,audit)
                    cache[w,s] = dict(probs=[[str(x) for x in p] for p in prob],donors=len(donors[0]),
                        donor_sha=sha256(encode(donors)).hexdigest(),word_sha=edits.word_hash(w))
                row = cache[w,s]
                matched_n += int(row['donors']>0)
                groups[r['group']].append(row|dict(locus=r['locus'],index=r['index'],role=r['role'],fold=held))
            receipt = dict(test=len(test),novel=len(novel),novel_types=len({r['word'] for r in novel}),matched=matched_n)
            coverage[str(held)] = receipt
            checkpoint(dict(view=v,fold=held,**receipt))
        views[v] = summarize(groups,coverage,1838000+4*i,audit)
    statuses = {z['status'] for z in views.values()}
    out = 'UNRESOLVED_NOVEL_INTERIOR_ROLE'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_NOVEL_INTERIOR_ROLE'
    elif statuses in ({'TEMPLATE'},{'SHAM'}):
        out = 'NOVEL_INTERIOR_ROLE_'+next(iter(statuses))
    return dict(outcome=out,decision=dict(status=out),views=views,source_policy_counts=policy)


def qualify():
    s = (4,4,0)
    rows = [dict(word=w,shape=s,role=r) for w,r in (('dalo',0),('delo',0),('dloo',2),('deeo',2),('kalo',1))]
    fitted = fit(rows)
    for audit in (False,True):
        p,donors = forecast('dolo',s,fitted,audit)
        assert len(donors[0])==len(donors[1])==2 and set(donors[0])=={'dalo','delo'}
        assert set(donors[1])=={'dloo','deeo'} and p[0][0]>p[1][0]
        q,b = forecast('daloo',(5,5,0),fitted,audit)
        assert b==[[],[]] and q==[[F(1,3)]*3]*3
        for choice in (0,1):
            groups = {}
            for j in range(24):
                groups[f'G{j:02}'] = []
                for n in range(9):
                    y = n%3
                    law = [['1/3']*3 for _ in LAWS]
                    law[choice] = ['1/50']*3
                    law[choice][y] = '24/25'
                    groups[f'G{j:02}'].append(dict(role=y,probs=law,word_sha=f'{j}.{n}',donors=1))
            assert summarize(groups,{},1838000,audit)['status']==LAWS[choice]


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in bound.fixture():
        j = (row['source_line_start']-1)//45
        words = list(row['tokens'])
        novel = 'd'+'fghkm'[row['fold']]+'lo'
        options = ('dalo','delo','dloo','deeo',novel)
        for i in range(1,len(words)):
            words[i] = options[(i+j)%5]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        assert len(r['views'])==2 and all(p['words'] and p['matched'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact paired donor frequencies and distances','normalized three-role mass and fallback',
                'held novelty and direct winner controls','both full invented phases']))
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
