"""Bound arbitrary independent-position families by complete grid or cube support."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1817 as prior

outer = prior.outer
base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,bound,units = prior.matched,prior.bound,prior.units
RUNTIME = prior.RUNTIME
ARCHIVE = 'results/E1817/producer.json.gz'
ARCHIVE_SHA = '80b28fa311068ecc091d2c281cacd3b69bc78fe043c7764cd1aad0a0829120e8'
SOURCE = outer.SOURCE|{ARCHIVE:ARCHIVE_SHA}
OUT = 'results/E1818'
REG = 'data/metadata/E1818_registration.json'
PROTOCOL = 'experiments/E1818_ARBITRARY_POSITION_PRODUCT_SUPPORT_PROTOCOL.md'
CODE = 'tools/E1818.py'


def cubes(forms,audit,budget):
    buckets = defaultdict(lambda:defaultdict(dict))
    for n,(w,z) in enumerate(sorted(forms.items())):
        if n%128==0:
            budget()
        for i,j,k in combinations(range(len(z)),3):
            if audit:
                rest = tuple(a for t,a in enumerate(z) if t not in (i,j,k))
                buckets[i,j,k,rest][z[k]][z[j],z[i]] = w
            else:
                rest = z[:i]+z[i+1:j]+z[j+1:k]+z[k+1:]
                buckets[i,j,k,rest][z[i]][z[j],z[k]] = w
    found = set()
    for n,table in enumerate(buckets.values()):
        if n%128==0:
            budget()
        rows = [r for r in table.values() if len(r)>=4]
        for a,b in combinations(rows,2):
            common = a.keys()&b.keys()
            if len(common)<4:
                continue
            if audit:
                for (p,q),(r,s) in combinations(sorted(common),2):
                    if p!=r and q!=s and (p,s) in common and (r,q) in common:
                        found.update(x[t] for x in (a,b) for t in ((p,q),(p,s),(r,q),(r,s)))
            else:
                second = defaultdict(set)
                for p,q in common:
                    second[p].add(q)
                for p,r in combinations(sorted(second),2):
                    cols = second[p]&second[r]
                    if len(cols)>=2:
                        found.update(x[i,j] for x in (a,b) for i in (p,r) for j in cols)
    return found


def ceiling(law,forms,record,audit,budget):
    weights = {w:max(1,round(x*outer.fixed.relaxed.SCALE)) for w,x in law.items()}
    total = sum(weights.values())
    assert sha256(encode(sorted(weights.items()))).hexdigest()==record['weight_sha']
    known = {w:forms[w] for w in weights}
    grid = prior.productive(known,audit,budget)
    assert len(grid)==record['productive'] and sha256(encode(sorted(grid))).hexdigest()==record['productive_sha']
    assert F(sum(weights[w] for w in grid),total)==F(record['mass'])
    cube = cubes(known,audit,budget)
    productive = grid|cube
    mass = F(sum(weights[w] for w in productive),total)
    iid = F(record['independent'])
    upper = max(iid,mass/8)
    assert F(record['upper'])<=upper<=F(1,8)
    receipt = dict(grid=len(grid),cube=len(cube),intersection=len(grid&cube),union=len(productive),
                   mass=str(mass),cube_only_mass=str(mass-F(record['mass'])),upper=str(upper),
                   cube_sha=sha256(encode(sorted(cube))).hexdigest())
    return (upper,mass,iid),receipt


def fits(raw,record,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    group_folds = {}
    for rs in rows.values():
        for r in rs:
            assert group_folds.setdefault(r['group'],r['fold'])==r['fold']
    rates,receipts = {},{}
    for k in sorted(set(group_folds.values())):
        budget()
        model = {}
        for v,rs in rows.items():
            build = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in build}&{r['group'] for r in rs if r['fold']==k})
            model[v],_ = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(f['stock'] for f in model.values()))
        rates[k],receipts[str(k)] = {},{}
        for v,rs in rows.items():
            atoms = units.atomic_map(rs,entries[v],stock,k,audit)
            assert len(set(atoms.values()))==len(atoms)
            p = units.learned.marginal(model[v],stock,audit)
            rates[k][v],receipts[str(k)][v] = {},{}
            for m,forms in zip(outer.MODES,({w:tuple(w) for w in stock},atoms),strict=True):
                old = {tuple(z['cell']):z for z in record['fit'][str(k)][v][m]}
                assert set(old)==set(p)
                rates[k][v][m],receipts[str(k)][v][m] = {},[]
                for c,law in sorted(p.items()):
                    budget()
                    rates[k][v][m][c],receipt = ceiling(law,forms,old[c],audit,budget)
                    receipts[str(k)][v][m].append(dict(cell=list(c),**receipt))
        checkpoint(dict(fold=k,known_types=len(stock)))
    return rates,group_folds,receipts,policy


def evaluate(raw,record,split,folds,audit,budget,checkpoint,owned):
    if not owned:
        assert record['outcome']=='MIXED_MULTI_OPTION_CAPACITY'
    rates,group_folds,fit,policy = fits(raw,record,split,folds,audit,budget,checkpoint,owned)
    views = {}
    for v,q in record['views'].items():
        views[v] = {}
        for m,z in q.items():
            rows = []
            for r in z['ledger']:
                limit,mass,contrast = rates[group_folds[r['group']]][v][m][tuple(r['cell'])]
                assert contrast==F(r['independent']) and F(r['ceiling'])<=limit and F(r['mass'])<=mass
                rows.append(r|dict(ceiling=str(limit),mass=str(mass),old_mass=r['mass']))
            assert z['counts']==[sum(r['counts'][i] for r in rows) for i in range(4)]
            groups = sorted({r['group'] for r in rows})
            assert len(groups)==z['groups']
            panels = {}
            if z['support']:
                for g in (None,*groups):
                    budget()
                    subset = [r for r in rows if r['group']!=g]
                    new = prior.panel(subset,audit)
                    old = z['panels'][g or 'FULL']
                    assert F(new['observed'])==F(old['observed']) and F(new['ceiling'])>=F(old['ceiling'])
                    new['extra_mass'] = str(F(new['productive_mass'])-F(old['productive_mass']))
                    panels[g or 'FULL'] = new
            views[v][m] = dict(support=z['support'],groups=len(groups),counts=z['counts'],panels=panels,ledger=rows)
            checkpoint(dict(view=v,mode=m,panels=len(panels)))
    all_views = [z for q in views.values() for z in q.values()]
    statuses = {p['status'] for z in all_views for p in z['panels'].values()}
    out = 'UNASSESSABLE_ARBITRARY_POSITION_SUPPORT'
    if all(z['support'] for z in all_views):
        out = 'MIXED_ARBITRARY_POSITION_SUPPORT'
        if statuses=={'OBSTRUCTED'}:
            out = 'ARBITRARY_POSITION_SUPPORT_OBSTRUCTED_ALL'
        elif statuses=={'OPEN'}:
            out = 'ARBITRARY_POSITION_SUPPORT_OPEN_ALL'
    return dict(outcome=out,decision=dict(status=out),views=views,fit=fit,source_policy_counts=policy)


def qualify():
    words = {''.join(z) for z in product('ab','cd','ef')}
    grid = {a+b+'e' for a,b in product('abg','cdh')}
    forms = {w:tuple(w) for w in words|grid|{'nnn'}}
    for audit in (False,True):
        assert cubes(forms,audit,lambda:None)==words
        assert prior.productive(forms,audit,lambda:None)==grid
        assert not cubes({w:z for w,z in forms.items() if w!='ace'},audit,lambda:None)
    for k,target in ((3,F(3,32)),(4,F(1,8))):
        q = list(product((0,1),repeat=k))
        degree = F(sum(sum(x!=y for x,y in zip(q[0],z,strict=True))==1 for z in q),len(q))
        assert degree-2*degree**2==target


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    cube = ['d'+a+b+c+'n' for a,b,c in product('ao','dl','er')]
    for row,split,folds in prior.fixture():
        i = int(row['locus_id'].rsplit('.',1)[1])%len(cube)
        words = [*row['tokens'],*cube[i:],*cube[:i]]
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(z)] for z in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                journal.write(encode(dict(path=path,sha256=digest,role=role)));journal.flush()
                consumed.append(path)
            (path,digest),(archive,h) = sources.items()
            mark(path,digest,'DERIVED_TRAIN_FITTING')
            raw = edits.read_archive(path,digest,True)
            mark(archive,h,'AUTHORED_TRAIN_OBSERVATIONS_AND_SUPPORT')
            record = json.loads(edits.archive.read_once(archive,h,cap=16*1024**2))
            result = evaluate(raw,record,split,folds,audit,budget,checkpoint,owned)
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
    p = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(p)
    raw = edits.read_archive(p,digest,True)
    started = time.monotonic()
    def budget():
        assert time.monotonic()-started<180 and page.working_set()<512*1024**2
    observed = outer.evaluate(raw,split,folds,False,budget,lambda row:None,True)
    original = prior.evaluate(raw,observed,split,folds,False,budget,lambda row:None,True)
    ref = out+'/invented_reference.json.gz'
    base.write(ref,original,True)
    sources = {p:digest,ref:base.sha(ref)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['fit'])==5 and len(r['views'])==2
    assert any(F(z['cube_only_mass'])>0 for f in r['fit'].values() for q in f.values() for m in q.values() for z in m)
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['independent cube enumeration and missing-vertex control','grid overlap and exact marginal union',
                'three- and four-site known laws','full invented archive and audit']))
    print(out+'/qualification.json')


def main():
    runtime = dict(interpreter=Path(sys.executable).relative_to(ROOT).as_posix(),
                   python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__)
    assert base.load(RUNTIME)==runtime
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
