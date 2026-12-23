"""Minimize the two-form residual over disputed near relations exactly."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import fsum
from pathlib import Path
from types import SimpleNamespace
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2010 as control

base,page,encode,ref,markers=control.base,control.page,control.encode,control.ref,control.markers
roles=control.roles
SOURCE,VIEWS,Q=control.SOURCE,control.VIEWS,control.Q
A=Q**2
OUT='results/E2011'
REG='data/metadata/E2011_registration.json'
PROTOCOL='experiments/E2011_DISPUTED_EDIT_RELATION_ENVELOPE_PROTOCOL.md'
CODE='tools/E2011.py'
HARD_SECONDS=600
EMPTY=SimpleNamespace(edges=((),()),neighbors=({},{}))
LABELS=('TYPED','CANONICAL')


def edges(graphs):
    stocks=[]
    for key in LABELS:
        stocks.append({tuple(sorted(e)) for subset in graphs[key].edges for e in subset})
    a,b=stocks
    return [(e,3 if e in a and e in b else 1 if e in a else 2) for e in sorted(a|b)]


def observed_setup(rows,edge_index,audit):
    lines=defaultdict(lambda:defaultdict(Counter))
    for slot in rows:
        lines[slot.line][slot.cell[1]][slot.word]+=1
    if audit:
        observed=Counter()
        for a,b in combinations(lines.values(),2):
            for r,s in product(a,b):
                if r==s:
                    continue
                for u,n in a[r].items():
                    for v,k in b[s].items():
                        if u!=v and (pair:=tuple(sorted((u,v)))) in edge_index:
                            observed[pair]+=n*k
        return observed.__getitem__
    totals=defaultdict(Counter)
    by_word=defaultdict(dict)
    for line,table in lines.items():
        for r,stock in table.items():
            totals[r].update(stock)
            for w,n in stock.items():
                by_word[w].setdefault(line,Counter())[r]+=n
    def matched(pair):
        u,v=pair
        if u not in by_word or v not in by_word:
            return 0
        both=by_word[u].keys()&by_word[v].keys()
        return sum(totals[r][u]*totals[s][v]+totals[r][v]*totals[s][u]
                   -sum(by_word[u][l][r]*by_word[v][l][s]+by_word[v][l][r]*by_word[u][l][s] for l in both)
                   for r,s in combinations(sorted(totals),2))
    return matched


def bound_min(v,w,changes,audit):
    a=sum(min(0,d) for d,c in changes)
    b=sum(min(0,d+c) for d,c in changes)
    lower=min(v+a,v-w+b)
    if audit:
        witnesses=[]
        for cap_branch in (False,True):
            use=[(d,c) for d,c in changes if (d+c if cap_branch else d)<0]
            witnesses.append(v+sum(d for d,c in use)-max(0,w-sum(c for d,c in use)))
        assert lower==min(witnesses)
    return dict(negative_delta=a,negative_joint=b,branches=[v+a,v-w+b],minimum=lower)


def part(target,donors,fit,graph,edge_index,audit,budget):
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
    obs=observed_setup(target,edge_index,audit)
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
    limits=bound_min(v,w,changed,audit)
    original=[v+sums[j][2]-max(0,w-sums[j][3]) for j in (1,2)]
    assert min(original)>=limits['minimum']
    return out|dict(shared_core=v,cap_core=w,edge_counts=sums,
                    exact=[equality_obs,equality_iid,equality_common],endpoints=original,
                    edge_signature=signature.hexdigest(),limits=limits)


def summarise(ledger,view,owned):
    groups={}
    for g,pages in ledger.items():
        chosen=[r for p in pages.values() for r in p['parts'] if r['n']]
        n=sum(r['n'] for r in chosen)
        if not n:
            continue
        values=[sum(p['endpoints'][i] for p in chosen) for i in range(2)]
        minimum=sum(p['limits']['minimum'] for p in chosen)
        changed=sum(sum(p['edge_counts'][i][0] for i in (1,2)) for p in chosen)
        assert minimum<=min(values)
        rate=F(1000,n*A)
        groups[g]=dict(n=n,changed=changed,lower=str(rate*minimum),points=[str(rate*z) for z in values])
    s=dict(groups=len(groups),pairs=sum(r['n'] for r in groups.values()),
           changed_pairs=sum(r['changed'] for r in groups.values()),
           changed_groups=sum(r['changed']>0 for r in groups.values()))
    s['passes']=(s['groups']>=25 and s['pairs']>=5000 and s['changed_pairs']>=50 and s['changed_groups']>=15)
    if not owned:
        expected={'ZL_EVA':(30,30633,403,23),'IT_EVA':(42,220169,2341,38)}
        assert tuple(s.values())[:4]==expected[view]
        prior={'ZL_EVA':(3.937302352,15.635521512),'IT_EVA':(10.564379082,22.499873767)}
        point=[fsum(float(F(r['points'][i])) for r in groups.values())/len(groups) for i in range(2)]
        assert all(abs(x-y)<1e-8 for x,y in zip(point,prior[view],strict=True))
    return dict(groups=groups,support=s)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    result={}
    for view in VIEWS:
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,r in sorted(entries[view].items()):
            control.remember(zip(r['tokens'],r['units'],strict=True),canonical,inverse)
            pages[r['group']][r['page']].extend(ref.half.span(locus,r['tokens']))
        alphabet={u:chr(0xe000+k) for k,u in enumerate(sorted({c for w in canonical.values() for c in w}))}
        led,fitting={},{}
        for f in sorted({folds[g] for g in pages}):
            fit=ref.hidden.WidthFit([r for g,b in pages.items() if folds[g]!=f for p in b.values() for r in p])
            graphs,meta=control.graph_pair(fit.familiar,canonical,alphabet,audit)
            graph=edges(graphs)
            index={e for e,_ in graph}
            fitting[str(f)]=meta
            checkpoint(dict(view=view,stage='DISPUTED_GRAPHS',fold=f,**meta))
            for g,b in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                info=led[g]={}
                for p,all_rows in b.items():
                    frame=ref.parity.divide(all_rows,audit)
                    common=[[r for r in side if r.word in fit.familiar] for side in frame] if frame else []
                    info[p]=dict(parts=[part(x,common[1-i],fit,graph,index,audit,budget)
                        for i,x in enumerate(common)],original_slots=len(all_rows))
                checkpoint(dict(view=view,stage='EDGE_ENVELOPE',group=g,fold=f,pages=len(b)))
                budget()
        result[view]=summarise(led,view,owned)|dict(ledger=led,fits=fitting,
            mapping_sha=sha256(encode(sorted(canonical.items()))).hexdigest())
    if not owned:
        pages=[p for v in result.values() for b in v['ledger'].values() for p in b.values()]
        assert len(pages)==183 and sum(len(p['parts']) for p in pages)==252
    outcome='UNASSESSABLE'
    if all(v['support']['passes'] for v in result.values()):
        for j,view in enumerate(VIEWS):
            r=result[view]
            r['effect']=roles.statistic({g:[F(x['lower'])]*2 for g,x in r['groups'].items()},2011000+100*j,audit,1)
            r['points']=[fsum(float(F(x['points'][i])) for x in r['groups'].values())/len(r['groups'])
                         for i in range(2)]
        a,b=(result[view]['effect']['positive'] for view in VIEWS)
        outcome='BOTH_EXCLUDED' if a and b else 'ZL_EXCLUDED' if a else 'IT_EXCLUDED' if b else 'OPEN'
    return dict(outcome=outcome,views=result,source_policy_counts=policy,quanta=Q,protected_access=False)


def qualify():
    control.qualify()
    for v,w in ((9,7),(-7,11),(3,-8)):
        bag=[(-7,3),(-5,6),(4,7),(0,2),(-9,1)]
        for audit in (False,True):
            listed=[v+sum(d for take,(d,c) in zip(m,bag,strict=True) if take)
                -max(0,w-sum(c for take,(d,c) in zip(m,bag,strict=True) if take))
                for m in product((False,True),repeat=len(bag))]
            assert bound_min(v,w,bag,audit)['minimum']==min(listed)
            assert bound_min(v,w,[],audit)['minimum']==v-max(0,w)


def fixture():
    yield from control.fixture()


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
        checks=['two graph and bijection qualification', 'exact minima for both affine branches',
                'enumerated choice and no-edge cases', 'two full paired invented phases']))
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
