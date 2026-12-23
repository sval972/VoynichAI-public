"""Test fixed cross-face position contrasts in one-edit rates."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1809 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,bound = prior.matched,prior.bound
SOURCE = prior.SOURCE
OUT = 'results/E1811'
REG = 'data/metadata/E1811_registration.json'
PROTOCOL = 'experiments/E1811_CROSS_FACE_LINE_JOIN_PROTOCOL.md'
CODE = 'tools/E1811.py'
MODES = ('LITERAL','JOINT_EQ')
COMBINATIONS = ('START_START','START_END','END_START','END_END')
DIRECTIONS = {'FORWARD':2,'REVERSE':1}
MARGIN = F(1,200)
EXCLUDED = {'f1','f116'}


def faces(entries,split,audit):
    simple = [g for g,z in sorted(split.items()) if z['split']=='train' and g not in EXCLUDED
              and set(z['pages'])=={g+'r',g+'v'}]
    by_page = defaultdict(list)
    a,b = entries.values()
    for l in sorted(a.keys()&b.keys()):
        assert all(a[l][k]==b[l][k] for k in ('page','group','fold'))
        by_page[a[l]['page']].append(l)
    kept,discarded = {},{}
    for g in simple:
        blocks = []
        for p in (g+'r',g+'v'):
            loc = by_page[p]
            if len(loc)<4:
                discarded[g] = 'TOO_FEW_COMMON_LINES'
                break
            order = []
            for z in (a,b):
                key = lambda l:z[l]['role']['source_line_start']
                if audit:
                    ix = {key(l):l for l in loc}
                    order.append([ix[k] for k in sorted(ix)] if len(ix)==len(loc) else [])
                else:
                    order.append(sorted(loc,key=key) if len({key(l) for l in loc})==len(loc) else [])
            if not order[0] or order[0]!=order[1]:
                discarded[g] = 'ORDER_DISAGREEMENT_OR_TIE'
                break
            blocks.append((order[0][:2],order[0][-2:]))
        if len(blocks)==2:
            f = {a[l]['fold'] for side in blocks for block in side for l in block}
            assert len(f)==1 and all(a[l]['group']==g for side in blocks for block in side for l in block)
            kept[g] = (next(iter(f)),blocks)
    return kept,discarded


def collect(inventories,blocks):
    out = []
    for side in blocks:
        ends = []
        for block in side:
            bag = defaultdict(Counter)
            for l in block:
                for c,words in inventories[l].items():
                    bag[c].update(words)
            ends.append(bag)
        out.append(ends)
    return out


def relations(left,right,graph,audit):
    out = defaultdict(lambda:[0,0,0])
    for c in sorted(left.keys()&right.keys()):
        a,b = left[c],right[c]
        cases = ((w,z,1) for w,z in product(a.elements(),b.elements())) if audit else (
                 (w,z,n*m) for (w,n),(z,m) in product(a.items(),b.items()))
        for w,z,m in cases:
            if abs(len(w)-len(z))>1:
                continue
            dest = out[c,len(w),len(z)]
            dest[0] += m
            if w==z:
                dest[1] += m
            else:
                near = edits.model.adjacent(w,z) if audit else tuple(sorted((w,z))) in graph
                dest[2] += m*near
    assert all(e+h<=n for n,h,e in out.values())
    return out


def balanced(cases):
    common = set.intersection(*(set(z) for z in cases))
    rates = [F(0)]*4
    weighted = 0
    edits_total = [0]*4
    seen = 0
    ledger = []
    for k in sorted(common):
        z = [a[k] for a in cases]
        count = min(n-h for n,h,_ in z)
        if not count:
            continue
        weighted += count
        seen += 1
        for i,(n,h,e) in enumerate(z):
            rates[i] += F(count*e,n-h)
            edits_total[i] += e
        ledger.append([list(k[0]),k[1],k[2],count,z])
    return dict(matched=weighted,edits=edits_total,strata=seen,ledger=ledger,
                rates=[] if not weighted else [str(x/weighted) for x in rates])


def summarize(groups,seed,audit):
    retained = {g:z for g,z in sorted(groups.items()) if z['matched']}
    n = sum(z['matched'] for z in retained.values())
    hits = [sum(z['edits'][i] for z in retained.values()) for i in range(4)]
    ng = len(retained)
    support = ng>=20 and n>=500 and min(hits)>=35
    out = dict(support=support,groups=ng,matched=n,edit_counts=hits,
               no_shared_strata=sorted(groups.keys()-retained.keys()),ledger=groups)
    if not support:
        return out
    scores = {g:list(map(F,z['rates'])) for g,z in retained.items()}
    overall = [float(sum(r[i] for r in scores.values())/ng) for i in range(4)]
    contrasts,directions = {},{}
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    for name,i in DIRECTIONS.items():
        yes = True
        for j in range(4):
            if i==j:
                continue
            vals = {g:r[i]-r[j] for g,r in scores.items()}
            total = sum(vals.values())
            point = total/ng
            deletion = [(total-x)/(ng-1) for x in vals.values()]
            ran = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in vals.items()],seed)['summary']
            passed = min(point,*deletion)>MARGIN and ran['low']>0
            yes &= passed
            contrasts[name+'-'+COMBINATIONS[j]] = dict(mean=float(point),range=[ran['low'],ran['high']],
                deletion=[float(min(deletion)),float(max(deletion))],passes=passed)
        directions[name] = yes
    return out|dict(rates=dict(zip(COMBINATIONS,overall,strict=True)),contrasts=contrasts,directions=directions)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(z,audit,budget) for v,z in entries.items()}
    roster,rejected = faces(entries,split,audit)
    panels = {v:{m:{} for m in MODES} for v in rows}
    receipts = {}
    for held in sorted({r['fold'] for z in rows.values() for r in z}):
        budget()
        train = {v:[r for r in z if r['fold']!=held and r['group'] not in EXCLUDED] for v,z in rows.items()}
        test = {v:[r for r in z if r['fold']==held and r['group'] in roster] for v,z in rows.items()}
        for v in rows:
            assert not ({r['group'] for r in train[v]}&{r['group'] for r in test[v]})
        stock = set.intersection(*({r['word'] for r in z} for z in train.values()))
        selected = {g:z for g,(k,z) in roster.items() if k==held}
        loci = {l for sides in selected.values() for side in sides for end in side for l in end}
        for m in MODES:
            stage = {w:w for w in stock}
            mapping = {w:prior.spelling(w,audit)[1] if m=='JOINT_EQ' else w for w in stock}
            graph = edits.model.edges({w:w for w in set(mapping.values())},audit,budget)
            for v,z in test.items():
                inv,_ = prior.inventory(z,stock,mapping,stage,loci)
                for g,blocks in sorted(selected.items()):
                    budget()
                    left,right = collect(inv,blocks)
                    panels[v][m][g] = balanced([relations(x,y,graph,audit) for x,y in product(left,right)])
        receipt = dict(fold=held,stock=len(stock),selected_groups=len(selected))
        receipts[str(held)] = receipt
        checkpoint(receipt)
    views = {v:{m:summarize(z,1811000+2*i+j,audit) for j,(m,z) in enumerate(q.items())}
             for i,(v,q) in enumerate(panels.items())}
    all_views = [z for q in views.values() for z in q.values()]
    out = 'UNASSESSABLE_CROSS_FACE_JOIN'
    if all(z['support'] for z in all_views):
        out = 'UNRESOLVED_CROSS_FACE_JOIN'
        for name in DIRECTIONS:
            if all(z['directions'][name] for z in all_views):
                out = name+'_CROSS_FACE_JOIN_FAVORED'
    return dict(outcome=out,decision=dict(status=out),views=views,folds=receipts,
                roster={g:z for g,(_,z) in roster.items()},rejected=rejected,source_policy_counts=policy)


def qualify():
    a,b = {('r',0):Counter(aa=2,ba=1)},{('r',0):Counter(aa=1,ab=1,bb=1,abaa=1)}
    graph = {('aa','ab'),('aa','ba'),('ab','bb'),('ba','bb')}
    for audit in (False,True):
        assert relations(a,b,graph,audit)=={(('r',0),2,2):[9,2,4]}
    key = ('r',0),2,2
    z = balanced([{key:[6,2,2]},{key:[10,2,6]},{key:[9,1,2]},{key:[10,2,4]}])
    assert z['matched']==4 and z['rates']==['1/2','3/4','1/4','1/2']
    entries = {'Z':{},'I':{}}
    split = {'f2':dict(split='train',pages=['f2r','f2v'])}
    for side in ('r','v'):
        for i in range(1,6):
            p = 'f2'+side
            for t in entries.values():
                t[p+'.'+str(i)] = dict(page=p,group='f2',fold=0,role=dict(source_line_start=i))
    x,y = [faces(entries,split,audit) for audit in (False,True)]
    assert x==y and x[0]['f2'][1][0]==(['f2r.1','f2r.2'],['f2r.4','f2r.5'])
    entries['I']['f2v.1']['role']['source_line_start'] = 9
    assert faces(entries,split,True)[1]=={'f2':'ORDER_DISAGREEMENT_OR_TIE'}
    test = {f'G{i}':dict(matched=40,edits=[2,3,8,2],rates=['1/20','3/40','1/5','1/20'])
            for i in range(21)}
    for audit in (False,True):
        assert summarize(test,1811000,audit)['directions']=={'FORWARD':True,'REVERSE':False}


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
                progress.write(encode(row));progress.flush()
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
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['folds'])==5 and len(r['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['independent literal pairs and exact length strata','denominator matching',
                'same rank and discordant rank','full invented audit']))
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
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
