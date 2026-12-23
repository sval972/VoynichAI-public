"""Calibrate the complete boundary-side forecast with known mark placements."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate,permutations
from math import fsum
from pathlib import Path
from random import Random
from string import ascii_lowercase
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1926 as side, E1907 as variant

prose = variant.prose
base,page,encode = prose.base,prose.page,prose.encode
partition,transitions = side.partition,side.transitions
SOURCE,LANGUAGES = prose.SOURCE,prose.LANGUAGES
OUT = 'results/E1927'
REG = 'data/metadata/E1927_registration.json'
PROTOCOL = 'experiments/E1927_PROSE_SIDE_REVERSAL_PROTOCOL.md'
CODE = 'tools/E1927.py'
ARMS = ('BEFORE_VARIANT','AFTER_VARIANT')
ALPHABET = ascii_lowercase+''.join(map(variant.mark,ascii_lowercase))


def priority(*parts):
    return sha256(encode(['E1927',*parts])).digest()


def shifted_widths(words,language,locus):
    sizes = tuple(map(len,words))
    n = sum(sizes)
    eligible,n2 = side.cutsets(words)
    assert n==n2
    choices = []
    for middle in sorted(set(permutations(sizes[1:-1]))):
        candidate = (sizes[0],*middle,sizes[-1])
        ends = list(accumulate(candidate))
        if sum(side.eligible(n,c) for c in ends[:-1])==len(eligible):
            choices.append(candidate)
    assert sizes in choices
    rng = Random(int.from_bytes(priority('relocation',language,locus)[:8],'big'))
    return rng.choice(choices)


def encode_window(words,language,locus,audit):
    widths = shifted_widths(words,language,locus)
    cuts,n = side.cutsets(words)
    shifted = {c for c in list(accumulate(widths))[:-1] if side.eligible(n,c)}
    assert len(cuts)==len(shifted)
    exclusive = [{c+offset for c in cuts} for _,offset in side.SIDES]
    overlap = exclusive[0]&exclusive[1]
    raw = ''.join(words)
    pools = []
    for (_,offset),sites in zip(side.SIDES,exclusive,strict=True):
        bucket = defaultdict(list)
        for i in sorted(sites-overlap):
            bucket[raw[i],i-offset not in shifted].append(i)
        pools.append(bucket)
    matched = [set(),set()]
    by_type = {}
    for key in sorted(pools[0].keys()&pools[1].keys()):
        k = min(len(z[key]) for z in pools)
        by_type[key] = k
        for j in (0,1):
            chosen = sorted(pools[j][key],key=lambda i:(priority('mark',language,locus,j,key,i),i))[:k]
            matched[j].update(chosen)
    assert not (matched[0]&matched[1])
    layouts = {}
    for j,arm in enumerate(ARMS):
        marks = matched[j]
        coded = ''.join(variant.mark(c) if i in marks else c for i,c in enumerate(raw))
        frames = []
        for sizes in (list(map(len,words)),widths):
            p = list(accumulate(sizes))
            frames.append([coded[a:b] for a,b in zip([0,*p[:-1]],p,strict=True)])
        assert tuple(map(variant.decode,frames[0]))==tuple(words)
        assert variant.decode(''.join(frames[1]))==raw
        if audit:
            offset = side.SIDES[j][1]
            found = Counter((variant.decode(c),i-offset not in shifted)
                            for i,c in enumerate(coded) if c not in ascii_lowercase)
            assert found==by_type and all(i-offset in cuts for i in marks)
        layouts[arm]=frames
    assert Counter(''.join(layouts[ARMS[0]][0]))==Counter(''.join(layouts[ARMS[1]][0]))
    assert len(matched[0])==len(matched[1])==sum(by_type.values())
    return dict(layouts=layouts,length=n,tagged=len(matched[0]),moved=sum(z for (_,m),z in by_type.items() if m),
                annotation_moves=len(cuts-shifted),site_sha=sha256(encode([sorted(z) for z in matched])).hexdigest())


def independently_held(query,fit_cases,encoded,arm,audit,budget):
    actual = [encoded[l]['layouts'][arm][0] for l,_ in fit_cases]
    relocated = [encoded[l]['layouts'][arm][1] for l,_ in fit_cases]
    widths = side.previous.Widths(actual)
    assert widths.counts==side.previous.Widths(relocated).counts
    models = [side.Marks(lines,offset,audit) for _,offset in side.SIDES for lines in (actual,relocated)]
    assert len({(m.n,m.marked) for m in models})==1
    base_fit = transitions.counts([''.join(z) for z in actual],audit)
    values = {}
    for locus,_ in query:
        budget()
        raw = ''.join(encoded[locus]['layouts'][arm][0])
        values[locus] = side.score(raw,widths,models,base_fit,ALPHABET,audit,budget)
    for m in models:
        m.log.cache_clear()
    return values


def compare(ledger,language,audit):
    effects = {}
    terms = {}
    for arm in ARMS:
        for a,b in side.CONTRASTS:
            key = f'{arm}:{a}-{b}'
            terms[key] = {g:(r[arm][a]-r[arm][b])/r['n'] for g,r in ledger.items()}
        before,after = (terms[f'{arm}:{s}_REAL-{s}_DECOY'] for s,_ in side.SIDES)
        terms[arm] = {g:before[g]-after[g] for g in before}
    a,b = (terms[arm] for arm in ARMS)
    terms['SHIFT'] = {g:a[g]-b[g] for g in a}
    for i,(key,values) in enumerate(terms.items()):
        effects[key] = partition.effects.effect(values,1927000+100*LANGUAGES.index(language)+i,audit)[0]
    return effects


def evaluate(pool,paragraphs,language,audit,budget,checkpoint):
    groups,keep = prose.prepare(pool)
    inventory = dict(paragraphs=paragraphs,query_groups=groups,
                     all_windows_by_group={g:len(z) for g,z in sorted(pool.items())})
    if len(groups)!=22:
        return dict(support=False,inventory=inventory)
    encoded = {}
    group_support = {}
    for g in groups:
        for locus,words in keep[g][:16]:
            budget()
            encoded[locus] = encode_window(words,language,locus,audit)
        target = [encoded[l] for l,_ in keep[g][:12]]
        group_support[g] = dict(tagged_windows=sum(r['tagged']>0 for r in target),
            moved_tags=sum(r['moved'] for r in target),tags=sum(r['tagged'] for r in target),
            annotation_moves=sum(r['annotation_moves'] for r in target),
            positions=[r['site_sha'] for r in target])
    counts = dict(tagged_windows=sum(z['tagged_windows'] for z in group_support.values()),
                  tagged_groups=sum(z['tagged_windows']>0 for z in group_support.values()),
                  moved_tags=sum(z['moved_tags'] for z in group_support.values()),
                  moved_groups=sum(z['moved_tags']>0 for z in group_support.values()))
    support = (counts['tagged_windows']>=100 and counts['tagged_groups']>=18
               and counts['moved_tags']>=50 and counts['moved_groups']>=12)
    snapshot = dict(support=support,inventory=inventory,groups=group_support,support_counts=counts)
    checkpoint(dict(language=language,stage='MATCHED_TAG_SUPPORT',passes=support,**counts))
    if not support:
        return snapshot
    ledger,fits = {},{}
    for fold in range(5):
        fitted = [g for i,g in enumerate(groups) if i%5!=fold]
        held = [g for i,g in enumerate(groups) if i%5==fold]
        fit_cases = prose.fitting(fitted,keep)
        query = [r for g in held for r in keep[g][:12]]
        assert set(fitted).isdisjoint(held)
        predictions = {arm:independently_held(query,fit_cases,encoded,arm,audit,budget) for arm in ARMS}
        for g in held:
            keys = [l for l,_ in keep[g][:12]]
            ledger[g] = dict(n=sum(encoded[l]['length'] for l in keys),
                **{arm:{m:fsum(predictions[arm][l][m] for l in keys) for m in side.MODELS} for arm in ARMS})
        info = dict(held_groups=held,fit_words=len(fit_cases)*prose.N_WORDS,
            fit_hash=sha256(encode([l for l,_ in fit_cases])).hexdigest(),query=len(query),
            target_hash=sha256(encode([l for l,_ in query])).hexdigest())
        fits[str(fold)]=info
        checkpoint(dict(language=language,stage='HELD_COMPLETE_SCORES',fold=fold,**info))
        gc.collect()
    return snapshot | dict(ledger=ledger,fits=fits,effects=compare(ledger,language,audit))


def decisive(effect,direction):
    return (min(direction*effect['mean'],*(direction*x for x in effect['deletion']))>.01
            and min(direction*x for x in effect['range'])>0.)


def decide(panels):
    if not all(x['support'] for x in panels.values()):
        return 'UNASSESSABLE'
    if all(decisive(p['effects'][ARMS[0]],1) and decisive(p['effects'][ARMS[1]],-1)
           for p in panels.values()):
        return 'DIRECTION_REVERSES'
    if all(decisive(p['effects']['SHIFT'],1) for p in panels.values()):
        return 'SHIFT_ONLY'
    return 'OPEN'


def qualify():
    prose.qualify()
    side.qualify()
    w = ('aba','anana','ata','alta','asa','aaha','aba')
    p,q = (encode_window(w,'owned','paired',audit) for audit in (False,True))
    assert p==q and p['tagged']>=3 and len(p['site_sha'])==64
    z = ('cba','cda','cea','cfa','cga','cha','cia')
    assert encode_window(z,'owned','immobile',True)['tagged']==0
    assert decide({'LA':dict(support=False)})=='UNASSESSABLE'

def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=480:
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
        result = dict(outcome='PROSE_SIDE_REVERSAL_'+decide(panels),panels=panels)
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        rng = Random(1927700)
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
        checks=['exact inverse and matched mobile variants','FIT-only refusal','normalized factored and absolute scores',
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
