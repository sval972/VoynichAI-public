"""Calibrate literal run duration under an explicitly marked historical intervention."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from math import fsum
from pathlib import Path
import gzip
import json
import random
import re
import subprocess
import sys
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1602 as historical
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode = historical.base,historical.encode
OUT = 'results/E1629'
REG = 'data/metadata/E1629_registration.json'
PROTOCOL = 'experiments/E1629_HISTORICAL_RUN_INTERVENTION_PROTOCOL.md'
SOURCE = {historical.ALIGNED:historical.SOURCES[historical.ALIGNED]}
FORMS = historical.historical.FORMS


def spans(chunks,changes,audit):
    ends,starts = [],[]
    pos = 0
    for before,change in zip(chunks,changes):
        pos += len(before)
        starts.append(pos)
        pos += len(change)
        ends.append(pos)
    if audit:
        rebuilt = chunks[0]+''.join(m+c for m,c in zip(changes,chunks[1:],strict=True))
    else:
        rebuilt = ''.join(c+m for c,m in zip(chunks,[*changes,''],strict=True))
    return rebuilt,list(zip(starts,ends,strict=True))


def groups_of(word,audit):
    if audit:
        yield from ((m.group()[0],m.start(),m.end()) for m in re.finditer(r'(.)\1*',word,re.DOTALL))
    else:
        start = 0
        for c,run in groupby(word):
            n = sum(1 for _ in run)
            yield c,start,start+n
            start += n


def project(raw,audit,budget,owned):
    counts = {v:defaultdict(lambda:defaultdict(Counter)) for v in FORMS}
    locations = {v:defaultdict(Counter) for v in FORMS}
    statuses,seen,ledger,excluded = Counter(),set(),[],[]
    pages,lines = {},{}
    previous = -1
    for j,line in enumerate(raw.splitlines()):
        if j%1000==0:
            budget()
        r = json.loads(line)
        rid,start = r['record_id'],r['byte_start']
        assert rid not in seen and start>previous
        seen.add(rid)
        previous = start
        p,l = r['page_event_path'],r['line_event_path']
        status = r['status']
        statuses[status] += 1
        if status=='excluded':
            assert r['reason']
            excluded.append([rid,start,p,l,r['reason']])
            continue
        assert status=='accepted' and p and l
        kind = r['class']
        statuses[kind] += 1
        chunks,annotated = r['outside_chunks'],r['spans']
        assert len(chunks)==len(annotated)+1
        assert kind in ('unchanged','marked_changed') and (kind=='marked_changed')==bool(annotated)==(r['facs']!=r['dipl'])
        geometry = {}
        for v in FORMS:
            changes = [s[v]['text'] for s in annotated]
            assert all(changes)
            w,marks = spans(chunks,changes,audit)
            assert w and w==r[v]
            geometry[v] = marks
            for c,a,b in groups_of(w,audit):
                if not unicodedata.category(c).startswith('L'):
                    continue
                counts[v][c][p][b-a] += 1
                inside = any(x<=a<b<=y for x,y in marks)
                touches = any(a<y and x<b for x,y in marks)
                position = 'INSIDE_MARK' if inside else 'CROSSES_MARK' if touches else 'OUTSIDE_MARK'
                locations[v][c][position] += 1
        pi = pages.setdefault(p,len(pages))
        li = lines.setdefault(l,len(lines))
        ledger.append([rid,start,pi,li,kind,sha256(encode([r['facs'],r['dipl'],geometry])).hexdigest()])
    assert owned or dict(statuses)==historical.historical.historical.EXPECTED and len(pages)==123
    lineage = dict(statuses=dict(statuses),pages=list(pages),lines=list(lines),accepted=ledger,excluded=excluded,
                   unicode_version=unicodedata.unidata_version)
    return counts,locations,lineage


def rate(c):
    n = sum(c.values())
    return tuple(Fraction(sum(v for k,v in c.items() if k>=j),n) for j in (2,3))


def discrepancy(rates,adder):
    m = len(rates)
    a,b = (adder(r[i] for r in rates)/m for i in (0,1))
    return a*a-b


def evaluate(raw,audit,budget,checkpoint,owned=False,limits=(300,20),draws=2000):
    counts,locations,lineage = project(raw,audit,budget,owned)
    left,right = (counts[v] for v in FORMS)
    symbols,series = {},{}
    for c in sorted(left.keys() | right.keys()):
        a,b = left.get(c,{}),right.get(c,{})
        paired = sorted(a.keys() & b.keys())
        n,m = (sum(sum(s[p].values()) for p in paired) for s in (a,b))
        support = min(n,m)>=limits[0] and len(paired)>=limits[1]
        row = dict(paired_pages=paired,paired_runs=dict(zip(FORMS,(n,m),strict=True)),passes=support,
                   unpaired_pages={FORMS[0]:sorted(a.keys()-b.keys()),FORMS[1]:sorted(b.keys()-a.keys())},
                   counts={v:{p:dict(sorted(x.items())) for p,x in sorted(z.items())}
                           for v,z in zip(FORMS,(a,b),strict=True)},
                   mark_locations={v:dict(locations[v].get(c,{})) for v in FORMS})
        symbols[c] = row
        if support:
            rates = {v:{p:rate(z[p]) for p in paired} for v,z in zip(FORMS,(a,b),strict=True)}
            exact = {v:discrepancy(list(rates[v].values()),sum) for v in FORMS}
            delta = exact[FORMS[0]]-exact[FORMS[1]]
            row.update(exact={v:str(q) for v,q in exact.items()},delta_exact=str(delta))
            series[c] = {v:{p:tuple(map(float,r)) for p,r in rs.items()} for v,rs in rates.items()}
    checkpoint(dict(stage='HISTORICAL_RUN_SUPPORT',symbols=len(symbols),eligible=len(series),statuses=lineage['statuses']))
    if not series:
        return dict(outcome='UNASSESSABLE_HISTORICAL_RUN_SUPPORT',symbols=symbols,lineage=lineage)
    rng = random.Random(1629000)
    pages = sorted(lineage['pages'])
    indices,sampled,maxima = [],defaultdict(list),[]
    adder = sum if audit else fsum
    for k in range(draws):
        if k%50==0:
            budget()
        d = [rng.randrange(len(pages)) for _ in pages]
        indices.append(d)
        resample = [pages[i] for i in d]
        centered = []
        for c,forms in series.items():
            selected = [[rs[p] for p in resample if p in rs] for rs in forms.values()]
            assert all(selected)
            a,b = (discrepancy(rs,adder) for rs in selected)
            change = a-b
            sampled[c].append(change)
            centered.append(abs(change-float(Fraction(symbols[c]['delta_exact']))))
        maxima.append(max(centered))
    band = sorted(maxima)[(95*draws+99)//100-1]
    introduced,removed = [],[]
    margin = Fraction(3,100)
    for c,row in symbols.items():
        if c not in series:
            continue
        a,b = (Fraction(row['exact'][v]) for v in FORMS)
        d = a-b
        lo,hi = float(d)-band,float(d)+band
        row['simultaneous_interval'] = [lo,hi]
        order = sorted(sampled[c])
        row['pointwise_interval'] = [order[(draws+39)//40-1],order[(39*draws+39)//40-1]]
        if a>margin>=b and d>margin and lo>1e-10:
            introduced.append(c)
        if b>margin>=a and -d>margin and hi<-1e-10:
            removed.append(c)
    status = 'MARKED_INTERVENTION_CHANGES_RUN_OBSTRUCTION' if introduced or removed else 'NO_ROBUST_HISTORICAL_RUN_CROSSING'
    return dict(outcome=status,symbols=symbols,lineage=lineage,introduced=introduced,removed=removed,
                simultaneous_halfwidth=band,max_centered_shifts=maxima,draw_indices=indices)


def fixture():
    out = []
    for p in range(4):
        for i in range(10):
            j = p*10+i
            paired = ('aa','a') if i<8 else ('a','a')
            marked = paired[0]!=paired[1]
            out.append(dict(record_id=f'owned{j}',byte_start=3*j,page_event_path=f'p{p}',line_event_path=f'l{p}',
                            status='accepted',**{'class':'marked_changed' if marked else 'unchanged'},
                            facs=paired[0],dipl=paired[1],outside_chunks=['',''] if marked else [paired[0]],
                            spans=[dict(facs=dict(text=paired[0]),dipl=dict(text=paired[1]))] if marked else []))
    out.append(dict(record_id='excluded',byte_start=1000,page_event_path='p3',line_event_path='l3',
                    status='excluded',reason='invented barrier'))
    return b''.join(map(encode,out))


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        w = 'ááaa\u0301\u0301ꝛ'
        assert list(groups_of(w,True))==list(groups_of(w,False))
        assert spans(['a','b','c'],['nn','rr'],False)==spans(['a','b','c'],['nn','rr'],True)==('annbrrc',[(1,3),(4,6)])
        p = folder+'/invented.jsonl.gz'
        raw = fixture()
        with (ROOT/p).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(historical.read(p,base.sha(p)),audit,noop,noop,True,(10,3),200)
            assert r['introduced']==['a'] and not r['removed']
            assert r['lineage']['statuses']['excluded']==1
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        assert evaluate(raw,False,noop,noop,True)['outcome']=='UNASSESSABLE_HISTORICAL_RUN_SUPPORT'
        checks = dict(status='PASS',source_payload_reads=0,aligned_mark_reconstruction=True,
                      unicode_literal_runs=True,known_intervention_crossing=True,paired_simultaneous_band=True,
                      gzip_json_lines=True,support_refusal=True,complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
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
    for path in (REG,PROTOCOL,'tools/E1629.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='DERIVED_HISTORICAL_ONLY'))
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
            result = evaluate(historical.read(p,digest),audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
