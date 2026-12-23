"""Optimize one consistent near relation at every physical-group resample."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum,lcm
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2010 as control, E2011 as prior

base,page,encode,ref,markers=prior.base,prior.page,prior.encode,prior.ref,prior.markers
roles=prior.roles
SOURCE,VIEWS,Q,A,EMPTY=prior.SOURCE,prior.VIEWS,prior.Q,prior.A,prior.EMPTY
OUT='results/E2012'
REG='data/metadata/E2012_registration.json'
PROTOCOL='experiments/E2012_CONSISTENT_EDIT_RELATION_ENVELOPE_PROTOCOL.md'
CODE='tools/E2012.py'
HARD_SECONDS=600
DRAWS=2000


def optimize(base,mixed,counts,audit):
    origin=sum(m*v for m,v in zip(counts,base,strict=True))
    if audit:
        for edge in mixed:
            choice=sum(counts[i]*d for i,d in edge)
            if choice<0:
                origin+=choice
        return origin
    return origin+sum(min(0,sum(counts[i]*d for i,d in edge)) for edge in mixed)


def vector_problem(rows,contributions):
    keys=sorted(rows)
    n=len(keys)
    den=lcm(*(rows[g]['n'] for g in keys))
    scale=[den//rows[g]['n'] for g in keys]
    base=[rows[g]['v']*z for g,z in zip(keys,scale,strict=True)]
    by_edge=defaultdict(list)
    for i,(g,z) in enumerate(zip(keys,scale,strict=True)):
        for e,d in sorted(contributions[g].items()):
            if d:
                by_edge[e].append((i,d*z))
    mixed=[]
    always=never=0
    digest=sha256()
    for e,sparse in sorted(by_edge.items()):
        digest.update(encode([e,sparse]))
        lo=min(p for _,p in sparse)
        hi=max(p for _,p in sparse)
        if hi<=0:
            always+=1
            for i,p in sparse:
                base[i]+=p
        elif lo>=0:
            never+=1
        else:
            mixed.append(sparse)
    info=dict(groups=keys,denominator=den,all_nonpositive=always,all_nonnegative=never,
              mixed=len(mixed),edge_digest=digest.hexdigest())
    return info,base,mixed,scale


def solve(rows,coefficients,seed,audit,budget,checkpoint):
    info,base,mixed,scale=vector_problem(rows,coefficients)
    keys=info['groups']
    n=len(keys)
    den=info['denominator']
    scalar=lambda x,k: F(1000*x,den*A*k)
    left=[rows[g]['lower']*z for g,z in zip(keys,scale,strict=True)]
    endpoint_sets=[[rows[g]['points'][i]*z for g,z in zip(keys,scale,strict=True)] for i in (0,1)]
    def score(counts):
        lower=optimize(base,mixed,counts,audit)
        assert sum(c*x for c,x in zip(counts,left,strict=True))<=lower
        assert all(lower<=sum(c*x for c,x in zip(counts,end,strict=True)) for end in endpoint_sets)
        return lower
    full=score([1]*n)
    omissions=[score([int(i!=j) for i in range(n)]) for j in range(n)]
    rng=Random(seed)
    draws=[]
    for i in range(DRAWS):
        if audit:
            choice=[int(rng.random()*n) for _ in range(n)]
        else:
            choice=rng.choices(range(n),k=n)
        tally=Counter(choice)
        draws.append(score([tally[i] for i in range(n)]))
        if i%100==99:
            checkpoint(dict(stage='CONSISTENT_RESAMPLE',seed=seed,draws=i+1))
            budget()
    s=sorted(draws)
    mean=scalar(full,n)
    lo,hi=(scalar(s[i],n) for i in (50,1949))
    d=[scalar(t,n-1) for t in (min(omissions),max(omissions))]
    gains=[scalar(sum(end),n) for end in endpoint_sets]
    local=scalar(sum(left),n)
    out=dict(mean=float(mean),range=[float(lo),float(hi)],deletion=list(map(float,d)),
             positive=min(mean,*d)>1 and lo>0,per_part_floor=float(local),points=list(map(float,gains)),
             gain_over_parts=float(mean-local))
    return info|dict(effect=out,full=full,omissions=omissions,draws=draws)


def summary(ledger,view,owned):
    groups={}
    for g,pages in ledger.items():
        parts=[r for p in pages.values() for r in p['parts'] if r['n']]
        n=sum(p['n'] for p in parts)
        if n:
            groups[g]=dict(n=n,v=sum(p['shared_core'] for p in parts),
                lower=sum(p['limits']['minimum'] for p in parts),
                points=[sum(p['endpoints'][i] for p in parts) for i in range(2)],
                changed=sum(sum(p['edge_counts'][i][0] for i in (1,2)) for p in parts))
    s=dict(groups=len(groups),pairs=sum(r['n'] for r in groups.values()),
           changed_pairs=sum(r['changed'] for r in groups.values()),
           changed_groups=sum(r['changed']>0 for r in groups.values()))
    s['passes']=s['groups']>=25 and s['pairs']>=5000 and s['changed_pairs']>=50 and s['changed_groups']>=15
    if not owned:
        expected={'ZL_EVA':(30,30633,403,23),'IT_EVA':(42,220169,2341,38)}
        assert tuple(s.values())[:4]==expected[view]
        benchmark={'ZL_EVA':(-3.348193376,3.937302352,15.635521512),
                   'IT_EVA':(3.295224037,10.564379082,22.499873767)}
        vectors=[(F(1000*r['lower'],A*r['n']),*(F(1000*p,A*r['n']) for p in r['points'])) for r in groups.values()]
        assert all(abs(fsum(map(float,a))/len(groups)-b)<1e-8
                   for a,b in zip(zip(*vectors,strict=True),benchmark[view],strict=True))
    return dict(groups=groups,support=s)


def qualify():
    prior.qualify()
    rows={'g1':dict(n=2,v=11,lower=-9,points=[99,99]),
          'g2':dict(n=3,v=13,lower=-7,points=[99,99]),
          'g3':dict(n=5,v=1,lower=-5,points=[99,99])}
    edges={'g1':{'mixed':5,'negative':-3,'positive':2,'other':-7},
           'g2':{'mixed':-10,'negative':-1},'g3':{'other':3,'positive':1}}
    plan,base,mixed,scale=vector_problem(rows,edges)
    assert (plan['all_nonpositive'],plan['all_nonnegative'],plan['mixed'])==(1,1,2)
    names=sorted({e for v in edges.values() for e in v})
    for counts in product(range(3),repeat=len(rows)):
        actual=min(sum(counts[i]*scale[i]*(rows[g]['v']+sum(edges[g].get(e,0)
                   for e,on in zip(names,bits,strict=True) if on)) for i,g in enumerate(sorted(rows)))
                   for bits in product((False,True),repeat=len(names)))
        for audit in (False,True):
            assert optimize(base,mixed,counts,audit)==actual


def fixture():
    letters='abcdefghijklmnopqrstuvwxyz'
    table={c:'123456789abcdefghijklmnopqrstuvwxyz'[i] for i,c in enumerate(list(letters)+['ckh','ch','sh'])}
    for row,split,folds in control.fixture():
        words=list(row['tokens'])
        idx=int(row['locus_id'].rsplit('.',1)[1])
        leaf=int(row['folio_group'][1:])
        for j in (0,2,4,6):
            if j in (2,4) or (idx+leaf)%4:
                words[j]='aa'+letters[(idx+leaf+j)%10]+'a'
        rendered=[control.codes(w,table) for w in words]
        units=[['A'+c for _,_,c in seq] for seq in rendered]
        spans=[[dict(start=a,end=b,code='A'+c,rule_line=1) for a,b,c in seq] for seq in rendered]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def part(target,donors,fit,graph,edge_index,audit,budget,coefficients):
    exact={r:x for r,x in roles.role_counts(target,EMPTY,audit).items() if r[0]!=r[1]}
    n=sum(x[0] for x in exact.values())
    out=dict(n=n,familiar=len(target),
             geometry_sha=sha256(encode([(x.line,x.index,x.cell[1]) for x in target])).hexdigest())
    if not n:
        return out
    present=sorted({p.cell[1] for p in target})
    q=ref.local_profiles(donors,fit,present,audit)
    laws={r:control.bound.fitpack.integer_law(p,audit) for r,p in q.items()}
    common={w:min(p[w] for p in laws.values()) for w in fit.familiar}
    packs=[(q,laws[a],laws[b]) for (a,b),(q,*_) in exact.items()]
    equality_obs=sum(z[1] for z in exact.values())
    equality_iid=sum(count*sum(a[u]*b[u] for u in a) for count,a,b in packs)
    equality_common=n*sum(m*m for m in common.values())
    obs=prior.observed_setup(target,edge_index,audit)
    sums={j:[0,0,0,0] for j in (1,2,3)}
    changed=[]
    signature=sha256()
    for e,j in graph:
        a,b=e
        seen=obs(e)
        iid=sum(count*(left[a]*right[b]+left[b]*right[a]) for count,left,right in packs)
        cap=n*2*common[a]*common[b]
        d=seen*A-iid
        if j!=3:
            changed.append((d,cap))
            coefficients[e]+=d
        row=sums[j]
        row[0]+=seen
        row[1]+=iid
        row[2]+=d
        row[3]+=cap
        signature.update(encode([e,j,seen,iid,cap]))
    budget()
    assert equality_obs+sum(v[0] for v in sums.values())<=n
    v=sums[3][2]-(equality_obs*A-equality_iid)
    w=equality_common-sums[3][3]
    assert w<=0, "shared-edge favorable cap became positive"
    limits=prior.bound_min(v,w,changed,audit)
    original=[v+sums[j][2]-max(0,w-sums[j][3]) for j in (1,2)]
    assert min(original)>=limits['minimum']
    return out|dict(shared_core=v,cap_core=w,edge_counts=sums,
                    exact=[equality_obs,equality_iid,equality_common],endpoints=original,
                    edge_signature=signature.hexdigest(),limits=limits)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    result={}
    by_view={}
    for view in VIEWS:
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,r in sorted(entries[view].items()):
            control.remember(zip(r['tokens'],r['units'],strict=True),canonical,inverse)
            pages[r['group']][r['page']].extend(ref.half.span(locus,r['tokens']))
        alphabet={u:chr(0xe000+k) for k,u in enumerate(sorted({c for w in canonical.values() for c in w}))}
        led,fitting,coeff={}, {}, {}
        for f in sorted({folds[g] for g in pages}):
            fit=ref.hidden.WidthFit([r for g,b in pages.items() if folds[g]!=f for p in b.values() for r in p])
            graphs,meta=control.graph_pair(fit.familiar,canonical,alphabet,audit)
            graph=prior.edges(graphs)
            index={e for e,_ in graph}
            fitting[str(f)]=meta
            checkpoint(dict(view=view,stage='DISPUTED_GRAPHS',fold=f,**meta))
            for g,b in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                info=led[g]={}
                coeff[g]=Counter()
                for p,all_rows in b.items():
                    frame=ref.parity.divide(all_rows,audit)
                    common=[[r for r in side if r.word in fit.familiar] for side in frame] if frame else []
                    info[p]=dict(parts=[part(x,common[1-i],fit,graph,index,audit,budget,coeff[g])
                        for i,x in enumerate(common)],original_slots=len(all_rows))
                checkpoint(dict(view=view,stage='EDGE_ENVELOPE',group=g,fold=f,pages=len(b)))
                budget()
        by_view[view]=coeff
        result[view]=summary(led,view,owned)|dict(ledger=led,fits=fitting,
            mapping_sha=sha256(encode(sorted(canonical.items()))).hexdigest())
    if not owned:
        pages=[p for v in result.values() for b in v['ledger'].values() for p in b.values()]
        assert len(pages)==183 and sum(len(p['parts']) for p in pages)==252
    outcome='UNASSESSABLE'
    if all(v['support']['passes'] for v in result.values()):
        for j,view in enumerate(VIEWS):
            r=result[view]
            r['optimization']=solve(r['groups'],by_view[view],2012000+100*j,audit,budget,checkpoint)
        a,b=(result[view]['optimization']['effect']['positive'] for view in VIEWS)
        outcome='BOTH_EXCLUDED' if a and b else 'ZL_EXCLUDED' if a else 'IT_EXCLUDED' if b else 'OPEN'
    return dict(outcome=outcome,views=result,source_policy_counts=policy,quanta=Q,protected_access=False)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=HARD_SECONDS:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
        assert not result['protected_access']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['enumerated whole-view edge selections', 'mixed and fixed signed columns',
                'two exact full-size resampling pipelines', 'native zero-cap branch qualification']))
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
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
