"""Matched literal-letter and grouped-unit within-word reference shuffles."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from pathlib import Path
import gzip
import json
import random
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1622 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,edits = prior.base,prior.encode,prior.edits
OUT = 'results/E1623'
REG = 'data/metadata/E1623_registration.json'
PROTOCOL = 'experiments/E1623_RUN_UNIT_SHUFFLE_PROTOCOL.md'
SOURCE = prior.SOURCE
MODES = ('NATIVE','GROUPED','LITERAL')
SIGNS = ('i','e')
MARGIN = Fraction(1,20)


def shuffle(parts,rng,audit):
    if audit:
        order = list(range(len(parts)))
        for i in reversed(range(1,len(order))):
            j = rng.randrange(i+1)
            order[i],order[j] = order[j],order[i]
        return ''.join(parts[i] for i in order)
    out = list(parts)
    for i in reversed(range(1,len(out))):
        j = rng.randrange(i+1)
        out[i],out[j] = out[j],out[i]
    return ''.join(out)


def project(records,shared,audit,budget):
    rows,lines = [],[]
    for locus,r in sorted(records.items()):
        budget()
        words,spans = r['tokens'],r['spans']
        g,p = r['group'],r['page']
        excluded = 0
        for i,(w,ss) in enumerate(zip(words,spans,strict=True),1):
            if not re.fullmatch(r'[a-z]+',w):
                excluded += 1
                continue
            if not any(s in w for s in SIGNS):
                continue
            if audit:
                owners = {k:j for j,s in enumerate(ss) for k in range(s['start'],s['end'])}
                chunks = tuple(''.join(w[k] for k in keys) for _,keys in groupby(range(len(w)),owners.__getitem__))
            else:
                chunks = tuple(w[s['start']:s['end']] for s in ss)
            assert ''.join(chunks)==w and len(chunks)==len(ss)
            rows.append(dict(group=g,page=p,locus=locus,position=i,word=w,parts=chunks,shared=locus in shared))
        lines.append(dict(locus=locus,group=g,page=p,identity=r['identity'],words=len(words),
                          excluded=excluded,tail_sha256=edits.sha256(encode(words)).hexdigest(),
                          spans_sha256=edits.sha256(encode(spans)).hexdigest()))
    return rows,lines


def cohort(rows,mode,seed,audit,budget):
    rng = random.Random(seed)
    groups = {s:defaultdict(Counter) for s in SIGNS}
    shared = {s:defaultdict(Counter) for s in SIGNS}
    digest = edits.sha256()
    for i,r in enumerate(rows):
        if i%1000==0:
            budget()
        w = r['word']
        if mode!='NATIVE':
            w = shuffle(r['parts'] if mode=='GROUPED' else w,rng,audit)
        digest.update(w.encode('ascii'))
        digest.update(b' ')
        for glyph,_,n in prior.prior.word_runs(w,audit):
            groups[glyph][r['group']][n] += 1
            if r['shared']:
                shared[glyph][r['group']][n] += 1
    cells = {}
    for label,counts in [('ALL',groups),('EXACT_SHARED',shared)]:
        cells[label] = {}
        for s,gs in counts.items():
            groups_exact = {g:dict(sorted(c.items())) for g,c in sorted(gs.items())}
            if groups_exact:
                per_group = [prior.prior.moments(c) for c in groups_exact.values()]
                n = len(per_group)
                p,q = (sum(x[i] for x in per_group)/n for i in (0,1))
                cells[label][s] = dict(groups=groups_exact,runs=sum(sum(c.values()) for c in groups_exact.values()),
                                        s2=str(p),s3=str(q),delta=str(p*p-q))
            else:
                cells[label][s] = dict(groups={},runs=0,s2=None,s3=None,delta=None)
    return dict(seed=seed,projected_words_sha256=digest.hexdigest(),cells=cells)


def mobility(rows,glyph,shared):
    movable = [r for r in rows if (not shared or r['shared']) and
               2<=r['word'].count(glyph)<len(r['word'])]
    return dict(words=len(movable),groups=len({r['group'] for r in movable}))


def compare(actual,references,label,glyph):
    x = Fraction(actual['cells'][label][glyph]['delta'])
    values = sorted(Fraction(d['cells'][label][glyph]['delta']) for d in references)
    median = values[len(values)//2]
    return dict(native=str(x),median=str(median),min=str(values[0]),max=str(values[-1]),difference=str(x-median),
                within_margin=abs(x-median)<=MARGIN,
                strong_miss=abs(x-median)>MARGIN and (x<values[0] or x>values[-1]),
                native_at_or_above=sum(y<=x for y in values),
                native_at_or_below=sum(y>=x for y in values))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,draws=39,limits=(100,15)):
    entries,policy = prior.read_records(raw,split,folds,audit,budget,owned)
    a,b = (entries[v] for v in edits.VIEWS)
    shared = set()
    for locus in a.keys() & b.keys():
        assert all(a[locus][k]==b[locus][k] for k in ('group','page','fold'))
        if a[locus]['tokens']==b[locus]['tokens']:
            shared.add(locus)
    assert owned or len(shared)==441
    views = {}
    for i,(v,records) in enumerate(entries.items()):
        rows,lines = project(records,shared,audit,budget)
        native = cohort(rows,'NATIVE',0,audit,budget)
        support = {}
        for label in native['cells']:
            support[label] = {}
            for s,n in native['cells'][label].items():
                m = mobility(rows,s,label=='EXACT_SHARED')
                n0,g0 = (120,15) if label=='EXACT_SHARED' else (200,20)
                if owned:
                    n0,g0 = 1,1
                passed = n['runs']>=n0 and len(n['groups'])>=g0 and m['words']>=limits[0] and m['groups']>=limits[1]
                support[label][s] = m | dict(runs=n['runs'],run_groups=len(n['groups']),passes=passed)
        views[v] = dict(lines=lines,support=support,native=native,references={},comparisons={})
        checkpoint(dict(stage='SHUFFLE_SUPPORT',view=v,support=support))
        if not any(r['passes'] for cell in support.values() for r in cell.values()):
            continue
        for m,mode in enumerate(MODES[1:]):
            refs = []
            for d in range(draws):
                budget()
                seed = 1623000+1000*i+100*m+d
                refs.append(cohort(rows,mode,seed,audit,budget))
            views[v]['references'][mode] = refs
            views[v]['comparisons'][mode] = {label:{s:compare(native,refs,label,s) for s,r in cell.items() if r['passes']}
                                              for label,cell in support.items()}
            checkpoint(dict(stage='REFERENCE_COMPLETE',view=v,mode=mode,
                            hashes=[r['projected_words_sha256'] for r in refs]))
    decisions = {}
    for s in SIGNS:
        cases = [(v,label) for v,d in views.items() for label in d['support']]
        if not all(views[v]['support'][label][s]['passes'] for v,label in cases):
            decisions[s] = 'UNASSESSABLE_SHUFFLE_SUPPORT'
            continue
        control = {mode:[views[v]['comparisons'][mode][label][s] for v,label in cases] for mode in MODES[1:]}
        grouped,letter = control['GROUPED'],control['LITERAL']
        close_g,close_l = (all(r['within_margin'] for r in d) for d in (grouped,letter))
        miss_g,miss_l = (all(r['strong_miss'] for r in d) for d in (grouped,letter))
        decisions[s] = ('GROUPED_INVENTORY_SUFFICIENT_AT_MARGIN' if close_g and miss_l else
                        'LITERAL_INVENTORY_SUFFICIENT_AT_MARGIN' if close_l else
                        'BOTH_INVENTORY_REFERENCES_MISS' if miss_g and miss_l else 'UNRESOLVED_INVENTORY_REFERENCE')
    return dict(outcome='SHUFFLE_REFERENCE_DECISIONS',decisions=decisions,views=views,
                exact_shared_loci=sorted(shared),source_policy_counts=policy)


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        for seed in range(25):
            parts = ('ii','a','b','c','d')
            x = shuffle(parts,random.Random(seed),False)
            assert x==shuffle(parts,random.Random(seed),True) and Counter(x)==Counter('iiabcd') and 'ii' in x
        rows = [dict(word='iiabcd',parts=('ii','a','b','c','d'),group='owned',shared=True)]*100
        noop = lambda *args:None
        g = cohort(rows,'GROUPED',11,False,noop)
        l = cohort(rows,'LITERAL',11,False,noop)
        assert g==cohort(rows,'GROUPED',11,True,noop) and l==cohort(rows,'LITERAL',11,True,noop)
        assert Fraction(g['cells']['ALL']['i']['delta'])==1
        assert Fraction(l['cells']['ALL']['i']['delta'])<Fraction(1,2)
        raw,split,folds = prior.fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,3,(1,1))
            assert all('GROUPED' in d['references'] for d in r['views'].values())
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refuse = evaluate(raw,split,folds,False,noop,noop,True,3,(10000,15))
        assert set(refuse['decisions'].values())=={'UNASSESSABLE_SHUFFLE_SUPPORT'}
        checks = dict(status='PASS',source_payload_reads=0,exact_letter_bags=True,grouped_piece_retention=True,
                      known_answer_separation=True,independent_index_replay=True,gzip_json_lines=True,
                      shared_and_support_refusal=True,complete_candidate=True,maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error)))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1623.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = edits.read_archive(p,digest,True)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
