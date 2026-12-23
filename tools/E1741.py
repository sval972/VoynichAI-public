"""Compare matched same-page and companion-page complete word contexts."""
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
from tools import E1740 as prior

whole,familiar,base,page,edits,aligned,encode = (prior.whole,prior.familiar,prior.base,prior.page,
    prior.edits,prior.aligned,prior.encode)
SOURCE = prior.SOURCE
OUT = 'results/E1741'
REG = 'data/metadata/E1741_registration.json'
PROTOCOL = 'experiments/E1741_MATCHED_PAGE_CONTEXT_PROTOCOL.md'
CODE = 'tools/E1741.py'
MODES = ('BASE','PAGE','COMPANION')
WEIGHT = .10


def donor_identity(r):
    return r['page'],r['locus'],r['source_line_start'],r['i']


def select(source,n,locus,audit):
    key = lambda r:(sha256(encode([locus,donor_identity(r)])).digest(),donor_identity(r))
    if audit:
        candidates = [(key(r),r) for r in source]
        candidates.sort(key=lambda x:x[0])
        return [r for _,r in candidates[:n]]
    return sorted(source,key=key)[:n]


def cell_mass(f,role,c,novel):
    q = f['calibration'][role][c]['unseen']
    return f['cells'][role][c]['class_mass']*(q if novel else 1-q)


def context(r,pool,f,audit):
    p,g,l,role = (r[k] for k in ('page','group','locus','role'))
    result,receipt = {},[]
    union_base = [[],[]]
    union_mix = [[],[]]
    novel_total = fsum(cell_mass(f,role,c,True) for c in (0,1))
    for c in (0,1):
        for novel in (False,True):
            rows = pool[g,role,c,novel]
            a = [x for x in rows if x['page']==p and x['locus']!=l]
            b = [x for x in rows if x['page']!=p]
            n = min(64,len(a),len(b))
            if not n:
                receipt.append(dict(kind=c,novel=novel,available=[len(a),len(b)],count=0))
                continue
            a,b = (select(s,n,l,audit) for s in (a,b))
            assert all(x['locus']!=l and x['group']==g for x in (*a,*b))
            counts = [Counter(x['word'] for x in rs) for rs in (a,b)]
            assert all(h.total()==n for h in counts)
            union = counts[0].keys()|counts[1].keys()
            mass = cell_mass(f,role,c,novel)
            p_union = fsum(familiar.probabilities(f,dict(role=role,word=w,kind=whole.typed(w,audit)),audit)[0][3]
                           for w in sorted(union))
            assert 0<p_union<=mass+1e-12
            union_base[int(novel)].append(p_union)
            union_mix[int(novel)].append((1-WEIGHT)*p_union+WEIGHT*mass)
            result[c,novel] = counts,n,mass
            receipt.append(dict(kind=c,novel=novel,available=[sum(x['page']==p and x['locus']!=l for x in rows),sum(x['page']!=p for x in rows)],
                                count=n,donor_sha=[sha256(encode([donor_identity(x) for x in rs])).hexdigest() for rs in (a,b)],
                                union_types=len(union),base_union=p_union,allocated=WEIGHT*mass))
    diagnostics = dict(all_base=fsum(fsum(xs) for xs in union_base),all_mix=fsum(fsum(xs) for xs in union_mix),
                       novel_base=fsum(union_base[1])/novel_total,novel_mix=fsum(union_mix[1])/novel_total)
    return result,receipt,diagnostics


def summaries(groups,seed,audit):
    q = dict(words=sum(map(len,groups.values())),groups=len(groups),contrasts={})
    boot = base.reference_bootstrap if audit else base.bootstrap
    if not groups:
        return q
    for a,b in ((1,0),(2,0),(1,2),(2,1)):
        r = [dict(group=g,glyphs=len(rs),gain_bits=fsum(x[a]-x[b] for x in rs)) for g,rs in sorted(groups.items())]
        u = boot(r,seed)['summary']
        u['negative_groups'] = sum(x['gain_bits'] < -1e-10 for x in r)
        q['contrasts'][MODES[a]+'-'+MODES[b]] = u
    return q


def score(rows,fits,seed,audit,budget):
    pool = defaultdict(list)
    for r in rows:
        stock = fits[r['fold']]['stock']
        pool[r['group'],r['role'],int(bool(r['kind'])),r['word'] not in stock].append(r)
    cache,ledger,detail = {},[],[]
    panels = {k:defaultdict(list) for k in ('ALL','COMPARABLE','ACTIVE_CELL','NOVEL')}
    calibrate = {k:defaultdict(list) for k in ('ALL','NOVEL')}
    hits = Counter()
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        f = fits[r['fold']]
        w,g,role,l = (r[k] for k in ('word','group','role','locus'))
        ck = l,role
        if ck not in cache:
            table,receipt,diag = context(r,pool,f,audit)
            cache[ck] = table,diag
            detail.append(dict(locus=l,role=role,cells=receipt))
        table,diag = cache[ck]
        raw,novel = familiar.probabilities(f,r,audit)
        p = raw[3]
        active = table.get((int(bool(r['kind'])),novel))
        q = [p,p,p]
        matched = [False,False]
        if active:
            counts,n,mass = active
            q[1:] = [(1-WEIGHT)*p+WEIGHT*mass*h[w]/n for h in counts]
            matched = [w in h for h in counts]
        bits = [log2(x) for x in q]
        for k,allowed in zip(panels,(True,bool(table),bool(active),novel and bool(table)),strict=True):
            if allowed:
                panels[k][g].append(bits)
        if table:
            label = 'BOTH' if all(matched) else 'PAGE_ONLY' if matched[0] else 'COMPANION_ONLY' if matched[1] else 'NEITHER'
            hits[label] += 1
            calibrate['ALL'][g].append((int(any(matched)),diag['all_base'],diag['all_mix']))
            if novel:
                calibrate['NOVEL'][g].append((int(any(matched)),diag['novel_base'],diag['novel_mix']))
        ledger.append(dict(locus=l,index=r['i'],role=role,group=g,word_sha=edits.word_hash(w),probabilities=q,bits=bits,
                           context_cells=len(table),realized_active=bool(active),novel=novel,donor_hit=matched))
    calibration = {}
    for k,z in calibrate.items():
        if z:
            values = [[fsum(r[j] for r in rs)/len(rs) for j in range(3)] for rs in z.values()]
            calibration[k] = dict(zip(('observed','base','matched_mix'),[fsum(x)/len(values) for x in zip(*values,strict=True)],strict=True))
    return dict(forecasts={k:summaries(v,seed+j,audit) for j,(k,v) in enumerate(panels.items())},
                calibration=calibration,hits=dict(hits),ledger=ledger,contexts=detail)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = whole.project(recs,audit,budget)
        fits,training = {},{}
        for j in sorted({r['fold'] for r in rows}):
            budget()
            build = [r for r in rows if r['fold']!=j]
            assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==j})
            fits[j],training[str(j)] = prior.fit(build,audit,budget)
        z = score(rows,fits,1741000+100*i,audit,budget)
        a,b = (z['forecasts'][k] for k in ('COMPARABLE','ACTIVE_CELL'))
        z['support'] = a['words']>=500 and a['groups']>=20 and b['words']>=200 and b['groups']>=15
        views[v] = z | dict(training=training)
        checkpoint(dict(view=v,support=z['support'],words=len(rows)))
    supported = all(z['support'] for z in views.values())
    winner = [m for m,b in (('PAGE','COMPANION'),('COMPANION','PAGE')) if supported and all(
        all(t['mean']>.02 and t['low']>1e-10 for t in (z['forecasts']['COMPARABLE']['contrasts'][m+'-BASE'],
                z['forecasts']['COMPARABLE']['contrasts'][m+'-'+b])) for z in views.values())]
    status = winner[0]+'_ADVANTAGE' if winner else 'UNRESOLVED' if supported else 'UNASSESSABLE'
    return dict(outcome=status,decision=dict(context=status),views=views,source_policy_counts=policy)


def qualify():
    rows = [dict(page='P',locus=f'P.{j}',source_line_start=j,i=1,word='abcd') for j in range(1,6)]
    a = select(rows,3,'P.9',False)
    b = select(list(reversed(rows)),3,'P.9',True)
    assert a==b and len(a)==3
    changed = [r | {'word':'other'} for r in rows]
    assert list(map(donor_identity,a))==list(map(donor_identity,select(changed,3,'P.9',False)))
    raw = {'a':.04,'b':.10,'c':.16}
    for support in (Counter({'a':2,'b':1}),Counter({'b':2,'c':1})):
        q = {w:(1-WEIGHT)*p+WEIGHT*.30*support[w]/support.total() for w,p in raw.items()}
        assert abs(fsum(q.values())-.30)<1e-14


def fixture():
    layout = None
    for r,split,folds in whole.fixture():
        if layout is None:
            layout = {g:v | {'pages':[g+'r',g+'v']} for g,v in split.items()}
        g,j = r['folio_group'],r['source_line_start']
        face = 'rv'[j%2]
        yield r | {'locus_id':f'{g}{face}.{j}'},layout,folds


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
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] and z['calibration']['ALL']['base']>0 for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['donor counts and spelling-independent selection','exact calibrated mixture mass',
                'whole line excluded','full invented companion pages and audit']))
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
