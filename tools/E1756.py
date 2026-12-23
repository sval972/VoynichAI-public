"""Separate common-stock and exact-slot effects in shared anchor capacity."""
from collections import Counter, defaultdict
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
from tools import E1755 as anchor_model

prev = anchor_model.previous
bound,matched = anchor_model.bound,anchor_model.matched
base,page,edits,aligned,encode = anchor_model.base,anchor_model.page,anchor_model.edits,anchor_model.aligned,anchor_model.encode
SOURCE = anchor_model.SOURCE
OUT = 'results/E1756'
REG = 'data/metadata/E1756_registration.json'
PROTOCOL = 'experiments/E1756_ALIGNED_PAGE_ANCHOR_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1756.py'
STAGES = ('COMMON_STOCK','ALIGNED')
PANELS = anchor_model.PANELS


def match_slots(rows,lineage):
    order = tuple(edits.VIEWS)
    index = {v:{(r['locus'],r['i']):r for r in rows[v]} for v in order}
    selected = {v:set() for v in order}
    identities = []
    for l in lineage['receipts']:
        for i,j,h,k,_,_ in l['matched']:
            a,b = [(l['locus'],n) for n in (i,j)]
            r,s = index[order[0]][a],index[order[1]][b]
            assert all(r[z]==s[z] for z in ('page','group','fold'))
            if h!=k or r['word']!=s['word'] or r['role']!=s['role']:
                continue
            assert h==edits.word_hash(r['word']) and r['kind']==s['kind']
            selected[order[0]].add(a)
            selected[order[1]].add(b)
            identities.append(dict(locus=a[0],indices=[i,j],group=r['group'],role=r['role'],word_sha=h))
    assert all(len(s)==len(identities) for s in selected.values())
    return selected,identities


def restrict(p,stock):
    q = {w:p[w] for w in sorted(p.keys()&stock)}
    mass = fsum(q.values())
    return {w:z/mass for w,z in q.items()},mass


def prepare(fits,audit,budget):
    roles = bound.earlier.ROLES
    stock = {k:set.intersection(*(z[k]['stock'] for z in fits.values())) for k in next(iter(fits.values()))}
    result = {}
    for v,f in fits.items():
        result[v] = {}
        for k,t in f.items():
            original = bound.prepare(t,audit,budget)[0]
            laws,amounts = {},{}
            for c in (0,1):
                for role in roles:
                    laws[role,c],amounts[role,c] = restrict(original[role,c],stock[k])
            if not all(laws.values()):
                return None,stock
            probs,cells = {},{}
            for c in (0,1):
                beta,dispersion,r = anchor_model.anchor([laws[a,c] for a in roles],audit)
                cells[str(c)] = dict(cap=beta,dispersion=dispersion,types=len(r),
                    marginal_retained={a:amounts[a,c] for a in roles},common_sha=sha256(encode(sorted(r))).hexdigest())
                for a,b in product(roles,repeat=2):
                    if a<=b:
                        probs[c,a,b] = prev.matched_probabilities(laws[a,c],laws[b,c],audit)[0]
            result[v][k] = cells,probs
    return result,stock


def counts(rows,stock,selected,audit,budget):
    pages,identity = defaultdict(dict),{}
    retained = 0
    for r in rows:
        p,l,i,w = (r[k] for k in ('page','locus','i','word'))
        assert identity.setdefault(p,(r['group'],r['fold']))==(r['group'],r['fold'])
        line = pages[p].setdefault(l,defaultdict(Counter))
        if w in stock[r['fold']] and (selected is None or (l,i) in selected):
            line[r['role'],int(bool(r['kind']))][w] += 1
            retained += 1
    groups,folds = defaultdict(lambda:defaultdict(lambda:[0,0])),{}
    for p,lines in pages.items():
        g,k = identity[p]
        assert folds.setdefault(g,k)==k
        for c,(n,h) in prev.collision_counts(list(lines.values()),audit,budget).items():
            groups[g][c][0] += n
            groups[g][c][1] += h
    return dict(groups),folds,retained


def moments(groups,folds,ready):
    z = {k:{} for k in PANELS}
    for g,rows in sorted(groups.items()):
        cells,prob = ready[folds[g]]
        for k in PANELS:
            cell = [(c,n,h) for c,(n,h) in sorted(rows.items()) if n and (c[1]==c[2])==(k=='SAME')]
            if not cell:
                continue
            n = sum(r[1] for r in cell)
            h = sum(r[2] for r in cell)
            z[k][g] = dict(pairs=n,hits=h,observed=h/n,
                base=fsum(prob[c]*p for c,p,_ in cell)/n,
                slope=fsum(cells[str(c[0])]['dispersion']*p for c,p,_ in cell)/n)
    return z


def verdict(tables,cap,audit,budget):
    scopes = {}
    for name,rows in tables.items():
        scopes[name] = {k:anchor_model.scenarios(z,False) for k,z in rows.items()}
        scopes[name+'_LOO'] = {k:anchor_model.scenarios(z,True) for k,z in rows.items()}
    for label in ('COMMON','COMMON_LOO'):
        scopes[label] = {k:[r for name in tables for r in scopes[name+('_LOO' if label.endswith('LOO') else '')][k]]
                         for k in PANELS}
    a = anchor_model.regions(scopes,cap**2,audit,budget)
    if not all(x['stable'] for q in a.values() for x in q.values()):
        status = 'NUMERIC_BOUNDARY_UNRESOLVED'
    elif a['COMMON_LOO']['SHARED_ONLY']['feasible']:
        status = 'SHARED_ROBUST'
    elif a['COMMON_LOO']['MIXED']['feasible']:
        status = 'MIXED_ROBUST'
    elif a['COMMON']['MIXED']['feasible']:
        status = 'COMMON_POINT_ONLY'
    else:
        status = 'COMMON_INFEASIBLE'
    return status,a


def evaluate(raw,split,fold_map,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,fold_map,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(aligned='UNASSESSABLE_ALIGNMENT'),
                    alignment=lineage,views={},source_policy_counts=policy)
    sites,identities = match_slots(rows,lineage)
    fits,training = {},{}
    for v,rs in rows.items():
        fits[v],training[v] = {},{}
        for k in sorted({r['fold'] for r in rs}):
            train = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in rs if r['fold']==k}&{r['group'] for r in train})
            fits[v][k],training[v][str(k)] = matched.prior.fit(train,audit,budget)
    model,stock = prepare(fits,audit,budget)
    if model is None:
        return dict(outcome='UNASSESSABLE_COMMON_STOCK',decision=dict(aligned='UNASSESSABLE_COMMON_STOCK'),
                    alignment=lineage,views={},source_policy_counts=policy)
    cap = min(r['cap'] for z in model.values() for p,_ in z.values() for r in p.values())
    studies,views = {},{v:dict(training=training[v],stages={}) for v in rows}
    for stage in STAGES:
        tables,sigs = {},[]
        for v,rs in rows.items():
            g,f,n = counts(rs,stock,sites[v] if stage=='ALIGNED' else None,audit,budget)
            tables[v] = moments(g,f,model[v])
            sigs.append(dict(groups=g,retained=n))
            support = {k:dict(groups=len(p),pairs=sum(z['pairs'] for z in p.values()),hits=sum(z['hits'] for z in p.values()))
                       for k,p in tables[v].items()}
            views[v]['stages'][stage] = dict(retained=n,support=support,group_table=tables[v])
        if stage=='ALIGNED':
            assert sigs[0]==sigs[1]
        available = all(q['groups']>=20 and q['pairs']>=5000 and q['hits']>=50
                        for z in views.values() for q in z['stages'][stage]['support'].values())
        state,a = verdict(tables,cap,audit,budget) if available else ('UNASSESSABLE',{})
        studies[stage] = dict(outcome=state,regions=a)
        checkpoint(dict(stage=stage,outcome=state))
    return dict(outcome=studies['ALIGNED']['outcome'],decision={k:v['outcome'] for k,v in studies.items()},
        views=views,stages=studies,global_anchor_cap=cap,alignment=lineage,agreed_role_slots=identities,
        shared_stock={str(k):dict(types=len(s),sha=sha256(encode(sorted(map(edits.word_hash,s)))).hexdigest()) for k,s in stock.items()},
        source_policy_counts=policy)


def qualify():
    anchor_model.qualify()
    p,n = restrict({'a':.1,'b':.3,'c':.6},{'a','b'})
    assert abs(p['a']-.25)<1e-14 and abs(p['b']-.75)<1e-14 and n==.4
    q,_ = restrict({'a':.1},set())
    assert q=={}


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
    assert r['alignment']['passes'] and r['agreed_role_slots'] and all(s['outcome']!='UNASSESSABLE' for s in r['stages'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['common-stock conditioning and empty support','guaranteed exact slot alignment and role match','identical aligned count signature','full invented two-stage feasibility and audit']))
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
