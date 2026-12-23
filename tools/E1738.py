"""Certify jointly compatible first entries from three hidden donors."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1679 as pair

single,cut,cert = pair.single,pair.prior,pair.cert
base,edits,encode = pair.base,pair.edits,pair.encode
SOURCE = pair.SOURCE
OUT = 'results/E1738'
REG = 'data/metadata/E1738_registration.json'
PROTOCOL = 'experiments/E1738_THREE_HIDDEN_DONOR_COPY_PROTOCOL.md'
CODE = 'tools/E1738.py'


def individual_by_length(edit_hits,fragments,audit,budget):
    caps = defaultdict(int)
    for i,(w,hits) in enumerate(sorted(edit_hits.items())):
        if i%500==0:
            budget()
        n = len(w)
        a,b = fragments.get(n,({},{}))
        mask = hits|single.union_matches(w,a,False)|single.union_matches(w,b,True)
        caps[n] = max(caps[n],mask.bit_count())
    for n,(prefix,suffix) in sorted(fragments.items()):
        p = {w:single.union_matches(w,prefix,False) for w in ('',*sorted(prefix))}
        s = {w:single.union_matches(w,suffix,True) for w in ('',*sorted(suffix))}
        for a,x in p.items():
            budget()
            for b,y in s.items():
                if single.compatible(a,b,n,audit):
                    caps[n] = max(caps[n],(x|y).bit_count())
    return dict(sorted(caps.items()))


def vertices(patterns):
    rows = set()
    for block,a,b,c,d in patterns:
        for i,j in combinations(range(3),2):
            cells = [('', '') for _ in range(3)]
            cells[i],cells[j] = (a,b),(c,d)
            rows.add((block,tuple(cells)))
    return sorted(rows)


def compatible(a,b,n):
    for (p,s),(q,t) in zip(a,b,strict=True):
        short,long = sorted((p,q),key=len)
        if not long.startswith(short):
            return False
        pre = long
        short,long = sorted((s,t),key=len)
        if not long.endswith(short) or not single.compatible(pre,long,n,False):
            return False
    return True


def specified(cells,n):
    r = {}
    for j,(p,s) in enumerate(cells):
        for start,w in ((0,p),(n-len(s),s)):
            for k,c in enumerate(w,start):
                assert r.setdefault((j,k),c)==c
    return r


def graph(rows,n,audit,budget):
    assert len(rows)<=3000
    g = [set() for _ in rows]
    values = [specified(s,n) for _,s in rows] if audit else None
    for i,(block,a) in enumerate(rows):
        budget()
        for j in range(i):
            b,s = rows[j]
            if b==block:
                continue
            ok = (all(values[j].get(k,c)==c for k,c in values[i].items()) if audit else compatible(a,s,n))
            if ok:
                g[i].add(j)
                g[j].add(i)
    return g


class SearchCap(Exception):
    pass


def clique(graph,budget,limit=200_000):
    edges = [sum(1<<j for j in r) for r in graph]
    best = []
    nodes = 0
    def color_order(remaining):
        order = []
        color = 0
        while remaining:
            color += 1
            independent = remaining
            while independent:
                bit = independent & -independent
                i = bit.bit_length()-1
                remaining ^= bit
                independent &= remaining & ~edges[i]
                order.append((i,color))
        return order
    def expand(chosen,candidates):
        nonlocal nodes,best
        nodes += 1
        if nodes>limit:
            raise SearchCap
        if nodes%128==0:
            budget()
        if len(chosen)>len(best):
            best = chosen
        for i,color in reversed(color_order(candidates)):
            if len(chosen)+color<=len(best):
                return
            expand([*chosen,i],candidates & edges[i])
            candidates &= ~(1<<i)
    try:
        expand([],(1<<len(graph))-1)
        complete = True
    except SearchCap:
        complete = False
    assert all(j in graph[i] for i,j in combinations(best,2))
    return best,complete,nodes


def triple_bounds(patterns,audit,budget,checkpoint):
    out = {}
    for n,r in sorted(patterns.items()):
        vs = vertices(r)
        g = graph(vs,n,audit,budget)
        colors = [pair.color(g,saturated,budget) for saturated in (False,True)]
        upper = min(max(c)+1 for c in colors)
        best,exact,nodes = clique(g,budget)
        assert len(best)<=upper
        if exact:
            upper = len(best)
        edges = [(i,j) for i,x in enumerate(g) for j in sorted(x) if i<j]
        out[n] = dict(vertices=len(vs),edges=len(edges),colors=colors,upper=upper,complete=exact,clique=best,nodes=nodes,
                      vertex_sha=sha256(encode(vs)).hexdigest(),edge_sha=sha256(encode(edges)).hexdigest())
        checkpoint(dict(length=n,vertices=len(vs),exact=exact,upper=upper,nodes=nodes))
    return out


def length_cases(singletons,pairs,triples):
    lengths = sorted(set(singletons)|set(pairs)|set(triples)|{-3,-2,-1})
    result = []
    for ls in combinations_with_replacement(lengths,3):
        solo = sum(singletons.get(n,0) for n in ls)
        overlap = sum(pairs.get(n,0) if k==2 else triples.get(n,0) if k==3 else 0 for n,k in Counter(ls).items())
        result.append(dict(lengths=ls,individual=solo,joint=overlap,affected=solo+overlap))
    return result


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (join,split_rows),other = cut.gaps.parse(raw,split,folds,budget,owned)
    assert policy==other
    anchors,positions,common = edits.paired_anchors(entries)
    extra,stable,lineage = cut.extend(entries,join,split_rows,positions,audit,budget)
    universe = {w for r in entries['ZL_EVA'].values() for w in r['tokens']}|extra
    forms = {w:tuple(w) for w in universe}
    edges = edits.model.edges(forms,audit,budget)
    parts = sorted(edits.model.components(universe,edges,audit),key=min)
    who,index,rules = cert.component_rules(parts,{cut.VIEW:forms},budget)
    targets = {who[w] for w in stable}
    _,_,sealed = cert.seals(rules,targets,audit,budget)
    blocks = [set().union(*(parts[i] for i in s)) for s in sealed]
    if not owned:
        assert (len(universe),len(edges),len(stable),len(blocks))==(3277,8911,1114,57)
        assert stable==anchors and lineage['stable_support']==dict(types=1114,groups=43,positions=3063)
    e,f = single.routes(blocks,index,universe,single.ALPHABET,audit,budget)
    solo = individual_by_length(e,f,audit,budget)
    original = single.bound(e,f,audit,budget)
    assert max(solo.values(),default=0)==original['upper'] and (owned or original['upper']==2)
    checkpoint(dict(stage='single',upper=original['upper'],seals=len(blocks)))
    pair_upper,pair_graphs = pair.dual_bound(blocks,audit,budget,checkpoint)
    assert owned or pair_upper==3
    triples = triple_bounds(pair.patterns(blocks),audit,budget,checkpoint)
    cases = length_cases(solo,{r['length']:r['upper'] for r in pair_graphs},{n:x['upper'] for n,x in triples.items()})
    affected = min(len(blocks),max(q['affected'] for q in cases))
    lower = len(blocks)-affected
    status = 'THREE_HIDDEN_DONORS_INSUFFICIENT' if lower>single.LIMIT else 'UNRESOLVED_THREE_HIDDEN_DONORS'
    return dict(outcome=status,decision=dict(affected_upper=affected,observed_seed_lower=lower,budget=single.LIMIT),
                single_caps={str(n):q for n,q in solo.items()},single_overall=original,pair_graphs=pair_graphs,
                triple_graphs={str(n):q for n,q in triples.items()},length_cases=cases,common=common,scope=lineage,
                sealed=sealed,block_hashes=[[edits.word_hash(w) for w in sorted(b)] for b in blocks],source_policy_counts=policy)


def qualify():
    pair.qualify()
    blocks = [{'aabaa'},{'abaab'},{'abbaa'},{'babba'},{'babab'}]
    words = [''.join(x) for x in product('ab',repeat=5)]
    observed = 0
    for ds in combinations_with_replacement(words,3):
        emitted = {a[:k]+b[k:] for i,a in enumerate(ds) for j,b in enumerate(ds) if i!=j for k in (2,3)}
        observed = max(observed,sum(bool(emitted & b) for b in blocks))
    r = pair.patterns(blocks)[5]
    v = vertices(r)
    graphs = [graph(v,5,flag,lambda:None) for flag in (False,True)]
    assert graphs[0]==graphs[1]
    best,exact,_ = clique(graphs[0],lambda:None)
    assert exact and len(best)==observed
    incomplete,ok,_ = clique(graphs[0],lambda:None,1)
    proper = pair.color(graphs[0],True,lambda:None)
    assert not ok and len(incomplete)<=observed<=max(proper)+1
    cases = {tuple(x['lengths']):x['affected'] for x in length_cases({4:2,5:1},{4:3},{4:5})}
    assert cases[4,4,4]==11 and cases[4,4,5]==8 and cases[-1,4,5]==3


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,pair.working_set())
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
        return pair.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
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
        for r,split,folds in cut.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['scope']['stable_support']['types']>=200 and sum(r['scope']['pair_support'].values())==1211
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['all small hidden parent triples','independent compatibility checks','exact clique and safe search cap',
                'length patterns and full stable-cut stock replay']))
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
    split,folds = base.load(cert.SPLIT),base.load(cert.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
