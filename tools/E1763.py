"""Test role-neutral and role-sensitive copy rates with separate marginals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1762 as uniform

learned,aligned_scope,bound,matched = uniform.learned,uniform.aligned_scope,uniform.bound,uniform.matched
anchor_model,prior = aligned_scope.anchor_model,aligned_scope.prev
base,page,edits,aligned,encode = uniform.base,uniform.page,uniform.edits,uniform.aligned,uniform.encode
SOURCE = learned.SOURCE
OUT = 'results/E1763'
REG = 'data/metadata/E1763_registration.json'
PROTOCOL = 'experiments/E1763_CROSS_ROLE_COPY_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1763.py'
CAP,MARGIN,GUARD = .5,.002,1e-9
PANELS = ('SAME','CROSS')


def joint(p,q):
    words = p.keys()|q.keys()
    diagonal = {w:min(p.get(w,0),q.get(w,0)) for w in words}
    common = sum(diagonal.values())
    return {(x,y):int(x==y)*diagonal[x]+(
            (p.get(x,0)-diagonal[x])*(q.get(y,0)-diagonal[y])/(1-common) if common<1 else 0)
            for x,y in product(words,repeat=2)}


def project(rows,stock,sites,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,l = r['page'],r['locus']
        assert identity.setdefault(p,(r['group'],r['fold']))==(r['group'],r['fold'])
        if (l,r['i']) in sites and r['word'] in stock[r['fold']]:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][r['word']] += 1
    result = defaultdict(list)
    for p,lines in sorted(pages.items()):
        g,f = identity[p]
        rs = list(lines.values())
        z = prior.collision_counts(rs,audit,budget)
        for c in (0,1):
            n = sum(x[0] for k,x in z.items() if k[0]==c)
            if not n:
                continue
            sizes = [sum(r.total() for k,r in line.items() if k[1]==c) for line in rs]
            m = uniform.relaxed.geometry(sizes)[0]
            assert 0<sum(sizes)*m<=2*n
            for k,(pairs,hits) in sorted(z.items()):
                if pairs and k[0]==c:
                    result[g].append(dict(page=p,fold=f,cell=list(k),pairs=pairs,hits=hits,
                                          class_pairs=n,capacity=m))
    return dict(result)


def score(geometry,fits,stock,audit,budget):
    probabilities = {}
    for k,f in fits.items():
        budget()
        p = learned.marginal(f,stock[k],audit)
        probabilities[k] = {(c,a,b):prior.matched_probabilities(p[a,c],p[b,c],audit)
                            for c in (0,1) for a,b in product(bound.earlier.ROLES,repeat=2)
                            if a<=b and p[a,c] and p[b,c]}
    panels = {k:{} for k in PANELS}
    for g,rows in sorted(geometry.items()):
        for panel in PANELS:
            selected = [r for r in rows if (r['cell'][1]==r['cell'][2])==(panel=='SAME')]
            if not selected:
                continue
            n = sum(r['pairs'] for r in selected)
            h = sum(r['hits'] for r in selected)
            terms = [(r,probabilities[r['fold']][tuple(r['cell'])]) for r in selected]
            b = fsum(r['pairs']*p for r,(p,_) in terms)/n
            slope = fsum(r['pairs']*r['capacity']/r['class_pairs']*(q-p) for r,(p,q) in terms)/n
            panels[panel][g] = dict(pairs=n,hits=h,observed=h/n,base=b,slope=slope)
    return panels


def compare(panels,guard,audit):
    ranges = [anchor_model.interval(panels[k],CAP,MARGIN+guard) for k in PANELS]
    a,b = ranges
    if a is None or b is None:
        return dict(independent=False,neutral=None,separate=None)
    lo,hi = max(a[0],b[0]),min(a[1],b[1])
    neutral = [lo,hi] if lo<=hi else None
    if audit:
        assert (neutral is not None)==any(a[0]<=z<=a[1] and b[0]<=z<=b[1] for z in (*a,*b))
    return dict(independent=a[0]==b[0]==0.,neutral=neutral,separate=ranges)


def evaluate(raw,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fits,training = {},{}
    for v,rs in rows.items():
        fits[v],training[v] = {},{}
        for k in sorted({r['fold'] for r in rs}):
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in rs if r['fold']==k}&{r['group'] for r in build})
            fits[v][k],training[v][str(k)] = matched.prior.fit(build,audit,budget)
    stock = {k:set.intersection(*(f[k]['stock'] for f in fits.values())) for k in next(iter(fits.values()))}
    views,signatures = {},[]
    for v,rs in rows.items():
        geometry = project(rs,stock,sites[v],audit,budget)
        signatures.append(geometry)
        data = score(geometry,fits[v],stock,audit,budget)
        counts = {k:dict(groups=len(p),pairs=sum(r['pairs'] for r in p.values()),hits=sum(r['hits'] for r in p.values()))
                  for k,p in data.items()}
        support = all(p['groups']>=20 and p['pairs']>=5000 and p['hits']>=50 for p in counts.values())
        views[v] = dict(support=support,counts=counts,group_table=data,training=training[v])
        checkpoint(dict(view=v,support=support,counts=counts))
    assert signatures[0]==signatures[1]
    outcome,regions = 'UNASSESSABLE',{}
    if all(z['support'] for z in views.values()):
        scopes = {}
        for v,z in views.items():
            for loo in (False,True):
                scopes[v+('_LOO' if loo else '')] = {k:anchor_model.scenarios(rs,loo) for k,rs in z['group_table'].items()}
        for suffix in ('','_LOO'):
            scopes['COMMON'+suffix] = {k:[r for v in views for r in scopes[v+suffix][k]] for k in PANELS}
        for s,p in scopes.items():
            x,y,z = [compare(p,g,audit) for g in (-GUARD,0.,GUARD)]
            stable = all((x[k] is not None)==(z[k] is not None) for k in ('neutral','separate'))
            stable = stable and x['independent']==z['independent']
            regions[s] = y | dict(stable=stable)
        outcome = 'NUMERIC_BOUNDARY_UNRESOLVED'
        if all(r['stable'] for r in regions.values()):
            if regions['COMMON_LOO']['neutral'] is not None:
                outcome = 'COMMON_NEUTRAL_ROBUST'
            elif regions['COMMON_LOO']['separate'] is not None:
                outcome = 'COMMON_ROLE_SENSITIVE_ROBUST'
            elif regions['COMMON']['separate'] is not None:
                outcome = 'COMMON_POINT_ONLY'
            elif all(regions[v]['separate'] is not None for v in views):
                outcome = 'SEPARATE_VIEWS_ONLY'
            else:
                outcome = 'COPY_FAMILY_INADEQUATE'
    return dict(outcome=outcome,decision=dict(role_copy=outcome),views=views,regions=regions,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    uniform.qualify()
    p,q = {'a':F(4,5),'b':F(1,5)},{'a':F(3,10),'b':F(7,10)}
    z = joint(p,q)
    assert sum(z[w,w] for w in p)==F(1,2)
    assert all(sum(z[w,x] for x in q)==p[w] for w in p)
    assert all(sum(z[x,w] for x in p)==q[w] for w in q)
    x = {'SAME':[[.04,.01,.20]],'CROSS':[[.025,.01,.05]]}
    y = compare(x,0.,True)
    assert y['separate'] and y['neutral'] is None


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
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['maximal coupling exact row and column marginals','neutral versus separate interval known answer','common aligned role counts','full invented audit']))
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
