"""Enumerate a fixed width-code family and certify exact collisions."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1706 as control

base, page, encode = control.base, control.page, control.encode
historical = control.historical.historical
SOURCE = historical.SOURCE
OUT = 'results/E1709'
REG = 'data/metadata/E1709_registration.json'
PROTOCOL = 'experiments/E1709_FIXED_WIDTH_CODE_CONTROL_PROTOCOL.md'
NEXT = 'experiments/20261107_POST_E1708_TRAIN_PRESELECTION.md'
CODE = 'tools/E1709.py'
MARK = '\0'
MARK_RUN = re.compile(MARK+'+')


def project(raw,audit,budget,owned):
    words = {v:defaultdict(Counter) for v in historical.FORMS}
    statuses, pages, lines, ids = Counter(), set(), set(), set()
    excluded, pending = [], []
    lineage = sha256()
    current, previous = None, -1

    def flush():
        for i,texts in enumerate(pending):
            if i and texts is not None:
                for v,w in texts.items():
                    assert MARK not in w
                    words[v][w][current[0],i==len(pending)-1] += 1

    for i,line in enumerate(raw.splitlines()):
        if i%500==0:
            budget()
        r = json.loads(line)
        rid,start = r['record_id'],r['byte_start']
        p,l = r['page_event_path'],r['line_event_path']
        assert rid not in ids and start>previous
        ids.add(rid)
        previous = start
        statuses[r['status']] += 1
        texts = None
        if r['status']=='accepted':
            assert p and l
            pages.add(p)
            kind, marks, chunks = r['class'], r['spans'], r['outside_chunks']
            assert len(chunks)==len(marks)+1
            assert kind in ('unchanged','marked_changed') and (kind=='marked_changed')==bool(marks)
            assert bool(marks)==(r['facs']!=r['dipl'])
            statuses[kind] += 1
            texts = {}
            for v in historical.FORMS:
                changes = [m[v]['text'] for m in marks]
                assert all(changes)
                w,_ = historical.spans(chunks,changes,audit)
                assert w==r[v] and w
                texts[v] = w
            lineage.update(encode([rid,start,p,l,kind,texts]))
        else:
            assert r['status']=='excluded' and r['reason']
            excluded.append([rid,start,p,l,r['reason']])
        if p and l:
            key = (p,l)
            if key!=current:
                flush()
                assert key not in lines
                lines.add(key)
                current,pending = key,[]
            pending.append(texts)
    flush()
    assert owned or (dict(statuses)=={'accepted':59158,'excluded':4068,'unchanged':37883,'marked_changed':21275}
                     and len(pages)==123)
    return words,dict(statuses=dict(statuses),exclusions=excluded,pages=len(pages),digest=lineage.hexdigest())


def literal_profiles(words,audit,budget):
    literal, index = control.empty_projection(), defaultdict(set)
    for i,(w,sites) in enumerate(sorted(words.items())):
        if i%1000==0:
            budget()
        for c in set(w):
            if c.isalpha():
                index[c].add(w)
        for c,a,b in historical.groups_of(w,audit):
            if c.isalpha() and a and b<len(w):
                scaffold = w[:a],w[b:]
                for (p,last),n in sites.items():
                    literal[c][p,(*scaffold,last)][b-a] += n
    return literal,index


def mark_runs(w,audit):
    if not audit:
        return [(m.start(),m.end()) for m in MARK_RUN.finditer(w) if m.start() and m.end()<len(w)]
    spans = []
    start = w.find(MARK)
    while start >= 0:
        stop = start+1
        while stop < len(w) and w[stop] == MARK:
            stop += 1
        if start and stop < len(w):
            spans.append((start,stop))
        start = w.find(MARK,stop)
    return spans


def encoded_word(w,code,audit):
    return ''.join(code.get(c,c) for c in w) if audit else w.translate(str.maketrans(code))


def compress(z):
    return {k:v for k,v in z.items() if k not in ('group_counts','repeat_counts')}


def law(words, candidates, frequencies, code, audit, budget):
    mapping = str.maketrans(code)
    cells, forms = defaultdict(Counter), {}
    for i,w in enumerate(sorted(candidates)):
        if i%2000==0:
            budget()
        encoded = encoded_word(w,code,True) if audit else w.translate(mapping)
        n = frequencies[w]
        total,best,types = forms.get(encoded,(0,0,0))
        forms[encoded] = total+n,max(best,n),types+1
        for a,b in mark_runs(encoded,audit):
            flank = encoded[:a],encoded[b:]
            for (p,last),count in words[w].items():
                cells[p,(*flank,last)][b-a] += count
    result = control.signature(cells,audit) if cells else dict(runs=0,groups=0,repeated=0,repeat_groups=0,
                                                              paid=0,supported=False,D=None,floor=None,joint=False)
    collisions = [(w,a-b,t) for w,(a,b,t) in forms.items() if t>1]
    collision = dict(code_form_classes=len(collisions),source_types=sum(t for _,_,t in collisions),
                     forced_token_errors=sum(a for _,a,_ in collisions))
    if result['joint']:
        collision['examples'] = [[sha256(encode(w)).hexdigest(),error,t]
                                 for w,error,t in sorted(collisions,key=lambda x:(-x[1],x[0]))[:12]]
    return compress(result) | dict(collision=collision)


def label(c):
    return f'U+{ord(c):04X}'


def view_run(words,view,audit,budget,checkpoint):
    raw,index = literal_profiles(words,audit,budget)
    baseline = {c:compress(control.signature(z,audit)) for c,z in sorted(raw.items())}
    admitted = sorted(c for c,z in baseline.items() if z['runs']>=200 and z['groups']>=20)
    assert len(admitted)*(len(admitted)-1)<=4096
    frequencies = {w:sum(sites.values()) for w,sites in words.items()}
    doubles, collapsed = {}, {}
    for c in admitted:
        stats = law(words,index[c],frequencies,{c:MARK*2},audit,budget)
        z = baseline[c]
        assert all(stats[k]==z[k] for k in ('runs','groups','repeated','repeat_groups','paid','supported','floor'))
        assert stats['collision']['forced_token_errors']==0
        double_stats = control.signature({key:Counter({2*n:x for n,x in hist.items()})
                                        for key,hist in raw[c].items()},audit)
        assert stats['D']==double_stats['D']
        doubles[label(c)] = stats
    checkpoint(dict(view=view,stage='DOUBLES',admitted=len(admitted)))
    for i,(a,b) in enumerate(permutations(admitted,2)):
        if i%25==0:
            budget()
            checkpoint(dict(view=view,stage='PAIRS',completed=i))
        code = {a:MARK,b:MARK*2}
        collapsed[label(a)+'|'+label(b)] = law(words,index[a]|index[b],frequencies,code,audit,budget)
    return dict(source_types=len(words),source_words=sum(frequencies.values()),
                baseline={label(c):v for c,v in baseline.items()}, doubles=doubles, collapse=collapsed,
                double_hits=[k for k,v in doubles.items() if v['joint']],
                collapse_hits=[k for k,v in collapsed.items() if v['joint']])


def evaluate(raw,audit,budget,checkpoint,owned):
    words,lineage = project(raw,audit,budget,owned)
    del raw
    results = {v:view_run(z,v,audit,budget,checkpoint) for v,z in words.items()}
    code = ('SIMPLE_DOUBLE_WITNESS' if any(z['double_hits'] for z in results.values()) else
            'COLLAPSE_ONLY_WITNESS' if any(z['collapse_hits'] for z in results.values()) else
            'NO_WIDTH_CODE_WITNESS' if any(q['supported'] for z in results.values() for q in z['collapse'].values()) else
            'UNASSESSABLE_WIDTH_CODE_SUPPORT')
    return dict(outcome=code,views=results,lineage=lineage)


def fixture():
    extra = 'cdefghijklmopqrstuv wz'.replace(' ','')
    for p in range(123):
        for j in range(512):
            index = p*512+j
            common = dict(record_id=f'owned{index}',byte_start=index*3,page_event_path=f'p{p}',
                          line_event_path=f'l{p}-{j//16}')
            if j%61==0:
                yield common | dict(status='excluded',reason='invented')
                continue
            suffix = str((j//4+p%10)%191)
            if j%8<4:
                c = 'x' if j%4==1 else 'y'
            else:
                c = extra[(j//8+p)%len(extra)]
            w = 'a'+c+'b'+suffix
            yield common | dict(status='accepted',**{'class':'unchanged'},facs=w,dipl=w,outside_chunks=[w],spans=[])


def qualify():
    code = {'x':MARK,'y':MARK*2}
    assert encoded_word('axxb',code,True)==encoded_word('ayb',code,False)
    assert mark_runs(MARK+'a'+MARK*3+'b'+MARK,False)==mark_runs(MARK+'a'+MARK*3+'b'+MARK,True)==[(2,5)]
    for length in range(8):
        for bits in range(1<<length):
            word = ''.join(MARK if bits&(1<<i) else 'b' for i in range(length))
            assert mark_runs(word,False)==mark_runs(word,True)
    pairs = {'axxb':Counter({('p',False):7}), 'ayb':Counter({('p',False):3})}
    result = law(pairs,set(pairs),{'axxb':7,'ayb':3},code,False,lambda:None)
    assert result['collision']==dict(code_form_classes=1,source_types=2,forced_token_errors=3)
    assert law(pairs,set(pairs),{'axxb':7,'ayb':3},code,True,lambda:None)==result
    control.qualify()


def run_once(path,digest,out,audit,freeze,owned=False):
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
            result = evaluate(historical.historical.read(path,digest),audit,budget,checkpoint,owned)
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
        for row in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['outcome']=='COLLAPSE_ONLY_WITNESS'
    assert all('U+0078|U+0079' in z['collapse_hits'] and len(z['collapse'])>=400 for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['255 exhaustive marker scans','exact width emissions and decoded-word collision floor','62976 invented source events',
                'over 400 candidate codes per reading','both independent complete comparisons']))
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
    for path in (REG,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__=='__main__':
    main()
