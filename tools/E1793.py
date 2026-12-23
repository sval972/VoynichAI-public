"""Recheck the cross-line one-edit bound after removing one leading q."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, groupby, product
from math import comb, fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1784 as prior

base, page, edits, aligned, encode = prior.base, prior.page, prior.edits, prior.aligned, prior.encode
matched, aligned_scope, bound = prior.matched, prior.aligned_scope, prior.bound
SOURCE, MODES = prior.SOURCE, prior.MODES
OUT = 'results/E1793'
REG = 'data/metadata/E1793_registration.json'
PROTOCOL = 'experiments/E1793_LEADING_Q_EDIT_ROBUSTNESS_PROTOCOL.md'
CODE = 'tools/E1793.py'


def removable(word):
    return len(word)>1 and word.startswith('q')


def prefix_proof(raw, entries, budget):
    forms, counts = {v:{} for v in entries},Counter()
    for i,line in enumerate(raw.splitlines()):
        if not line.strip():
            continue
        if i%128==0:
            budget()
        r = json.loads(line)
        if not r['view'].endswith('|strict-v1'):
            continue
        v = r['source']+'_EVA'
        checked = entries[v][r['locus_id']]
        assert r['tokens']==checked['tokens'] and r['units']==checked['units']
        for w,atoms,spans in zip(r['tokens'][1:],r['units'][1:],r['spans'][1:],strict=True):
            if removable(w):
                assert len(atoms)>1 and spans[0]['start']==0 and spans[0]['end']==1
                assert spans[0]['code']==atoms[0] and forms[v].setdefault(w,atoms[0])==atoms[0]
                counts[v] += 1
    return forms,dict(counts)


def graph(forms,audit,budget):
    return edits.model.edges({w:w for w in forms},audit,budget)


def map_forms(raw, proof, atomic):
    out = {}
    for w,t in raw.items():
        if removable(w):
            assert len(t)>1 and (t[0]==proof[w] if atomic else t[0]=='q')
            out[w] = t[1:]
        else:
            out[w] = t
    return out


def pushforward(p, mapping, audit):
    if audit:
        values = {u:fsum(p[w] for w in ws)
                  for u,ws in groupby(sorted(p,key=mapping.__getitem__),key=mapping.__getitem__)}
    else:
        buckets = defaultdict(list)
        for w,x in p.items():
            buckets[mapping[w]].append(x)
        values = {u:fsum(z) for u,z in sorted(buckets.items())}
    assert abs(fsum(values.values())-1)<1e-12 and all(x>0 for x in values.values())
    return values


def category(a,b,edges,audit):
    if a==b:
        return 0
    near = edits.model.adjacent(a,b) if audit else tuple(sorted((a,b))) in edges
    return 1 if near else 2


def transition(lines,raw,normalized,old_graph,new_graph,audit):
    table = [0]*9
    def add(w,v,n):
        if n:
            old = category(raw[w],raw[v],old_graph,audit)
            new = category(normalized[w],normalized[v],new_graph,audit)
            table[3*old+new] += n
    if audit:
        freq = sum(lines,Counter())
        for a,b in combinations_with_replacement(sorted(freq),2):
            if a==b:
                n = comb(freq[a],2)-sum(comb(r[a],2) for r in lines)
            else:
                n = freq[a]*freq[b]-sum(r[a]*r[b] for r in lines)
            add(a,b,n)
    else:
        for left,right in combinations(lines,2):
            for (a,i),(b,j) in product(left.items(),right.items()):
                add(a,b,i*j)
    assert all(x>=0 for x in table)
    return table


def projection(rows,sites,stock):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,l,g,w = (r[k] for k in ('page','locus','group','word'))
        assert identity.setdefault(p,g)==g
        if (l,r['i']) in sites and w in stock:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][w] += 1
    return pages,identity


def compute(pages,identity,p,raw,normalized,audit,budget):
    old_graph,new_graph = [graph(set(t.values()),audit,budget) for t in (raw,normalized)]
    adjacency = prior.prior.neighbors(new_graph)
    laws = {c:prior.prior.moments(pushforward(q,normalized,audit),new_graph,adjacency,audit)
            for c,q in p.items()}
    cells, tables, totals = defaultdict(dict),[],[0]*9
    for name,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            inventories = [z[c] for z in lines.values() if c in z]
            if len(inventories)<2:
                continue
            t = transition(inventories,raw,normalized,old_graph,new_graph,audit)
            n = sum(t)
            assert n == sum(a.total()*b.total() for a,b in combinations(inventories,2))
            h,e = [sum(t[j::3]) for j in (0,1)]
            cap = prior.relaxed.geometry([r.total() for r in inventories])[0]
            cells[identity[name]][name,*c] = (n,h,e,cap,*laws[c])
            totals = [a+b for a,b in zip(totals,t,strict=True)]
            tables.append(dict(page=name,role=c[0],kind=c[1],transitions=t))
    changed = {w:t for w,t in normalized.items() if t!=raw[w]}
    overlap = sum(normalized[w]==raw[w[1:]] for w in changed if w[1:] in raw)
    possible = sum(w[1:] in raw for w in changed)
    info = dict(raw=len(set(raw.values())),normalized=len(set(normalized.values())),
                removed=len(changed),known_remainders=possible,matching_remainders=overlap,
                old_edges=len(old_graph),new_edges=len(new_graph),
                normalization_sha256=sha256(encode(sorted(normalized.items()))).hexdigest())
    return dict(cells),tables,totals,info


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    proof,prefix_counts = prefix_proof(raw,entries,budget)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    cells = {v:{m:{} for m in MODES} for v in rows}
    ledgers = {v:{m:[] for m in MODES} for v in rows}
    totals = {v:{m:[0]*9 for m in MODES} for v in rows}
    graphs = {v:{} for v in rows}
    for held in sorted({r['fold'] for rs in rows.values() for r in rs}):
        fits = {}
        for v,rs in rows.items():
            train = [r for r in rs if r['fold']!=held]
            assert not ({r['group'] for r in train}&{r['group'] for r in rs if r['fold']==held})
            fits[v],_ = matched.prior.fit(train,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        for v,rs in rows.items():
            atoms = prior.atomic_map(rs,entries[v],stock,held,audit)
            assert len(set(atoms.values()))==len(atoms)
            pages,identity = projection([r for r in rs if r['fold']==held],sites[v],stock)
            p = prior.learned.marginal(fits[v],stock,audit)
            graphs[v][str(held)] = {}
            for m,original in zip(MODES,({w:tuple(w) for w in stock},atoms),strict=True):
                normalized = map_forms(original,proof[v],m=='STA1')
                x,l,t,info = compute(pages,identity,p,original,normalized,audit,budget)
                assert not cells[v][m].keys()&x.keys()
                cells[v][m].update(x)
                ledgers[v][m].extend(l)
                totals[v][m] = [a+b for a,b in zip(totals[v][m],t,strict=True)]
                graphs[v][str(held)][m] = info
        checkpoint(dict(fold=held,off_fold_types=len(stock)))
    views = {}
    for v,z in cells.items():
        views[v] = {}
        for m,g in z.items():
            t = totals[v][m]
            if not owned:
                assert [sum(t),sum(t[:3]),sum(t[3:6])] == [68600,1696,4813 if m=='EVA' else 5379]
            views[v][m] = prior.summarize(g,audit,budget) | dict(transitions=t,ledger=ledgers[v][m])
    results = {m:prior.prior.decision({v:z[m] for v,z in views.items()}) for m in MODES}
    statuses = set(results.values())
    outcome = 'UNRESOLVED'
    if len(statuses)==1:
        outcome = {'ROBUST_ONE_EDIT_EXCESS':'EXCESS_AFTER_LEADING_Q_REMOVAL',
                   'COPY_EDIT_CAPACITY_OPEN':'COPY_CAPACITY_OPEN_AFTER_LEADING_Q_REMOVAL',
                   'ROBUST_ONE_EDIT_DEFICIT':'EDIT_DEFICIT_AFTER_LEADING_Q_REMOVAL',
                   'UNASSESSABLE':'UNASSESSABLE'}.get(statuses.pop(),'UNRESOLVED')
    elif 'UNASSESSABLE' in statuses:
        outcome = 'UNASSESSABLE'
    return dict(outcome=outcome,decision=dict(status=outcome,representations=results),views=views,
                graphs=graphs,prefix_counts=prefix_counts,source_policy_counts=policy,
                alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)))


def qualify():
    words = ('qa','a','qb','b','ab','q','qqa')
    forms = {w:tuple(w) for w in words}
    normalized = map_forms(forms,{},False)
    assert normalized['qa']==normalized['a'] and normalized['q']==('q',) and normalized['qqa']==('q','a')
    assert map_forms({'qa':('Q8','A3')},{'qa':'Q8'},True)=={'qa':('A3',)}
    record = dict(source='ZL',view='ZL|strict-v1',locus_id='invented',
                  tokens=['a','qa'],units=[['A3'],['Q8','A3']],
                  spans=[[{'start':0,'end':1,'code':'A3'}],
                         [{'start':0,'end':1,'code':'Q8'},{'start':1,'end':2,'code':'A3'}]])
    strict = {'ZL_EVA':{'invented':record}}
    assert prefix_proof(encode(record),strict,lambda:None)==({'ZL_EVA':{'qa':'Q8'}},{'ZL_EVA':1})
    record['spans'][1][0]['end'] = 2
    try:
        prefix_proof(encode(record),strict,lambda:None)
    except AssertionError:
        pass
    else:
        raise AssertionError('INVALID_PREFIX_SPAN_NOT_REFUSED')
    p = {'a':.3,'qa':.2,'ab':.5}
    assert pushforward(p,normalized,False)==pushforward(p,normalized,True)=={('a',):.5,('a','b'):.5}
    lines = [Counter(a=2,qa=1,qb=1),Counter(qa=2,b=1,ab=1)]
    x = graph(set(forms.values()),False,lambda:None)
    y = graph(set(normalized.values()),False,lambda:None)
    a,b = [transition(lines,forms,normalized,x,y,audit) for audit in (False,True)]
    assert a==b and sum(a)==16 and a[3]>0
    prior.qualify()


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result=evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out=OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path=out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    for audit in (False,True):
        receipt=run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    z=base.readgz(out+'/producer.json.gz')
    assert len(z['views'])==2 and all(len(s)==5 for s in z['graphs'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['leading sign and grouped atom contraction','known-form collision and single deletion',
                       'marginal mass conservation','independent transition counts','full invented phase audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit='--audit' in sys.argv
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    reg=base.load(REG)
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
    split,folds=aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
