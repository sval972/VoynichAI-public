"""Predict held two-word mismatch masks from Currier labels without sign names."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import comb, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1823 as older

annotation, matched, bound = older.annotation, older.matched, older.bound
base, page, edits, aligned, encode = older.base, older.page, older.edits, older.aligned, older.encode
SOURCE = older.SOURCE
OUT = 'results/E1844'
REG = 'data/metadata/E1844_registration.json'
PROTOCOL = 'experiments/E1844_CURRIER_MISMATCH_MASK_PROTOCOL.md'
CODE = 'tools/E1844.py'
LABELS = annotation.LABELS
CONTRASTS = ('LABEL_POOL','LABEL_COUNT','POOL_COUNT')


def mask(a,b,audit):
    assert len(a)==len(b)
    if audit:
        indices = [i for i in range(len(a)) if a[i]!=b[i]]
        return sum(2**i for i in indices)
    return sum(1<<i for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y)


def location(mask_value, width, number):
    return F(sum(i for i in range(width) if mask_value & (1<<i)), number*(width-1))


def observations(entries, labels, map_index, audit, budget):
    projected = matched.whole.project(entries,audit,budget)
    by_line = defaultdict(lambda: defaultdict(list))
    for row in projected:
        if row['group'] not in labels:
            continue
        form = row['word'],tuple(entries[row['locus']]['units'][row['i']])
        widths = tuple(map(len,form))
        if min(widths)>=2 and max(widths)<=12:
            by_line[row['locus']][widths].append((row,form[map_index]))
    out = []
    for cells in by_line.values():
        budget()
        for widths, items in sorted(cells.items()):
            items.sort(key=lambda z:z[0]['i'])
            for (u,a),(v,b) in combinations(items,2):
                assert (u['fold'],u['group'])==(v['fold'],v['group'])
                value = mask(a,b,audit)
                k = value.bit_count()
                gap = min(3,v['i']-u['i'])
                geometry = widths,k,u['role'],v['role'],gap
                out.append((u['group'],u['fold'],labels[u['group']],geometry,value))
    return out


def tables(rows):
    coarse,common,local = (defaultdict(Counter) for _ in range(3))
    groups = defaultdict(set)
    for g,_,label,c,m in rows:
        coarse[c[:2]][m] += 1
        common[c][m] += 1
        local[c,label][m] += 1
        groups[c,label].add(g)
    return coarse,common,local,groups


def distributions(fitted,c,m,label,ui,audit):
    coarse,common,local,groups = fitted
    widths,k,*_ = c
    width = widths[ui]
    uniform = F(1,comb(width,k))
    if k in (0,width):
        return (uniform,uniform,uniform),None,False
    a = coarse.get(c[:2],Counter())
    b = common.get(c,Counter())
    left,right = (local.get((c,y),Counter()) for y in LABELS)
    counts = left.total(),right.total()
    enough = min(counts)>=8 and all(len(groups.get((c,y),()))>=2 for y in LABELS)
    values = []
    for z,initial in ((lambda hist:F(hist[m]),uniform),
                      (lambda hist:sum((n*location(v,width,k) for v,n in hist.items()),F(0)),F(1,2))):
        if audit:
            base_value = (z(b) + 12*(z(a)+4*initial)/(a.total()+4))/(b.total()+12)
        else:
            prior = (z(a)+4*initial)/(a.total()+4)
            base_value = (z(b)+12*prior)/(b.total()+12)
        pool = local_value = base_value
        if enough:
            f,g = z(left)/counts[0],z(right)/counts[1]
            n = min(counts)
            pool = (24*base_value+n*(f+g)/2)/(24+n)
            local_value = (24*base_value+n*(f if label=='A' else g))/(24+n)
        values.append((initial,pool,local_value))
    probs,center = values
    return probs,center,enough


def score(records, fitted, ui, audit):
    groups = defaultdict(list)
    for g,_,label,c,m in records:
        p,mu,supported = distributions(fitted,c,m,label,ui,audit)
        if audit:
            logs = [log2(float(x)) for x in p]
        else:
            logs = [log2(x.numerator)-log2(x.denominator) for x in p]
        d = (logs[2]-logs[1],logs[2]-logs[0],logs[1]-logs[0])
        error = None if mu is None else mu[2]-location(m,c[0][ui],c[1])
        groups[g].append((d,error,supported,label))
    return groups


def summarize(rows, groups, seed, audit):
    fold = {g:f for g,f,*_ in rows}
    support = {}
    for y in LABELS:
        z = [(g,sum(r[2] for r in zs)) for g,zs in groups.items() if zs[0][3]==y]
        informative = {g:n for g,n in z if n}
        support[y] = dict(pairs=sum(informative.values()), groups=len(informative),
                          folds=len({fold[g] for g in informative}))
    passed = (sum(z['pairs'] for z in support.values())>=400 and
              all(z['pairs']>=120 and z['groups']>=8 and z['folds']>=3 for z in support.values()))
    out = dict(support=support,passes_support=passed,pairs=len(rows),groups=len(groups),contrasts={},calibration={})
    out['deterministic'] = sum(r[1] is None for zs in groups.values() for r in zs)
    out['fallback'] = sum(not r[2] and r[1] is not None for zs in groups.values() for r in zs)
    ledger = {}
    for g,zs in sorted(groups.items()):
        errors = [r[1] for r in zs if r[1] is not None]
        ledger[g] = dict(pairs=len(zs),label=zs[0][3],valid=sum(r[2] for r in zs),
                         bias=None if not errors else str(sum(errors)/len(errors)),
                         means=[fsum(r[0][j] for r in zs)/len(zs) for j in range(3)])
    n = len(ledger)
    if n>=2:
        for j,c in enumerate(CONTRASTS):
            gains = {g:r['means'][j] for g,r in ledger.items()}
            total = fsum(gains.values())
            d = [(total-x)/(n-1) for x in gains.values()]
            bootstrap = base.reference_bootstrap if audit else base.bootstrap
            q = bootstrap([dict(group=g,glyphs=1,gain_bits=x) for g,x in gains.items()],seed+j)['summary']
            per_label = {}
            for y in LABELS:
                yy = [gains[g] for g,r in ledger.items() if r['label']==y]
                per_label[y] = fsum(yy)/len(yy) if yy else None
            out['contrasts'][c] = dict(mean=total/n, deletion=[min(d),max(d)], range=[q['low'],q['high']],
                passes=min(total/n,*d)>.02 and q['low']>0, by_label=per_label)
    for y in LABELS:
        vals = [F(z['bias']) for z in ledger.values() if z['label']==y and z['bias'] is not None]
        if len(vals)>=2:
            avg = sum(vals)/len(vals)
            d = [(sum(vals)-x)/(len(vals)-1) for x in vals]
            out['calibration'][y] = dict(mean=float(avg),deletion=[float(min(d)),float(max(d))],
                passes=max(abs(avg),*map(abs,d))<=F(1,25))
    result = 'UNASSESSABLE'
    if passed:
        result = 'OPEN'
        if (all(out['contrasts'][c]['passes'] for c in CONTRASTS[:2]) and
                len(out['calibration'])==2 and all(z['passes'] for z in out['calibration'].values())):
            result = 'LABEL_GAIN'
    return out | dict(status=result,ledger=ledger)


def evaluate(raw,meta,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    data = {v:annotation.annotate(v,z,meta) for v,z in entries.items()}
    labels, excluded = older.consensus({v:z[0] for v,z in data.items()})
    result = {}
    for wi,(v,z) in enumerate(entries.items()):
        for ui,unit_name in enumerate(('EVA','STA1')):
            label = v+'_'+unit_name
            rows = observations(z,labels,ui,audit,budget)
            groups = {}
            for held in sorted({f for _,f,*_ in rows}):
                budget()
                train = [r for r in rows if r[1]!=held]
                test = [r for r in rows if r[1]==held]
                assert not ({r[0] for r in train}&{r[0] for r in test})
                fitted = tables(train)
                groups.update(score(test,fitted,ui,audit))
                checkpoint(dict(view=label,fold=held,train=len(train),test=len(test),groups=len(groups)))
            result[label] = summarize(rows,groups,1844000+6*wi+3*ui,audit)
    status = {v['status'] for v in result.values()}
    outcome = 'CURRIER_MASK_'+('LABEL_GAIN' if status=={'LABEL_GAIN'} else
                              'UNASSESSABLE' if 'UNASSESSABLE' in status else 'OPEN')
    return dict(outcome=outcome,decision=dict(status=outcome),views=result,source_policy_counts=policy,
                annotation=dict(known=len(labels),excluded=excluded,join_sha={v:z[1] for v,z in data.items()}))


def qualify():
    c = ((4,4),1,'INTERIOR','INTERIOR',1)
    for audit in (False,True):
        assert mask('aabb','baba',audit)==mask('abcb','bbca',audit)==9
        a,b = 'aabb','baba'
        codes = [{'a':'q','b':'k'},{'a':'a','b':'k'},{'a':'o','b':'r'},{'a':'d','b':'s'}]
        transform = lambda w:tuple(z[x] for x,z in zip(w,codes,strict=True))
        assert mask(a,b,audit)==mask(transform(a),transform(b),audit)
        rows = [(f'{y}{i}',i%5,y,c,1 if y=='A' else 8)
                for y in LABELS for i in range(10) for _ in range(36)]
        fit = tables(rows)
        masks = (1,2,4,8)
        for y in LABELS:
            p = [distributions(fit,c,m,y,0,audit)[0] for m in masks]
            assert all(sum(z)==1 for z in zip(*p))
            own = distributions(fit,c,1 if y=='A' else 8,y,0,audit)
            assert own[2] and own[0][2]>own[0][1]
        neutral = tables([(g,f,y,c,(1,2,4,8)[i%4]) for i,(g,f,y,c,_) in enumerate(rows)])
        assert all(distributions(neutral,c,m,y,0,audit)[0][1:]==
                   (F(1,4),F(1,4)) for m in masks for y in LABELS)
        held = [('T'+g,f,y,context,m) for g,f,y,context,m in rows]
        groups = score(held,fit,0,audit)
        assert summarize(held,groups,1844000,audit)['status']=='LABEL_GAIN'



def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            (raw,h),(meta,digest) = sources.items()
            mark(meta,digest,'AUTHORED_TRAIN_ANNOTATION')
            payload = (ROOT/meta).read_bytes()
            assert len(payload)<8*1024**2 and sha256(payload).hexdigest()==digest
            frame = json.loads(payload)
            mark(raw,h,'DERIVED_TRAIN')
            result = evaluate(edits.read_archive(raw,h,True),frame,split,folds,audit,budget,checkpoint,owned)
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
    p,q = out+'/invented.jsonl.gz',out+'/invented_annotation.json'
    joins,teachers,classification = [],defaultdict(dict),{}
    with gzip.open(ROOT/p,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
            if not r['view'].endswith('|strict-v1'):
                continue
            source,group,locus = (r[k] for k in ('source','folio_group','locus_id'))
            label = annotation.LABELS[(int(group[1:])+int(group=='f100' and source=='IT'))%2]
            teachers[source][group] = label
            classification[source+':'+group] = dict(source=source,group=group,teacher=label,records=1,
                        L_codes=[label],L_states={'known':1},reason='ALL_KNOWN_SAME')
            joins.append(dict(view=source+'_EVA',source_index=len(joins),locus=locus,page=locus.rsplit('.',1)[0],
                              group=group,fold=r['fold']))
    base.write(q,dict(passes=True,joins=joins,teachers=dict(teachers),classification=classification))
    sources = {p:base.sha(p),q:base.sha(q)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['views'])==4 and 'f100' in r['annotation']['excluded']
    assert all(z['pairs'] and z['deterministic'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['positionwise recoding invariance and exact normalization','symmetric concentration control',
                'held label win and calibration','both full invented phases']))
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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
