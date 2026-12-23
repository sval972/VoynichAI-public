"""Measure complete-word allocation by distance within a page."""
from collections import Counter, defaultdict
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
from tools import E1741 as matched

base,page,edits,aligned,encode = matched.base,matched.page,matched.edits,matched.aligned,matched.encode
SOURCE = matched.SOURCE
OUT = 'results/E1744'
REG = 'data/metadata/E1744_registration.json'
PROTOCOL = 'experiments/E1744_NEAR_FAR_LINE_ALLOCATION_PROTOCOL.md'
CODE = 'tools/E1744.py'
MODES = ('NEAR','FAR','FLAT')
WEIGHT = matched.WEIGHT
CAP = 16


def rank_lines(rows):
    pages = defaultdict(dict)
    for r in rows:
        p,l,s = (r[k] for k in ('page','locus','source_line_start'))
        assert pages[p].setdefault(l,s)==s
    assert all(len(set(v.values()))==len(v) for v in pages.values())
    return {l:i for v in pages.values() for i,l in enumerate(sorted(v,key=v.get))}


def donors(target,pool,ranks,audit):
    l = target['locus']
    out = [[],[]]
    budgets = []
    for side in (-1,1):
        if audit:
            near = [r for r in pool if 1<=side*(ranks[r['locus']]-ranks[l])<=2]
            far = [r for r in pool if side*(ranks[r['locus']]-ranks[l])>=3]
        else:
            near,far = [],[]
            for r in pool:
                distance = side*(ranks[r['locus']]-ranks[l])
                if distance>0:
                    (near if distance<=2 else far).append(r)
        n = min(CAP,len(near),len(far))
        budgets.append((len(near),len(far),n))
        for dest,candidates in zip(out,(near,far),strict=True):
            dest.extend(matched.select(candidates,n,l,audit))
    assert all(r['locus']!=l and r['page']==target['page'] for xs in out for r in xs)
    assert len(out[0])==len(out[1])==sum(b[2] for b in budgets)
    return out,budgets


def probabilities(p,word,mass,h,size,audit):
    near,far = [(1-WEIGHT)*p+WEIGHT*mass*c[word]/size for c in h]
    if audit:
        flat = (1-WEIGHT)*p+WEIGHT*mass*(h[0][word]+h[1][word])/(2*size)
    else:
        flat = (near+far)/2
    return near,far,flat


def summaries(groups,seed,audit):
    q = dict(words=sum(map(len,groups.values())),groups=len(groups),contrasts={})
    boot = base.reference_bootstrap if audit else base.bootstrap
    if not groups:
        return q
    for a,b in ((0,1),(0,2),(1,0),(1,2),(2,0),(2,1)):
        r = [dict(group=g,glyphs=len(xs),gain_bits=fsum(x[a]-x[b] for x in xs)) for g,xs in sorted(groups.items())]
        t = boot(r,seed)['summary']
        t['negative_groups'] = sum(x['gain_bits'] < -1e-10 for x in r)
        q['contrasts'][MODES[a]+'-'+MODES[b]] = t
    return q


def score(rows,fits,seed,audit,budget):
    ranks = rank_lines(rows)
    pool,cache = defaultdict(list),{}
    panels = {k:defaultdict(list) for k in ('COMPARABLE','HIT','NOVEL','ACTIVE')}
    ledger,contexts = [],[]
    for r in rows:
        stock = fits[r['fold']]['stock']
        pool[r['page'],r['role'],int(bool(r['kind'])),r['word'] not in stock].append(r)
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        f = fits[r['fold']]
        p,g,l,role,w = (r[k] for k in ('page','group','locus','role','word'))
        key = l,role
        if key not in cache:
            cells,detail = {},[]
            for c in (0,1):
                for n in (False,True):
                    rs,b = donors(r,pool[p,role,c,n],ranks,audit)
                    size = len(rs[0])
                    ds = [sorted(map(matched.donor_identity,xs)) for xs in rs]
                    detail.append(dict(kind=c,novel=n,budgets=b,count=size,sha=[sha256(encode(x)).hexdigest() for x in ds]))
                    if size:
                        cells[c,n] = [Counter(x['word'] for x in xs) for xs in rs],size
            cache[key] = cells
            contexts.append(dict(locus=l,role=role,rank=ranks[l],cells=detail))
        cells = cache[key]
        if not cells:
            continue
        raw,novel = matched.familiar.probabilities(f,r,audit)
        c = int(bool(r['kind']))
        active = cells.get((c,novel))
        value = [raw[3]]*3
        hit = [False,False]
        if active:
            h,size = active
            mass = matched.cell_mass(f,role,c,novel)
            value = probabilities(raw[3],w,mass,h,size,audit)
            hit = [w in x for x in h]
        bits = [log2(x) for x in value]
        assert any(hit) or max(bits)-min(bits)<1e-10
        for k,take in zip(panels,(True,any(hit),novel,bool(active)),strict=True):
            if take:
                panels[k][g].append(bits)
        ledger.append(dict(group=g,locus=l,index=r['i'],role=role,active=bool(active),novel=novel,hit=hit,bits=bits))
    z = {k:summaries(v,seed+i,audit) for i,(k,v) in enumerate(panels.items())}
    a,h = z['COMPARABLE'],z['HIT']
    return dict(support=a['words']>=500 and a['groups']>=20 and h['words']>=150 and h['groups']>=15,
                forecasts=z,contexts=contexts,ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        fits,training = {},{}
        for k in sorted({r['fold'] for r in rows}):
            train = [r for r in rows if r['fold']!=k]
            assert not ({r['group'] for r in train}&{r['group'] for r in rows if r['fold']==k})
            fits[k],training[str(k)] = matched.prior.fit(train,audit,budget)
        z = score(rows,fits,1744000+100*i,audit,budget)
        views[v] = z | dict(training=training)
        checkpoint(dict(view=v,support=z['support'],comparable=len(z['ledger'])))
    outcome = 'UNASSESSABLE'
    if all(z['support'] for z in views.values()):
        outcome = 'UNRESOLVED'
        for mode in MODES:
            contrasts = [z['forecasts']['COMPARABLE']['contrasts'][mode+'-'+other]
                         for other in MODES if mode!=other for z in views.values()]
            if all(t['mean']>.015 and t['low']>1e-10 for t in contrasts):
                outcome = mode+'_ADVANTAGE'
    return dict(outcome=outcome,decision=dict(line_distance=outcome),views=views,source_policy_counts=policy)


def qualify():
    matched.qualify()
    rows = [dict(page='P',locus=f'P.{j}',source_line_start=j,i=1,word='ab') for j in range(11)]
    ranks = rank_lines(rows)
    target = rows[5]
    a,b = donors(target,rows,ranks,False)
    assert (a,b)==donors(target,list(reversed(rows)),ranks,True)
    d,_ = donors(target,rows,{k:-v for k,v in ranks.items()},False)
    assert [set(map(matched.donor_identity,x)) for x in d]==[set(map(matched.donor_identity,x)) for x in a]
    assert b==[(2,3,2),(2,3,2)]
    assert {r['locus'] for r in a[0]}=={'P.3','P.4','P.6','P.7'}
    weights = {'ab':.02,'cd':.08,'ef':.2}
    h = [Counter(ab=2),Counter(cd=2)]
    for audit in (False,True):
        table = [probabilities(p,w,.3,h,2,audit) for w,p in weights.items()]
        assert all(abs(fsum(xs)-.3)<1e-14 for xs in zip(*table,strict=True))
        assert max(fsum(xs) for xs in zip(*table[:2],strict=True))-min(fsum(xs) for xs in zip(*table[:2],strict=True))<1e-14
        assert table[0][0]>table[0][2]>table[0][1]
        h0 = [Counter(ab=2),Counter(ab=2)]
        assert len(set(probabilities(.02,'ab',.3,h0,2,audit)))==1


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
    assert all(z['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['separate side budgets and order reversal invariance','known answer and stationary null','complete and union normalization','full invented forecast and audit']))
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
