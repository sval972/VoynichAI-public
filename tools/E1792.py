"""Test cross-line edit relatives under fixed expanded-word variant placement."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1785 as history, E1787 as shuffle

base, page, edits, encode = history.base, history.page, history.edits, history.encode
control = history.control
SOURCE = control.historical.SOURCE
OUT = 'results/E1792'
REG = 'data/metadata/E1792_registration.json'
PROTOCOL = 'experiments/E1792_HISTORICAL_EDIT_PLACEMENT_PROTOCOL.md'
CODE = 'tools/E1792.py'
DRAWS = shuffle.DRAWS
MARGIN = F(5,1000)


def edge_set(words, audit, budget):
    return history.audit_edges(set(words),budget) if audit else edits.model.edges({w:w for w in words},False,budget)


def numerators(cells, edges, geometry, audit):
    values = Counter()
    if audit:
        for a,b in geometry:
            pairs = combinations(cells[a].items(),2) if a==b else product(cells[a].items(),cells[b].items())
            n = sum(i*j for (x,i),(y,j) in pairs if x!=y and tuple(sorted((x,y))) in edges)
            if n:
                values[a,b] = n
    else:
        inverse = defaultdict(dict)
        for a,counts in cells.items():
            for word,n in counts.items():
                inverse[word][a] = n
        for x,y in sorted(edges):
            for a,i in inverse[x].items():
                for b,j in inverse[y].items():
                    k = tuple(sorted((a,b)))
                    if k in geometry:
                        values[k] += i*j
    return values


def page_result(rows, name, audit, budget, simulate=True):
    facs,dipl = zip(*(r['words'] for r in rows),strict=True)
    vocab = sorted(set(facs))
    c0,c1 = [{w:i for i,w in enumerate(ws)} for ws in (vocab,sorted(set(dipl)))]
    forms = np.array([c0[w] for w in facs],dtype=np.int32)
    types = np.array([c1[w] for w in dipl],dtype=np.int32)
    lines = np.array([r['locus'] for r in rows])
    a,b = np.triu_indices(len(rows),1)
    keep = lines[a]!=lines[b]
    a,b = a[keep],b[keep]
    width = len(c1)
    codes = np.minimum(types[a],types[b])*width+np.maximum(types[a],types[b])
    keys, sizes = np.unique(codes,return_counts=True)
    geometry = {divmod(int(k),width):int(n) for k,n in zip(keys,sizes,strict=True)}
    cells, positions = defaultdict(Counter),defaultdict(list)
    for i,(w,t) in enumerate(zip(facs,types.tolist(),strict=True)):
        cells[t][w] += 1
        positions[t].append(i)
    edge = edge_set(vocab,audit,budget)
    expanded = edge_set(sorted(c1),audit,budget)
    matrix = np.zeros((len(c0),len(c0)),dtype=bool)
    exp_matrix = np.zeros((width,width),dtype=bool)
    for graph,index,out in ((edge,c0,matrix),(expanded,c1,exp_matrix)):
        for x,y in graph:
            out[index[x],index[y]] = out[index[y],index[x]] = True
    seen = matrix[forms[a],forms[b]]
    reference = exp_matrix[types[a],types[b]]
    same = types[a]==types[b]
    created = seen & ~reference
    transitions = [int(np.count_nonzero(z)) for z in (seen,reference,created & same,created & ~same,~seen & reference)]
    assert transitions[0]-transitions[1]==transitions[2]+transitions[3]-transitions[4]
    counts = numerators(cells,edge,geometry,audit)
    active = []
    mean_all, mean_active = F(0),F(0)
    for (x,y),n in sorted(counts.items()):
        denom = comb(len(positions[x]),2) if x==y else len(positions[x])*len(positions[y])
        assert 0<n<=denom
        expected = geometry[x,y]*F(n,denom)
        mean_all += expected
        if n<denom:
            active.append(x*width+y)
            mean_active += expected
    choose = np.isin(codes,active)
    pairs = list(zip(a[choose].tolist(),b[choose].tolist(),strict=True))
    observed_active = int(np.count_nonzero(seen[choose]))
    assert mean_all-mean_active==transitions[0]-observed_active
    record = dict(page=name,words=len(rows),all_pairs=len(a),active_pairs=len(pairs),active_hits=observed_active,
                  mean_all=str(mean_all),mean_active=str(mean_active),transitions=transitions,
                  variable_cells=sum(len(z)>1 for z in cells.values()),
                  ids_sha256=sha256(encode([r['id'] for r in rows])).hexdigest())
    draws = None
    if simulate and pairs:
        assignments = np.broadcast_to(forms,(DRAWS,len(rows))).copy()
        movable = {int(types[i]) for pair in pairs for i in pair}
        for key in sorted(movable):
            if len(cells[key])>1:
                inds = positions[key]
                seed = int.from_bytes(sha256(encode(['E1792',name,key])).digest()[:16],'big')
                assignments[:,inds] = shuffle.draw_words(forms[inds],seed)
        draws = np.zeros(DRAWS,dtype=np.int64)
        for i in range(0,len(pairs),256):
            budget()
            draws += shuffle.draw_counts(assignments,matrix,pairs[i:i+256],audit)
        record['draw_sha256'] = sha256(draws.astype('<i8',copy=False).tobytes()).hexdigest()
    return record,draws


def summarize(rows, simulations, audit):
    active = [r for r in rows if r['active_pairs']]
    n = len(active)
    counts = [sum(r[k] for r in active) for k in ('active_pairs','active_hits')]
    support = n>=20 and counts[0]>=1000 and counts[1]>=25
    totals = dict(pages=len(rows),words=sum(r['words'] for r in rows),pairs=sum(r['all_pairs'] for r in rows),
                  active_pages=n,active_counts=counts,
                  transitions=[sum(r['transitions'][i] for r in rows) for i in range(5)])
    full = [r for r in rows if r['all_pairs']]
    if full:
        full_effect = {
            'abbreviated_minus_expanded':sum(F(r['transitions'][0]-r['transitions'][1],r['all_pairs']) for r in full)/len(full),
            'variant_inventory_minus_expanded':sum((F(r['mean_all'])-r['transitions'][1])/r['all_pairs'] for r in full)/len(full),
            'observed_minus_variant_inventory':sum((r['transitions'][0]-F(r['mean_all']))/r['all_pairs'] for r in full)/len(full)}
        assert full_effect['abbreviated_minus_expanded']==full_effect['variant_inventory_minus_expanded']+full_effect['observed_minus_variant_inventory']
    else:
        full_effect = {}
    out = dict(support=support,totals=totals,full_effect={k:str(v) for k,v in full_effect.items()})
    if not support:
        return 'UNASSESSABLE',out
    residuals = [(r['page'],(r['active_hits']-F(r['mean_active']))/r['active_pairs']) for r in active]
    observed = sum(F(r['active_hits'],r['active_pairs']) for r in active)/n
    expected = sum(F(r['mean_active'])/r['active_pairs'] for r in active)/n
    effect = observed-expected
    deletions = [(effect*n-x)/(n-1) for _,x in residuals]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    band = sampler([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in residuals],1792000)['summary']
    hits = int(np.count_nonzero(np.abs(simulations/n-float(expected))>=abs(float(effect))-1e-12))
    tail = F(hits+1,DRAWS+1)
    status = 'UNRESOLVED'
    if tail < F(1,100):
        if effect>MARGIN and min(deletions)>0 and band['low']>1e-10:
            status = 'HISTORICAL_VARIANT_PLACEMENT_EXCESS'
        elif effect<-MARGIN and max(deletions)<0 and band['high']<-1e-10:
            status = 'HISTORICAL_VARIANT_PLACEMENT_DEFICIT'
    elif -float(MARGIN)<band['low']<=band['high']<float(MARGIN) and max(map(abs,deletions))<MARGIN:
        status = 'SMALL_HISTORICAL_PLACEMENT_RESIDUAL'
    return status,out|dict(observed=str(observed),expected=str(expected),difference=str(effect),
                           deletion=list(map(str,(min(deletions),max(deletions)))),
                           interval=[band['low'],band['high']],conditional_tail=str(tail),tail_hits=hits)


def evaluate(raw,audit,budget,checkpoint,owned):
    data,lineage = control.paired_history(raw,audit,budget,owned)
    pages = defaultdict(list)
    for r in data:
        pages[r['page']].append(r)
    rows = []
    simulated = np.zeros(DRAWS,dtype=float)
    for name,records in sorted(pages.items()):
        budget()
        row,draws = page_result(records,name,audit,budget)
        rows.append(row)
        if draws is not None:
            simulated += draws/row['active_pairs']
        checkpoint(dict(page=name,words=row['words'],active_pairs=row['active_pairs']))
    status,summary = summarize(rows,simulated,audit)
    return dict(outcome=status,decision=dict(status=status),views={'E013':summary|dict(ledger=rows)},
                lineage=lineage,conditional_draws=DRAWS,numpy=np.__version__)


def qualify():
    forms = [('aa','same'),('ab','same'),('bb','other'),('ab','other'),('aa','same')]
    line = ('one','one','two','three','three')
    rows = [dict(id=str(i),locus=line[i],words=pair) for i,pair in enumerate(forms)]
    producer,d = page_result(rows,'invented',False,lambda:None)
    auditor,e = page_result(rows,'invented',True,lambda:None)
    assert producer==auditor and np.array_equal(d,e)
    permutations_counts = []
    for a,b in product(permutations(('aa','ab','aa')),permutations(('bb','ab'))):
        w = (a[0],a[1],b[0],b[1],a[2])
        permutations_counts.append(sum(w[i]!=w[j] and edits.model.adjacent(w[i],w[j])
                                       for i,j in combinations(range(5),2) if line[i]!=line[j]))
    assert F(sum(permutations_counts),len(permutations_counts))==F(producer['mean_all'])
    assert producer['variable_cells']==2 and producer['active_pairs']>0


def run_once(path,digest,out,audit,freeze,owned=False):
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
            result=evaluate(control.historical.historical.read(path,digest),audit,budget,checkpoint,owned)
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
        for r in control.fixture_history():
            f.write(encode(r))
    for audit in (False,True):
        receipt=run_once(path,base.sha(path),out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['exact within-cell sampling', 'cross-line geometry','independent numerator paths',
                         'all toy permutations agree with the analytic expectation','full invented phase audit']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__=='__main__':
    main()
