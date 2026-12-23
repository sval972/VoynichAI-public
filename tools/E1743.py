"""Compare exact word allocation at common calibrated donor-union mass."""
from collections import defaultdict
from itertools import combinations
from math import exp, fsum, log, log2
from pathlib import Path
import sys
import gzip
import json
import subprocess
import time
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1741 as matched

base,page,edits,aligned,encode = matched.base,matched.page,matched.edits,matched.aligned,matched.encode
SOURCE = matched.SOURCE
OUT = 'results/E1743'
REG = 'data/metadata/E1743_registration.json'
PROTOCOL = 'experiments/E1743_EQUAL_UNION_WORD_ALLOCATION_PROTOCOL.md'
CODE = 'tools/E1743.py'
LIMIT = log(20)
PENALTY = .5


def adjust(p,offset,audit):
    if p in (0.,1.):
        return p
    if audit:
        odds = exp(offset)*p/(1-p)
        return odds/(1+odds)
    return p/(p+(1-p)*exp(-offset))


def offset(groups,audit):
    groups = list(groups.values())
    if not groups:
        return 0.
    lo,hi = -LIMIT,LIMIT
    for _ in range(48):
        mid = (lo+hi)/2
        if audit:
            d = fsum((adjust(p,mid,True)-hit)/len(rs) for rs in groups for p,hit in rs)
        else:
            d = fsum(fsum(adjust(p,mid,False)-hit for p,hit in rs)/len(rs) for rs in groups)
        if d+PENALTY*mid>0:
            hi = mid
        else:
            lo = mid
    return (lo+hi)/2


def rescale(q,original,target,hit,audit):
    if original in (0.,1.):
        assert original==target==float(hit)
        return q
    den,num = (original,target) if hit else (1-original,1-target)
    return q/den*num if audit else q*(num/den)


def cases(rows,fit,audit,budget):
    pool,cache = defaultdict(list),{}
    for r in rows:
        pool[r['group'],r['role'],int(bool(r['kind'])),r['word'] not in fit['stock']].append(r)
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        w,role,l = (r[k] for k in ('word','role','locus'))
        key = l,role
        if key not in cache:
            table,receipt,_ = matched.context(r,pool,fit,audit)
            cell = {}
            for h in receipt:
                if not h['count']:
                    continue
                c,n = h['kind'],h['novel']
                counts,size,mass = table[c,n]
                entire = not n and h['union_types']==len(fit['cells'][role][c]['words'])
                u0 = 1. if entire else h['base_union']/mass
                assert 0<u0<=1 and (u0==1)==entire
                cell[c,n] = counts,size,mass,u0,(1-matched.WEIGHT)*u0+matched.WEIGHT
            cache[key] = cell
        cell = cache[key]
        raw,novel = matched.familiar.probabilities(fit,r,audit)
        p = raw[3]
        active = cell.get((int(bool(r['kind'])),novel))
        if not active:
            yield r,novel,bool(cell),False,False,0.,0.,[p]*3
            continue
        counts,size,mass,u0,u = active
        hit = any(w in h for h in counts)
        q = [p]+[(1-matched.WEIGHT)*p+matched.WEIGHT*mass*h[w]/size for h in counts]
        yield r,novel,True,True,hit,u0,u,q


def new_panels(keys):
    return {key:defaultdict(list) for key in keys}


def summarize_calibration(groups,seed,audit):
    z = dict(words=sum(map(len,groups.values())),groups=len(groups))
    if not groups:
        return z
    labels = ('observed','fixed','shared','split')
    group_means = [[fsum(x[j] for x in rs)/len(rs) for j in range(4)] for rs in groups.values()]
    z['rates'] = {label:fsum(x[j] for x in group_means)/len(groups) for j,label in enumerate(labels)}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for a,b in ((3,2),(2,1),(3,1)):
        def score(x,k):
            return log2(x[k] if x[0] else 1-x[k])
        q = [dict(group=g,glyphs=len(rs),gain_bits=fsum(score(x,a)-score(x,b) for x in rs))
             for g,rs in sorted(groups.items())]
        z[labels[a]+'-'+labels[b]] = boot(q,seed)['summary']
    return z


def score(rows,seed,audit,budget):
    folds = sorted({r['fold'] for r in rows})
    by_fold = {f:[r for r in rows if r['fold']==f] for f in folds}
    fold_groups = {f:{r['group'] for r in rs} for f,rs in by_fold.items()}
    assert sum(map(len,fold_groups.values()))==len(set.union(*fold_groups.values()))
    pseudo = defaultdict(list)
    training = {}
    for a,b in combinations(folds,2):
        fit,receipt = matched.prior.fit([r for r in rows if r['fold'] not in (a,b)],audit,budget)
        training[f'{a}/{b}'] = receipt
        for outer,held in ((a,b),(b,a)):
            for r,n,_,active,hit,_,u,_ in cases(by_fold[held],fit,audit,budget):
                if active and u<1:
                    assert r['group'] not in fold_groups[outer]
                    pseudo[outer].append((r['group'],n,u,hit))
    panels = {k:new_panels(('COMPARABLE','HIT','NOVEL')) for k in ('SHARED','SPLIT')}
    calibration = new_panels(('ALL','FAMILIAR','NOVEL'))
    offsets,ledger = {},[]
    for outer in folds:
        fits = new_panels(('ALL',False,True))
        for g,n,u,hit in pseudo[outer]:
            fits['ALL'][g].append((u,hit))
            fits[n][g].append((u,hit))
        shifts = {k:offset(v,audit) for k,v in fits.items()}
        offsets[str(outer)] = {str(k):dict(shift=shifts[k],groups=len(v),words=sum(map(len,v.values()))) for k,v in fits.items()}
        fit,training[str(outer)] = matched.prior.fit([r for r in rows if r['fold']!=outer],audit,budget)
        for r,n,comparable,active,hit,u0,u,q in cases(by_fold[outer],fit,audit,budget):
            if not comparable:
                continue
            g = r['group']
            shared,split = [adjust(u,shifts[k],audit) for k in ('ALL',n)]
            if active and u<1:
                for k in ('ALL','NOVEL' if n else 'FAMILIAR'):
                    calibration[k][g].append((int(hit),u,shared,split))
            scores = {}
            for mode,target in (('SHARED',shared),('SPLIT',split)):
                values = [rescale(x,p,target,hit,audit) for x,p in zip(q,[u0,u,u],strict=True)]
                bits = [log2(x) for x in values]
                assert abs((bits[1]-bits[2])-(log2(q[1])-log2(q[2])))<1e-10
                if not hit:
                    assert max(bits)-min(bits)<1e-10
                for k in ('COMPARABLE',*(['HIT'] if hit else []),*(['NOVEL'] if n else [])):
                    panels[mode][k][g].append(bits)
                scores[mode] = bits
            ledger.append(dict(group=g,fold=outer,locus=r['locus'],index=r['i'],novel=n,active=active,
                hit=hit,u0=u0,fixed=u,shared=shared,split=split,bits=scores))
    forecasts = {k:{panel:matched.summaries(groups,seed+i,audit)
                 for i,(panel,groups) in enumerate(ps.items())} for k,ps in panels.items()}
    cal = {k:summarize_calibration(v,seed+10+i,audit) for i,(k,v) in enumerate(calibration.items())}
    z,h = (forecasts['SPLIT'][k] for k in ('COMPARABLE','HIT'))
    return dict(support=z['words']>=500 and z['groups']>=20 and h['words']>=200 and h['groups']>=15,
                membership_support=all(cal[k]['words']>=200 and cal[k]['groups']>=15 for k in ('FAMILIAR','NOVEL')),
                forecasts=forecasts,calibration=cal,training=training,offsets=offsets,ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        z = score(matched.whole.project(recs,audit,budget),1743000+100*i,audit,budget)
        views[v] = z
        checkpoint(dict(view=v,support=z['support'],words=len(z['ledger'])))
    def passes(x,margin):
        return x['mean']>margin and x['low']>1e-10
    allocation = 'UNASSESSABLE'
    if all(z['support'] for z in views.values()):
        allocation = 'PAGE_ALLOCATION' if all(passes(z['forecasts'][k]['COMPARABLE']['contrasts'][c],.02)
            for z in views.values() for k in ('SHARED','SPLIT') for c in ('PAGE-BASE','PAGE-COMPANION')) else 'UNRESOLVED'
    membership = 'UNASSESSABLE'
    if all(z['membership_support'] for z in views.values()):
        membership = 'FAMILIARITY_SPLIT' if all(passes(z['calibration']['ALL']['split-shared'],.01)
            for z in views.values()) else 'UNRESOLVED'
    return dict(outcome=allocation,decision=dict(allocation=allocation,membership=membership),
                views=views,source_policy_counts=policy)


def qualify():
    matched.qualify()
    raw = [.1,.2,.7]
    for a in (False,True):
        for rate in (.02,.8):
            q = [rescale(p,.3,rate,j<2,a) for j,p in enumerate(raw)]
            assert abs(fsum(q)-1)<1e-14 and abs(fsum(q[:2])-rate)<1e-14
        assert rescale(.17,0.,0.,False,a)==rescale(.17,1.,1.,True,a)==.17
        assert offset({'g':[(.5,True),(.5,False)]},a)<1e-12
        assert offset({'g':[(.2,True)]},a)>0
        assert offset({'g':[(.8,False)]},a)<0



def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<240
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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in matched.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] and z['membership_support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['matched line holdout','finite mass rescaling and deterministic cells','off-fold calibration and audit','complete proper forecasts and membership support']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
