"""Compare matched external-word context for a typed run's exact length class."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1703 as scaffold

flank = scaffold.flank
base, page, edits, aligned, encode = scaffold.base,scaffold.page,scaffold.edits,scaffold.aligned,scaffold.encode
SOURCE = scaffold.SOURCE
OUT = 'results/E1710'
REG = 'data/metadata/E1710_registration.json'
PROTOCOL = 'experiments/E1710_EXTERNAL_NEIGHBOR_RUN_PROTOCOL.md'
CODE = 'tools/E1710.py'
VIEWS = edits.VIEWS
SIGNS = flank.prior.SIGNS
MODELS = flank.MODELS
PANELS = {'KNOWN':(200,20),'INFORMATIVE':(80,12),'ANCHOR':(40,10),'NOVEL':(50,10)}


def extract(entries,audit,budget,owned):
    _, lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return None, None
    anchors = [set(),set()]
    for line in lineage['receipts']:
        locus = line['locus']
        a,b = [entries[v][locus]['tokens'] for v in VIEWS]
        exact = {(i,j) for i,j,h1,h2,_,_ in line['matched'] if h1==h2 and a[i]==b[j]}
        for i,j in exact:
            if (i-1,j-1) in exact and (i+1,j+1) in exact:
                anchors[0].add((locus,i))
                anchors[1].add((locus,j))
    projected = {}
    for k,v in enumerate(VIEWS):
        r = entries[v]
        rows = []
        for row in flank.run_records(r,audit,budget):
            l,i = row[:2]
            words = r[l]['tokens']
            if i<=1 or i>=len(words)-1:
                continue
            key = scaffold.key_row(row,r)
            rows.append((row,key,words[i-1][-1],words[i+1][0],(l,i) in anchors[k]))
        projected[v] = rows
    return projected, dict(common_lines=lineage['lines'],anchored_triplets=len(anchors[0]))


def fit(rows,audit):
    common, contexts = {}, [set(),set()]
    for row,key,left,right,_ in rows:
        k = (row[2],key,flank.category(row))
        common.setdefault(k,row)
        contexts[0].add((*k,left))
        contexts[1].add((*k,right))
    raw = Counter((key,category) for _,key,category in common)
    lr = [Counter((key,edge,category) for _,key,category,edge in c) for c in contexts]
    prior = flank.fit(list(common.values()),audit)
    return raw,lr,prior


def blend(parent,counters):
    totals = [sum(c) for c in counters]
    m = min(totals[1:])
    if not m:
        return (parent,)*3,0
    assert totals[0]>0
    p = tuple(tuple((12*x + m*Fraction(n,totals[i]))/(12+m)
                    for x,n in zip(parent,counts,strict=True)) for i,counts in enumerate(counters))
    assert all(sum(q)==1 and min(q)>0 for q in p)
    return p,m


def predict(item,model):
    row,key,left,right,_ = item
    table,lr,(global_rates,position) = model
    counts = [tuple(table[key,c] for c in range(3)),tuple(lr[0][key,left,c] for c in range(3)),
              tuple(lr[1][key,right,c] for c in range(3))]
    prior = flank.smooth(position[0],flank.row_key(row,0),global_rates)
    _,single,multiple = scaffold.probabilities(prior,counts[0])
    common = tuple((a+b)/2 for a,b in zip(single,multiple,strict=True))
    p,m = blend(common,counts)
    return p,m,sum(counts[0])


def summarize(rows,limits,seed,audit):
    grouped = defaultdict(list)
    for row,ps in rows:
        grouped[row[2]].append((flank.category(row),ps))
    support = dict(runs=len(rows),groups=len(grouped),
                   passes=len(rows)>=limits[0] and len(grouped)>=limits[1])
    if not support['passes']:
        return dict(support=support)
    details = []
    for g,values in sorted(grouped.items()):
        n = len(values)
        ll = [fsum(log2(float(ps[i][k])) for k,ps in values) for i in range(3)]
        expected = [[fsum(float(ps[i][k]) for _,ps in values)/n for k in range(3)] for i in range(3)]
        observed = [sum(y==k for y,_ in values)/n for k in range(3)]
        details.append(dict(group=g,n=n,bits=ll,expected=expected,observed=observed))
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for a,b in flank.PAIRS:
        i,j = MODELS.index(a),MODELS.index(b)
        diffs = [dict(group=d['group'],glyphs=d['n'],gain_bits=d['bits'][i]-d['bits'][j]) for d in details]
        summary = boot(diffs,seed)['summary']
        summary['negative_groups'] = sum(d['gain_bits']<-1e-10 for d in diffs)
        comparisons[a+'-'+b] = summary
    actual = [fsum(r['observed'][k] for r in details)/len(details) for k in range(3)]
    rates = {}
    for i,m in enumerate(MODELS):
        expected = [fsum(r['expected'][i][k] for r in details)/len(details) for k in range(3)]
        rates[m] = dict(expected=expected,passes=abs(expected[1]-actual[1])<=.05 and abs(expected[2]-actual[2])<=.02)
    return dict(support=support,comparisons=comparisons,groups=details,actual=actual,rates=rates)


def forecast(rows,records,folds,seed,audit,budget):
    ledger, panels = [], {k:[] for k in PANELS}
    for fold in sorted(set(folds.values())):
        budget()
        train = [x for x in rows if x[0][3]!=fold]
        test = [x for x in rows if x[0][3]==fold]
        assert not ({x[0][2] for x in train}&{x[0][2] for x in test})
        model = fit(train,audit)
        stock = {edits.word_hash(w) for r in records.values() if r['fold']!=fold for w in r['tokens'][1:]}
        for x in test:
            row,key,left,right,anchor = x
            p,m,n = predict(x,model)
            known, informative, novel = n>0, m>0 and len(set(p))>1, row[4] not in stock
            for k,yes in zip(PANELS,(known,informative,informative and anchor,known and novel),strict=True):
                if yes:
                    panels[k].append((row,p))
            ledger.append([*row,key,left,right,anchor,novel,m,n,[[str(q) for q in v] for v in p]])
    measured = {k:summarize(rows,PANELS[k],seed+i,audit) for i,(k,rows) in enumerate(panels.items())}
    return measured,ledger


def decision(views):
    scored = [r['panels'] for r in views.values()]
    if not all(r[k]['support']['passes'] for r in scored for k in ('KNOWN','INFORMATIVE','ANCHOR')):
        return dict(status='UNASSESSABLE_NEIGHBOR_SUPPORT',context=[],direction=None)
    context = []
    for side in ('LEFT','RIGHT'):
        key = side+'-BASE'
        if all(r['INFORMATIVE']['comparisons'][key]['mean']>.05 and
               r['INFORMATIVE']['comparisons'][key]['low']>1e-10 and
               all(r[k]['comparisons'][key]['mean']>0 for k in ('KNOWN','ANCHOR')) for r in scored):
            context.append(side)
    direction = None
    for side in context:
        stats = [r['INFORMATIVE']['comparisons']['RIGHT-LEFT'] for r in scored]
        if side=='RIGHT' and all(q['mean']>.05 and q['low']>1e-10 for q in stats):
            direction = side
        if side=='LEFT' and all(q['mean']<-.05 and q['high']<-1e-10 for q in stats):
            direction = side
    status = direction+'_NEIGHBOR_ADVANTAGE' if direction else (
        'EXTERNAL_CONTEXT_ADVANTAGE' if context else 'UNRESOLVED_EXTERNAL_CONTEXT')
    return dict(status=status,context=context,direction=direction)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows,scope = extract(entries,audit,budget,owned)
    if rows is None:
        return dict(outcome='UNASSESSABLE_ALIGNMENT')
    results = {s:{} for s in SIGNS}
    for i,v in enumerate(VIEWS):
        for j,s in enumerate(SIGNS):
            subset = [r for r in rows[v] if r[0][5]==s]
            panels,ledger = forecast(subset,entries[v],folds,1710000+100*i+10*j,audit,budget)
            results[s][v] = dict(panels=panels,ledger=ledger)
            checkpoint(dict(sign=s,view=v,support={k:p['support'] for k,p in panels.items()}))
    decisions = {s:decision(v) for s,v in results.items()}
    return dict(outcome=decisions['i']['status'],decisions=decisions,signs=results,
                alignment=scope,source_policy_counts=policy)


def qualify():
    prior = (Fraction(1,3),)*3
    p,m = blend(prior,[(6,4,0),(60,40,0),(3,2,0)])
    assert m==5 and len(set(p))==1
    p,m = blend(prior,[(6,4,0),(0,0,0),(3,2,0)])
    assert m==0 and p==(prior,)*3
    p,m = blend(prior,[(6,4,0),(4,0,0),(0,4,0)])
    assert m==4 and p[1][0]>p[0][0] and p[2][1]>p[0][1]
    assert len(aligned.edit.coverage.setup.layout_metadata())==2


def fixture():
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in flank.prior.bound.fixture():
        words = ['dalo']*len(row['tokens'])
        cycle = ((row['source_line_start']-1)//45)%4
        if cycle<2:
            words[1:4] = ['dar' if cycle==0 else 'das','dain' if cycle==0 else 'daiin','ral']
        else:
            words[1:4] = ['dar','del' if cycle==2 else 'deel','ral' if cycle==2 else 'sal']
        units = [['A'+codes[aligned.edit.ALPHABET.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,
            error_type=type(error).__name__,error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert {s:x['direction'] for s,x in r['decisions'].items()}=={'i':'LEFT','e':'RIGHT'}
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact matched masses, constant and missing-edge fallbacks','actual metadata loader',
                'opposed forecasts in invented views and stable triplets','full independent audit']))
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
