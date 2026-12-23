"""Test the same-role edit excess under separate archived STA1 atom maps."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1775 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound,learned,relaxed = prior.matched,prior.aligned_scope,prior.bound,prior.learned,prior.relaxed
SOURCE = prior.SOURCE
OUT = 'results/E1784'
REG = 'data/metadata/E1784_registration.json'
PROTOCOL = 'experiments/E1784_ATOMIC_EDIT_COPY_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1784.py'
MODES = ('EVA','STA1')


def atomic_map(rows,entries,stock,held,audit):
    forms = {}
    if audit:
        selected = ((w,tuple(q)) for line in entries.values() if line['fold']!=held
                    for w,q in zip(line['tokens'][1:],line['units'][1:],strict=True) if w in stock)
    else:
        selected = ((r['word'],tuple(entries[r['locus']]['units'][r['i']]))
                    for r in rows if r['fold']!=held and r['word'] in stock)
    for w,q in selected:
        assert q and forms.setdefault(w,q)==q
    assert forms.keys()==stock
    for r in rows:
        w,l,i = (r[k] for k in ('word','locus','i'))
        if r['fold']==held and w in stock:
            z = entries[l]
            assert z['tokens'][i]==w and tuple(z['units'][i])==forms[w]
    return forms


def atomic_edges(forms,audit,budget):
    candidates = edits.model.edges(forms,audit,budget)
    collisions = {(a,b) for a,b in candidates if forms[a]==forms[b]}
    return candidates-collisions,collisions


def observed(lines,forms,graphs,audit):
    n,h,_,_ = learned.previous.count_lines(lines,audit)
    total = sum(lines,Counter())
    a,b,c = 0,0,0
    if audit:
        pairs = combinations(sorted(total),2)
    else:
        pairs = ((u,v) for u,v in sorted(graphs[0]|graphs[1]) if u in total and v in total)
    for u,v in pairs:
        if audit:
            e = edits.model.adjacent(u,v)
            s = forms[u]!=forms[v] and edits.model.adjacent(forms[u],forms[v])
        else:
            e,s = (u,v) in graphs[0],(u,v) in graphs[1]
        if e or s:
            hits = total[u]*total[v]-sum(r[u]*r[v] for r in lines)
            a += hits*e
            b += hits*s
            c += hits*(e and s)
    assert 0<=c<=min(a,b) and h+a+b-c<=n
    return n,h,a,b,c,relaxed.geometry([r.total() for r in lines])[0]


def project(rows,sites,stock,forms,graphs,laws,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,g,l,w = (r[k] for k in ('page','group','locus','word'))
        assert identity.setdefault(p,g)==g
        if (l,r['i']) in sites and w in stock:
            z = pages[p].setdefault(l,defaultdict(Counter))
            z[r['role'],int(bool(r['kind']))][w] += 1
    out = {m:defaultdict(dict) for m in MODES}
    overlap = Counter()
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            n,h,e,s,j,m = observed([z[c] for z in lines.values() if c in z],forms,graphs,audit)
            if not n:
                continue
            overlap.update(EVA_ONLY=e-j,STA1_ONLY=s-j,SHARED=j)
            for mode,count in zip(MODES,(e,s),strict=True):
                out[mode][identity[p]][(p,*c)] = (n,h,count,m,*laws[mode][c])
    return {m:dict(sorted(g.items())) for m,g in out.items()},overlap


def summarize(cells,audit,budget):
    groups = prior.group_data(cells)
    n,h,e = [sum(r['counts'][i] for r in groups.values()) for i in range(3)]
    support = len(groups)>=20 and n>=10000 and h>=100 and e>=100
    panels = {}
    if support:
        for omit in (None,*groups):
            budget()
            subset = [r for g,r in groups.items() if g!=omit]
            a,b,c = [prior.panel(subset,guard,audit) for guard in (-prior.GUARD,0,prior.GUARD)]
            panels[omit or 'FULL'] = b | dict(stable=a['status']==b['status']==c['status'])
    return dict(groups=len(groups),support=support,counts=[n,h,e],panels=panels)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    groups = {m:{v:{} for v in rows} for m in MODES}
    graphs,overlap = {v:{} for v in rows},{v:Counter() for v in rows}
    for k in fold_numbers:
        fits = {}
        for v,rs in rows.items():
            fitting = [r for r in rs if r['fold']!=k]
            assert not ({r['group'] for r in fitting}&{r['group'] for r in rs if r['fold']==k})
            fits[v],_ = matched.prior.fit(fitting,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        eva = edits.model.edges({w:w for w in stock},audit,budget)
        for v,rs in rows.items():
            forms = atomic_map(rs,entries[v],stock,k,audit)
            sta,collisions = atomic_edges(forms,audit,budget)
            representations = eva,sta
            laws = {}
            p = learned.marginal(fits[v],stock,audit)
            for mode,edges in zip(MODES,representations,strict=True):
                adjacency = prior.neighbors(edges)
                laws[mode] = {c:prior.moments(q,edges,adjacency,audit) for c,q in p.items()}
            x,y = project([r for r in rs if r['fold']==k],sites[v],stock,forms,representations,laws,audit,budget)
            overlap[v].update(y)
            for m in MODES:
                assert not groups[m][v].keys()&x[m].keys()
                groups[m][v].update(x[m])
            graphs[v][str(k)] = dict(eva=len(eva),sta=len(sta),shared=len(eva&sta),
                eva_sha=sha256(encode(sorted(eva))).hexdigest(),sta_sha=sha256(encode(sorted(sta))).hexdigest(),
                atom_map_sha=sha256(encode(sorted(forms.items()))).hexdigest(),
                zero_distance=[[edits.word_hash(a),edits.word_hash(b)] for a,b in sorted(collisions)])
        checkpoint(dict(fold=k,strict_and_atomic=True))
    views = {v:{m:summarize(groups[m][v],audit,budget) for m in MODES} for v in rows}
    results = {m:prior.decision({v:z[m] for v,z in views.items()}) for m in MODES}
    for v,z in views.items():
        assert z['EVA']['counts'][:2]==z['STA1']['counts'][:2]
        assert z['EVA']['counts'][2]==overlap[v]['EVA_ONLY']+overlap[v]['SHARED']
        assert z['STA1']['counts'][2]==overlap[v]['STA1_ONLY']+overlap[v]['SHARED']
        z['observed_overlap'] = dict(overlap[v])
    assert len({tuple(z['EVA']['counts']) for z in views.values()})==1
    outcome = 'UNASSESSABLE_REFERENCE'
    if results['EVA']=='ROBUST_ONE_EDIT_EXCESS':
        outcome = {'ROBUST_ONE_EDIT_EXCESS':'REPRESENTATION_ROBUST_ATOMIC_EXCESS',
                   'COPY_EDIT_CAPACITY_OPEN':'ATOMIC_CAPACITY_OPEN',
                   'ROBUST_ONE_EDIT_DEFICIT':'ATOMIC_EDIT_DEFICIT'}.get(results['STA1'],'UNRESOLVED_ATOMIC')
    return dict(outcome=outcome,decision=dict(status=outcome,representations=results),views=views,
                graphs=graphs,alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),source_policy_counts=policy)


def qualify():
    prior.qualify()
    forms = {'ab':('a','b'),'abc':('ab','c'),'abcd':('ab','d'),'x':('a','b')}
    a,b = [atomic_edges(forms,k,lambda:None) for k in (False,True)]
    assert a==b and ('ab','x') in a[1] and ('ab','x') not in a[0]
    eva = edits.model.edges({w:w for w in forms})
    lines = [Counter(ab=1,x=1),Counter(abc=1,abcd=1)]
    x,y = [observed(lines,forms,(eva,a[0]),k) for k in (False,True)]
    assert x==y and x[:5]==(4,0,1,0,0)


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
    assert all(z['EVA']['counts']==z['STA1']['counts'] for z in r['views'].values())
    assert all(len(z)==5 for z in r['graphs'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['strict off-fold and held atom joins','distinct EVA and atom graph and zero-distance refusal','independent event count and bound oracles','full invented dual-representation audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
