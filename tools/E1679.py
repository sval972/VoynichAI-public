"""Bound first entry by two hidden parents in the fixed ZL literal stock."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1677 as single
from tools.E1519_cost import working_set
from tools.E1580 import finalize

prior,cert = single.prior,single.cert
base,edits,encode = single.base,single.edits,single.encode
SOURCE = single.SOURCE
OUT = 'results/E1679'
REG = 'data/metadata/E1679_registration.json'
PROTOCOL = 'experiments/E1679_TWO_HIDDEN_DONOR_SPLICE_BOUND_PROTOCOL.md'
CODE = 'tools/E1679.py'


def patterns(blocks):
    cases = defaultdict(set)
    for j,block in enumerate(blocks):
        for word in block:
            for cut in range(2,len(word)-1):
                p,s = word[:cut],word[cut:]
                cases[len(word)].add((j,p,'','',s))
                cases[len(word)].add((j,'',s,p,''))
    return {n:sorted(rows) for n,rows in sorted(cases.items())}


def compatible(a,b,length):
    for i in (1,3):
        p,r = sorted((a[i],b[i]),key=len)
        s,t = sorted((a[i+1],b[i+1]),key=len)
        if not r.startswith(p) or not t.endswith(s) or not single.compatible(r,t,length,False):
            return False
    return True


def specified(row,length):
    result = {}
    for parent,i in enumerate((1,3)):
        p,s = row[i:i+2]
        for offset,part in ((0,p),(length-len(s),s)):
            for j,c in enumerate(part,offset):
                assert result.setdefault((parent,j),c)==c
    return result


def adjacency(rows,length,audit,budget):
    table = [specified(row,length) for row in rows] if audit else None
    graph = [set() for _ in rows]
    for i,a in enumerate(rows):
        budget()
        for j in range(i):
            b = rows[j]
            if a[0]==b[0]:
                continue
            if audit:
                match = all(table[j].get(k,v)==v for k,v in table[i].items())
            else:
                match = compatible(a,b,length)
            if match:
                graph[i].add(j)
                graph[j].add(i)
    return graph


def color(graph,saturated,budget):
    pending = set(range(len(graph)))
    used = [set() for _ in graph]
    labels = [None]*len(graph)
    fixed = iter(sorted(pending,key=lambda i:(-len(graph[i]),i)))
    while pending:
        budget()
        i = min(pending,key=lambda j:(-len(used[j]),-len(graph[j]),j)) if saturated else next(fixed)
        c = next(k for k in range(len(used[i])+1) if k not in used[i])
        labels[i] = c
        pending.remove(i)
        for neighbor in graph[i] & pending:
            used[neighbor].add(c)
    assert all(labels[i]!=labels[j] for i,row in enumerate(graph) for j in row)
    return labels


def dual_bound(blocks,audit,budget,checkpoint):
    output = []
    for n,rows in patterns(blocks).items():
        graph = adjacency(rows,n,audit,budget)
        colors = [color(graph,method,budget) for method in (False,True)]
        bounds = [1+max(c) for c in colors]
        edges = [(i,j) for i,ns in enumerate(graph) for j in sorted(ns) if i<j]
        out = dict(length=n,vertices=len(rows),edges=len(edges),colors=colors,bounds=bounds,upper=min(bounds),
            vertex_hashes=[sha256(encode(row)).hexdigest() for row in rows],
            edges_sha256=sha256(encode(edges)).hexdigest())
        output.append(out)
        checkpoint(dict(length=n,vertices=len(rows),edges=len(edges),colors=bounds))
    return max((x['upper'] for x in output),default=0),output


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (join,split_rows),second = prior.gaps.parse(raw,split,folds,budget,owned)
    assert policy==second
    anchors,positions,common = edits.paired_anchors(entries)
    extra,stable,lineage = prior.extend(entries,join,split_rows,positions,audit,budget)
    universe = {w for r in entries['ZL_EVA'].values() for w in r['tokens']}|extra
    forms = {w:tuple(w) for w in universe}
    edges = edits.model.edges(forms,audit,budget)
    parts = sorted(edits.model.components(universe,edges,audit),key=min)
    who,index,rules = cert.component_rules(parts,{prior.VIEW:forms},budget)
    targets = {who[w] for w in stable}
    _,_,selected = cert.seals(rules,targets,audit,budget)
    blocks = [set().union(*(parts[j] for j in row)) for row in selected]
    if not owned:
        assert (len(universe),len(edges),len(stable),len(blocks))==(3277,8911,1114,57)
        assert stable==anchors and lineage['stable_support']==dict(types=1114,groups=43,positions=3063)
    edit,fragment = single.routes(blocks,index,universe,single.ALPHABET,audit,budget)
    single_cap = single.bound(edit,fragment,audit,budget)
    if not owned:
        assert single_cap['upper']==2
    checkpoint(dict(stage='SINGLE_REPRODUCED',seals=len(blocks),single_upper=single_cap['upper']))
    two_only,graphs = dual_bound(blocks,audit,budget,checkpoint)
    affected = min(len(blocks),2*single_cap['upper']+two_only)
    lower = len(blocks)-affected
    outcome = 'TWO_HIDDEN_DONORS_INSUFFICIENT' if lower>single.LIMIT else 'UNRESOLVED_TWO_HIDDEN_DONORS'
    return dict(outcome=outcome,observed_seed_lower=lower,budget=single.LIMIT,
        individual=single_cap,joint_splice_upper=two_only,affected_upper=affected,graphs=graphs,
        sealed=selected,sealed_type_hashes=[[edits.word_hash(w) for w in sorted(block)] for block in blocks],
        types=len(universe),edges=len(edges),common=common,source_policy_counts=policy,**lineage)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,working_set())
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
        return finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    blocks = [{'aabbb','bbaba'},{'aaabb'},{'bbaaa','aabab'},{'bbbaa'}]
    words = [''.join(w) for w in product('ab',repeat=5)]
    rows = patterns(blocks)[5]
    for a,b in combinations(rows,2):
        p,q = specified(a,5),specified(b,5)
        assert compatible(a,b,5)==all(q.get(k,v)==v for k,v in p.items())
    observed = 0
    for a,b in product(words,repeat=2):
        produced = {x[:c]+y[c:] for x,y in ((a,b),(b,a)) for c in (2,3)}
        observed = max(observed,sum(bool(produced & block) for block in blocks))
    a,b = [dual_bound(blocks,mode,lambda:None,lambda _:None) for mode in (False,True)]
    assert a==b and a[0]>=observed>=2
    single.qualify()


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in prior.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['stable_support']['types']>=200 and sum(r['pair_support'].values())==1211
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['all owned parent pairs','independent overlap constraints','proper coloring certificates',
                'single donor proof replay','full strict and cut stock','complete audited gzip']))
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


if __name__ == '__main__':
    main()
