"""Test reversible word-final variants against an exact count-matched placement."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from math import fsum
from pathlib import Path
from random import Random
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1905 as prose

base,page,encode = prose.base,prose.page,prose.encode
partition,SOURCE,LANGUAGES = prose.partition,prose.SOURCE,prose.LANGUAGES
CODE = 'tools/E1907.py'
OUT = 'results/E1907'
REG = 'data/metadata/E1907_registration.json'
PROTOCOL = 'experiments/E1907_TERMINAL_VARIANT_PLACEMENT_PROTOCOL.md'
MODES = ('FINAL','MATCHED')
FIRST_VARIANT = 0xE000
MARGIN = .025


def mark(sign):
    return chr(FIRST_VARIANT+ord(sign)-ord('a'))


def decode(word):
    return ''.join(chr(ord(c)-FIRST_VARIANT+ord('a')) if FIRST_VARIANT<=ord(c)<FIRST_VARIANT+26 else c for c in word)


def variants(locus,words,selected,audit):
    expected = Counter(w[-1] for w in words if w[-1] in selected)
    final = tuple(w[:-1]+mark(w[-1]) if w[-1] in selected else w for w in words)
    locations = defaultdict(list)
    for i,w in enumerate(words):
        for j,c in enumerate(w):
            if c in expected:
                rank = sha256(encode(['E1907',locus,c,i,j])).digest()
                locations[c].append((rank,i,j))
    targets = {}
    for c,num in expected.items():
        for _,i,j in sorted(locations[c])[:num]:
            targets[i,j] = mark(c)
    matched = tuple(''.join(targets.get((i,j),c) for j,c in enumerate(w)) for i,w in enumerate(words))
    assert tuple(map(decode,matched))==tuple(map(decode,final))==words
    assert Counter(''.join(final))==Counter(''.join(matched))
    if audit:
        for c,num in expected.items():
            observed = [(i,j) for i,w in enumerate(matched) for j,x in enumerate(w) if x==mark(c)]
            assert len(observed)==num
            last = max((sha256(encode(['E1907',locus,c,i,j])).digest(),i,j) for i,j in observed)
            assert all((rank,i,j)>last for rank,i,j in locations[c] if (i,j) not in observed)
    escaped_terminal = sum(j!=len(words[i])-1 for i,j in targets)
    return dict(FINAL=final,MATCHED=matched),sum(expected.values()),escaped_terminal


def law(samples,audit):
    rows = [dict(locus=l,i=i,word=w) for l,t in samples for i,w in enumerate(t[1:],1)]
    return partition.LineLaw([dict(tokens=words) for _,words in samples],rows,audit)


def fit_scores(samples,query,audit,budget):
    freq = Counter(c for _,words in samples for word in words for c in word)
    assert len(freq)>=5
    selected = sorted(freq,key=lambda c:(-freq[c],c))[:5]
    maps = [variants(l,w,selected,audit)[0] for l,w in samples]
    trial = [(l,*variants(l,w,selected,audit)) for l,w in query]
    grouped = defaultdict(lambda:defaultdict(list))
    decisions = {}
    for mode in MODES:
        model = law([(l,m[mode]) for (l,_),m in zip(samples,maps,strict=True)],audit)
        digest = sha256()
        for locus,word_variants,_,_ in trial:
            words = word_variants[mode]
            cuts = tuple(accumulate(map(len,words[:-1])))
            results = model.score(''.join(words),cuts,budget)
            digest.update(encode([locus,cuts,[r['predicted'] for r in results]]))
            grouped[locus[0]][mode].append(results)
        decisions[mode] = digest.hexdigest()
        model.log_symbol.cache_clear()
        del model
        gc.collect()
    counts = dict(marked=sum(n for _,_,n,_ in trial),interior=sum(k for _,_,_,k in trial))
    return grouped,dict(letters=selected,decisions=decisions,**counts)


def evaluate(pool,paragraphs,language,audit,budget,checkpoint):
    groups,keep = prose.prepare(pool)
    inventory = dict(paragraphs=paragraphs,query_groups=groups,
                     all_windows_by_group={g:len(z) for g,z in sorted(pool.items())})
    if len(groups)!=22:
        return dict(support=False,inventory=inventory)
    ledger,fits = {},{}
    for fold in range(5):
        fit_groups = [g for i,g in enumerate(groups) if i%5!=fold]
        held = [g for i,g in enumerate(groups) if i%5==fold]
        assert set(fit_groups).isdisjoint(held)
        samples = prose.fitting(fit_groups,keep)
        query = [case for g in held for case in keep[g][:12]]
        output,info = fit_scores(samples,query,audit,budget)
        fits[str(fold)] = info | dict(held_groups=held,fit_words=len(samples)*prose.N_WORDS,
            fit_hash=sha256(encode([l for l,_ in samples])).hexdigest(),query=len(query),
            target_hash=sha256(encode([l for l,_ in query])).hexdigest())
        checkpoint(dict(language=language,fold=fold,**fits[str(fold)]))
        for g,scores in output.items():
            ledger[g] = {mode:{law_name:dict(
                score=fsum(row[i]['score']/prose.N_WORDS for row in rows)/len(rows),
                exact=sum(row[i]['exact'] for row in rows)/len(rows))
                for i,law_name in enumerate(prose.LAWS)} for mode,rows in scores.items()}
            assert ledger[g]['FINAL']['WIDTH']==ledger[g]['MATCHED']['WIDTH']
    marked = sum(z['marked'] for z in fits.values())
    interior = sum(z['interior'] for z in fits.values())
    effects = {}
    delta = {mode:{g:m[mode]['EDGE']['score']-m[mode]['SPELL']['score'] for g,m in ledger.items()} for mode in MODES}
    delta['SHIFT'] = {g:delta['FINAL'][g]-delta['MATCHED'][g] for g in ledger}
    for i,(key,values) in enumerate(delta.items()):
        effects[key] = partition.effects.effect(values,1907000+100*LANGUAGES.index(language)+i,audit)[0]
    models = {mode:{name:{metric:fsum(r[mode][name][metric] for r in ledger.values())/len(ledger)
                          for metric in ('score','exact')} for name in prose.LAWS} for mode in MODES}
    return dict(support=marked>=200 and 10*interior>=3*marked,inventory=inventory,fits=fits,ledger=ledger,
                marked=marked,interior=interior,effects=effects,models=models)


def decisive(e,direction):
    return (min(direction*e['mean'],*(direction*z for z in e['deletion']))>MARGIN
            and min(direction*z for z in e['range'])>0)


def decide(panels):
    if not all(p['support'] for p in panels.values()):
        return 'UNASSESSABLE'
    positive = all(decisive(p['effects']['SHIFT'],1) for p in panels.values())
    if positive and all(decisive(p['effects']['FINAL'],1) and decisive(p['effects']['MATCHED'],-1)
                        for p in panels.values()):
        return 'REVERSES'
    if positive:
        return 'ADDS'
    if all(decisive(p['effects']['SHIFT'],-1) for p in panels.values()):
        return 'WEAKENS'
    return 'OPEN'


def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            panels = {}
            for language,(path,digest) in zip(LANGUAGES,sources.items(),strict=True):
                budget()
                journal.write(encode(dict(path=path,sha256=digest,language=language,role='E087_FIT_SPANS_ONLY')))
                journal.flush()
                consumed.append(path)
                pool,paragraphs = prose.read_pool(path,digest,language,budget,owned)
                panels[language] = evaluate(pool,paragraphs,language,audit,budget,checkpoint)
                del pool
        budget()
        result = dict(outcome='TERMINAL_VARIANT_'+decide(panels),panels=panels)
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def qualify():
    prose.qualify()
    for audit in (False,True):
        words = ('ana','aba','aba','ana','bba','ac')
        out,n,inside = variants('qualified',words,{'a','b'},audit)
        assert n==5 and sum(w[-1]==mark('a') for w in out['FINAL'])==5
        assert inside>0 and out['FINAL']!=out['MATCHED']
        out,n,inside = variants('immovable',('zzza','b','c'),{'a'},audit)
        assert n==1 and inside==0 and out['FINAL']==out['MATCHED']
    assert decide({'LA':dict(support=False)})=='UNASSESSABLE'


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        rng = Random(1907700)
        sources = {}
        for language in LANGUAGES:
            path = out+f'/invented_{language}.jsonl.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                for g in range(24):
                    for i in range(24):
                        alphabet = prose.ALPHABETS[language]
                        endings = rng.choices('aeiou',k=35)
                        words = [end+''.join(rng.choices(alphabet,k=rng.randrange(1,8)))+end
                                 for end in endings]
                        stream.write(encode(prose.fixture_paragraph(language,f'g{g}',i,words)))
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(p['support'] and sum(f['query'] for f in p['fits'].values())==264
                   for p in result['panels'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact inverse and same histogram','movable and immovable placements','complete matching and refusal',
                'both full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and reg['source_order']==list(SOURCE)
    assert not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()
